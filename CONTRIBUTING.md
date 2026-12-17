# Contributing to ShowReadyTools tools

These rules apply to every tool in the organization. A tool's own CONTRIBUTING.md can add to them.

1. **Source only, never binaries.** Releases are built from source by GitHub Actions so every download matches its code. CI rejects committed executables, bundles and archives.
2. **Everything goes through a pull request.** `main` is protected in every repo.
3. **One change per PR**, with a description of what users will notice. It becomes the release note.
4. **CI must be green** and **the tool's maintainer must approve** (see `.github/CODEOWNERS`). Then the PR merges automatically.
5. **No secrets or personal paths** in code.
6. **Be kind in reviews.** Say what to change and why.

First-time contributors: GitHub waits for a maintainer to click **Approve and run** before CI runs on your first PR. That's a safety default, not a judgement.

Security problems: see [SECURITY.md](SECURITY.md) rather than opening a public issue.
