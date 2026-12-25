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
for f in tests/*.cjs; do node "$f" || echo "FAIL $f"; done   # Node feature tests
python validate_package.py                                    # Python unit tests + 300-match smoke batch
python -m unittest tests.test_git_hooks                       # the secret guard itself
```

See "Testing and CI" in the README for the browser tests.
