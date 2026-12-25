# Contributing

## One-time setup per clone

```bash
git config core.hooksPath .githooks
```

This turns on the secret guard in `.githooks/`:

- `pre-commit` runs gitleaks on the staged changes;
- `pre-push` runs gitleaks on the commits being pushed and refuses a direct push to (or deletion of) `main`.
  Changes reach `main` through pull requests. `ALLOW_MAIN_PUSH=1` is for a deliberate, reviewed exception only.

Both hooks need [gitleaks](https://github.com/gitleaks/gitleaks) on `PATH` (or in `~/.local/bin`) and block
the commit or push without it. Findings are redacted. If one is a real secret, remove it and rotate it; never
bypass the hooks with `--no-verify`. A narrowly scoped false positive goes in `.gitleaks.toml`.

## Tests

```bash
scripts/test          # Node feature tests + validate_package.py (browser tests included; needs requirements-dev.txt)
scripts/test --fast   # Node feature tests + Python unit tests, no Playwright needed
```

`scripts/test --fast` is the gate verify-pr runs. CI (`gameplay-regressions.yml`) runs the browser tests on every
pull request. See "Testing and CI" in the README for details.
