# Contributing to ShowReadyTools tools

These rules apply to every tool in the organization. A tool's own CONTRIBUTING.md can add to them.

1. **Source only, never binaries.** Releases are built from source by GitHub Actions so every download matches its code. CI rejects committed executables, bundles and archives.
2. **Everything goes through a pull request.** `main` is protected in every repo.
3. **One change per PR**, with a description of what users will notice. It becomes the release note.
4. **CI must be green and the AI review must pass.** After CI, Claude reads the change and posts a plain-English summary and a verdict on the PR, so nobody has to read code.
   - If you maintain the tool (`.github/CODEOWNERS`), your PR then merges by itself.
   - If you don't, the tool's maintainer reads the summary and presses **Merge**. Nothing from outside merges without them.
   - If the reviewer flags something (hidden downloads, data sent somewhere, secrets, binaries, destructive actions, or a PR that doesn't do what it says), the PR waits. Push a fix and it reviews again; a maintainer who disagrees can still merge.
5. **No secrets or personal paths** in code.
6. **Be kind in reviews.** Say what to change and why.

The AI review can be wrong in both directions. It is a safety net, not a guarantee, and the maintainer of each tool has the last word.

First-time contributors: GitHub waits for a maintainer to click **Approve and run** before CI runs on your first PR. That's a safety default, not a judgement.

Security problems: see [SECURITY.md](SECURITY.md) rather than opening a public issue.
