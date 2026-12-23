# Contributing

Solo-curated playbook. PRs welcome -- open an issue first, it saves rework.

## Before you code

- Bugs: [issues](https://github.com/vnykmshr/playbook/issues). Ideas: [discussions](https://github.com/vnykmshr/playbook/discussions)
- New command: read `commands/core/pb-new-playbook.md`. Structure is enforced by lint and tests
- Existing command: metadata schema in `.playbook-metadata-schema.yaml`, which lists every front-matter field and which are required

## Local checks (all must pass)

Python 3.11, as CI: `python3 -m pip install pytest pyyaml markdown-it-py==4.0.0`. If a result differs from CI's, use the versions pinned in `.github/workflows/deploy-docs.yml`. The shell lint needs `shellcheck`; CI uses the one on its runner. The tests need `jq`; those that need `gitleaks` or `node` skip without them.

```bash
python3 -m pytest tests/ -q
python3 scripts/validate-conventions.py
npx markdownlint-cli@0.50.1 --config .markdownlint.json 'docs/**/*.md' 'commands/**/*.md'
git ls-files -z '*.sh' scripts/desk/pre-push | xargs -0 shellcheck -x -S warning
./scripts/build-mdbook.sh
python3 scripts/check-links.py
```

## PR expectations

- Atomic commits, conventional-commit format (`feat(scope): ...`)
- One concern per PR
- Touching a Related Commands list? Check all siblings for back-links
- Dependabot PRs: patch + security auto-merge after green CI, minor = check release notes, major = real review
