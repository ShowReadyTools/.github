#!/usr/bin/env python3
"""Collects anything in the org that needs a person, as JSON on stdout.

Read-only, public GitHub data only. Checks every repo tagged "tool" plus app-template:
  * open PRs that are stuck (AI review failed/errored, waiting for a maintainer's Merge,
    or no activity for days)
  * the last CI or Release run on main failed
  * the repo has drifted from the standard (no AI review workflow, ruleset missing
    or not requiring ci-ok + ai-review, CODEOWNERS still a placeholder)
  * repos that skipped the template entirely (not tagged "tool", no app.json)
Prints {"findings": [...]} ; an empty list means all is well.
"""
import base64
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request

ORG = os.environ["ORG"]
TOKEN = os.environ.get("GH_TOKEN", "")
NOW = dt.datetime.now(dt.timezone.utc)
SKIP = {".github"}


def api(path, accept="application/vnd.github+json"):
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={
        "Accept": accept, "X-GitHub-Api-Version": "2022-11-28",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def age_days(ts):
    return (NOW - dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))).days


findings = []


def add(repo, kind, detail, url):
    findings.append({"repo": repo, "kind": kind, "detail": detail, "url": url})


if os.environ.get("REPOS"):  # for testing: a space-separated list instead of the whole org
    repos = [api(f"repos/{ORG}/{n}") for n in os.environ["REPOS"].split()]
else:
    repos = api(f"orgs/{ORG}/repos?per_page=100&type=public") or []
for r in repos:
    name = r["name"]
    if name in SKIP or r.get("archived"):
        continue
    url = r["html_url"]
    is_tool = "tool" in (r.get("topics") or [])
    if not is_tool and name != "app-template":
        has_app_json = api(f"repos/{ORG}/{name}/contents/app.json") is not None
        add(name, "not-standard", "Repo is not tagged 'tool'"
            + ("" if has_app_json else " and has no app.json")
            + ", so it is missing from the catalog and may have skipped the template.", url)
        continue

    # --- drift from the standard setup ---
    wf = api(f"repos/{ORG}/{name}/contents/.github/workflows/ai-review.yml")
    if wf is None:
        add(name, "drift", "No AI review workflow (.github/workflows/ai-review.yml).", url)
    owners = api(f"repos/{ORG}/{name}/contents/.github/CODEOWNERS")
    if name != "app-template" and owners is not None:
        text = base64.b64decode(owners.get("content", "")).decode("utf-8", "replace")
        if "@MAINTAINER" in text:
            add(name, "drift", "CODEOWNERS still says @MAINTAINER.", url)
    elif name != "app-template":
        add(name, "drift", "No .github/CODEOWNERS file.", url)
    # Effective rules on the default branch, whatever the ruleset is called.
    rules = api(f"repos/{ORG}/{name}/rules/branches/{r['default_branch']}") or []
    types = {x["type"] for x in rules}
    if "pull_request" not in types:
        add(name, "drift", "Main doesn't require pull requests: it is unprotected.", f"{url}/settings/rules")
    checks = {c["context"] for x in rules if x["type"] == "required_status_checks"
              for c in x["parameters"]["required_status_checks"]}
    missing = {"ci-ok", "ai-review"} - checks
    if missing:
        add(name, "drift", "Main doesn't require the check(s): " + ", ".join(sorted(missing)) + ".",
            f"{url}/settings/rules")

    # --- failed builds on main ---
    for wf_name in ("CI", "Release"):
        runs = api(f"repos/{ORG}/{name}/actions/runs?per_page=20&exclude_pull_requests=true") or {}
        last = next((x for x in runs.get("workflow_runs", [])
                     if x["name"] == wf_name and x["event"] in ("push", "workflow_dispatch")), None)
        if last and last["conclusion"] == "failure" and age_days(last["created_at"]) <= 14:
            add(name, "failed-build", f"Last {wf_name} run on {last['head_branch']} failed.", last["html_url"])

    # --- stuck PRs ---
    for pr in api(f"repos/{ORG}/{name}/pulls?state=open&per_page=100") or []:
        if pr["draft"]:
            continue
        sha = pr["head"]["sha"]
        status = api(f"repos/{ORG}/{name}/commits/{sha}/status") or {}
        ai = next((s for s in status.get("statuses", []) if s["context"] == "ai-review"), None)
        idle = age_days(pr["updated_at"])
        label = f"#{pr['number']} \"{pr['title']}\" by @{pr['user']['login']}"
        if ai and ai["state"] == "error":
            add(name, "review-error", f"{label}: the AI review couldn't run ({ai['description']}).", pr["html_url"])
        elif ai and ai["state"] == "failure" and idle >= 2:
            add(name, "flagged", f"{label}: flagged by the AI review, idle {idle} days.", pr["html_url"])
        elif ai and ai["state"] == "success" and idle >= 2:
            add(name, "waiting-merge", f"{label}: passed review, waiting {idle} days for a maintainer to press Merge.", pr["html_url"])
        elif ai and ai["state"] == "pending" and age_days(ai["updated_at"]) >= 1:
            add(name, "review-error", f"{label}: the AI review has been stuck running since {ai['updated_at'][:10]}.", pr["html_url"])
        elif not ai and idle >= 3:
            add(name, "no-review", f"{label}: no AI review after {idle} days (CI not run, failing, or waiting for 'Approve and run').", pr["html_url"])

json.dump({"org": ORG, "checked_at": NOW.isoformat(timespec="minutes"), "findings": findings},
          sys.stdout, indent=2)
print()
