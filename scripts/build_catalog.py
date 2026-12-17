#!/usr/bin/env python3
"""Regenerates the tool table between the CATALOG markers of the org profile README.

Reads every public repo in $ShowReadyTools tagged with the topic "tool", its app.json and its
latest release. Uses only the standard library and $GH_TOKEN.
"""
import base64, json, os, re, sys, urllib.error, urllib.request

ShowReadyTools = os.environ["ShowReadyTools"]
TOKEN = os.environ.get("GH_TOKEN", "")
API = "https://api.github.com"


def get(path):
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def repos():
    page = 1
    while True:
        batch = get(f"/orgs/{ShowReadyTools}/repos?type=public&per_page=100&page={page}") or []
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


rows = []
for repo in repos():
    if repo.get("archived") or "tool" not in repo.get("topics", []):
        continue
    name = repo["name"]
    meta = {}
    f = get(f"/repos/{ShowReadyTools}/{name}/contents/app.json")
    if f and f.get("content"):
        try:
            meta = json.loads(base64.b64decode(f["content"]))
        except ValueError:
            pass
    if meta.get("status") == "retired":
        continue
    rel = get(f"/repos/{ShowReadyTools}/{name}/releases/latest")
    latest = f"[{rel['tag_name']}]({rel['html_url']})" if rel else "not released yet"
    maint = ", ".join(f"@{m}" for m in meta.get("maintainers", []))
    rows.append((
        meta.get("category", "Other"),
        f"[**{cell(meta.get('name', name))}**]({repo['html_url']})",
        cell(meta.get("description") or repo.get("description") or ""),
        cell(", ".join(meta.get("platforms", []))),
        latest,
        cell(meta.get("status", "")),
        maint,
    ))

rows.sort(key=lambda r: (r[0].lower(), r[1].lower()))
out, current = [], None
for cat, *rest in rows:
    if cat != current:
        current = cat
        out += ["", f"### {cell(cat)}", "",
                "| Tool | What it does | Platforms | Latest | Status | Maintainer |",
                "|---|---|---|---|---|---|"]
    out.append("| " + " | ".join(rest) + " |")
table = "\n".join(out).strip() or "_No tools yet._"

path = sys.argv[1]
text = open(path, encoding="utf-8").read()
new = re.sub(r"(<!-- CATALOG:START[^>]*-->)(.*?)(<!-- CATALOG:END -->)",
             lambda m: f"{m.group(1)}\n{table}\n{m.group(3)}", text, flags=re.S)
open(path, "w", encoding="utf-8").write(new)
print(f"{len(rows)} tools listed")
