# Contributing to LingoDeck Presenter

Thanks for contributing. This project values small, focused, high-signal PRs.

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/wang4mian/lingodeck-presenter
   cd lingodeck-presenter
   ```
2. Run tests:
   ```bash
   python3 -m unittest discover -s tests -p "test_*.py" -v
   ```
3. Run lint:
   ```bash
   ruff check scripts tests
   ```

## PR Rules

1. Keep each PR to one objective.
2. Add or update tests for behavior changes.
3. Update docs when commands or behavior changes.
4. Include reproducible commands in the PR description.

## Commit Style

Use Conventional Commit style when possible:

- `feat:` new features
- `fix:` bug fixes
- `docs:` documentation only
- `test:` tests only
- `chore:` tooling or maintenance

## Good First Contributions

- New style presets with examples
- Better error messages
- Validation edge-case tests
- Documentation clarity improvements
