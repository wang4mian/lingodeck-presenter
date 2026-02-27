# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added

- MIT `LICENSE`
- CI workflow (`ruff` + unit tests)
- Unit tests for generation, validation, and title injection safety
- CLI package with `lingodeck` command (`build`, `validate`, `templates`)
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`
- Issue templates and PR template
- `Makefile` commands for lint/test
- Quickstart slides example: `examples/slides_content_quickstart.html`
- Multi-template files: `classic`, `minimal`, `bold`

### Changed

- `SKILL.md` now uses portable path strategy (`SKILL_ROOT`, `WORK_DIR`)
- `scripts/generate.py` now escapes title text before injecting into `<title>`
- `scripts/generate.py` and `scripts/run_main.py` now support `--template`
- `README.md` rewritten for faster onboarding and clearer value proposition
