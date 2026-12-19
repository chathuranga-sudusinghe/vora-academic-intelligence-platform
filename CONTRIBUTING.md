# Contributing

Vora Academic Intelligence Platform (Vora AIP) is a sole-owned project maintained by [Chathuranga Sudusinghe](https://github.com/chathuranga-sudusinghe).

## External contributions

External code contributions are not currently accepted. Where issues are available to you, reports of reproducible bugs, documentation errors and setup problems are welcome. Opening an issue does not guarantee a change.

Do not include credentials, personal data or institutional records in an issue. Do not report a security vulnerability in a public issue; use the [account security policy](https://github.com/chathuranga-sudusinghe/.github/blob/dev/SECURITY.md).

The [license](LICENSE) reserves all rights in the covered material. It does not grant permission to run, modify or redistribute it.

## Project workflow

1. Every change starts from a GitHub issue that states its scope, acceptance criteria, exclusions and the [engineering criteria](docs/planning/engineering-requirements.md) it addresses.
2. Work happens on one short-lived branch per issue, created from `dev`, with a name such as `docs/issue-<number>-<topic>`.
3. Changes stay inside the approved scope and avoid unrelated refactoring or reformatting.
4. Commit messages follow Conventional Commits and include the issue number.
5. A pull request into `dev` states the problem, the resulting behavior, the checks run with their results, and known limitations. The repository is public, so content is checked for secrets, personal data and datasets before every push.
6. Review findings are resolved before Chathuranga Sudusinghe merges the pull request.

`dev` is the default and integration branch. `main` receives only approved releases and hotfixes.

## Checks

Set up the environment as described in the [README](README.md#set-up-the-python-project). Then run these from the repository root:

```bash
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy
uv run --no-sync pytest
```

For the front end, set up Node.js as described in the [README](README.md#set-up-the-front-end). Then run these from `frontend/`:

```bash
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
```

The [CI workflow](.github/workflows/ci.yml) runs the same commands on every pull request to `dev` or `main`. It also scans both lock files for known vulnerabilities. To run the scans locally, which needs network access:

```bash
uv audit --locked --preview-features audit-command
cd frontend
npm audit --package-lock-only --audit-level=high
```

The Python scan fails on any known vulnerability. The front-end scan lists all of them and fails on a high or critical one. A new advisory can fail a pull request that changed no dependency; the [finding process](docs/planning/framework-adoption.md#dependency-findings) says what happens then.

Document changes are checked by hand for links, formatting, and no secrets or datasets.

Lock files are regenerated rather than edited. Do not commit datasets, secrets, trained models, generated predictions or environment folders.

## Dependency updates

[Dependabot](.github/dependabot.yml) is set to check the Python packages, the front-end packages and the GitHub Actions once a month, and to wait 7 days after a release before it proposes it. Minor and patch updates come in one pull request for each of the three; a major update gets its own. TypeScript gets patch updates only, because it is held on 6.0.

A version update pull request from Dependabot needs no issue and keeps its `dependabot/...` branch name. It must pass CI, and Chathuranga Sudusinghe reviews and squash-merges it. Nothing is merged automatically, and any extra change needs a normal issue. The uv version in the CI workflow and the Node.js version in `frontend/.nvmrc` are updated by hand.

## AI-assisted development

Engineering is human-led and AI-assisted. [`AGENTS.md`](AGENTS.md) is the AI-use declaration and holds the rules that AI tools follow in this repository.
