# Adding a tool to the organization

Every tool lives in its own repository, created from the `app-template` repo so it
starts with CI, releases, PR rules and templates already in place.

## If you're an org owner

```sh
bash setup/new-app.sh ShowReadyTools my-tool "One-line description" your-github-login
```

That creates the repo from the template, sets the maintainer in CODEOWNERS and
`app.json`, gives the maintainer Maintain access, applies the protection ruleset (CI + AI review), turns on auto-merge and tags it for the
catalog. Then push your code to a branch and open a PR.

## If you're a colleague with a tool to add

1. Open an issue in [ShowReadyTools/.github](https://github.com/ShowReadyTools/.github/issues) titled
   "New tool: <name>" with a one-line description and the platforms it runs on.
2. An owner creates the repo from the template and makes you its maintainer.
3. You push your source to a branch and open a PR. Once it builds and the AI review passes, it merges by itself.
4. Tag a version (`git tag v1.0.0 && git push origin v1.0.0`) to publish the first release.
   The catalog on the org page picks it up within a day.

## What a tool repo needs

- `app.json`: name, description, category, platforms, maintainers, status (`beta` / `stable` / `retired`).
- `scripts/test.sh` and `scripts/build.sh` that work on a clean macOS runner
  (install dependencies inside the script, e.g. `brew install …`).
- A README that says what it does, how to install it and how to build it.
- A license (MIT by default, from the template).
