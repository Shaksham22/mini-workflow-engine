# Contributing

Thanks for considering a contribution to `mini-workflow-engine`.

## Local setup

Fork the repository on GitHub, then clone your fork:

```bash
git clone https://github.com/YOUR_USERNAME/mini-workflow-engine.git
cd mini-workflow-engine
uv sync
```

Create a branch for the change:

```bash
git checkout -b fix-or-feature-name
```

## Running tests

Run the full test suite before submitting a pull request:

```bash
uv run python -m pytest -v
```

You can also run an individual test module while iterating:

```bash
uv run python -m pytest tests/test_executor.py -v
```

## Change guidelines

- Keep the public API small and backwards-compatible when practical.
- Prefer the Python standard library unless a dependency provides clear value.
- Add type hints for new public functions and data models.
- Keep scheduling behavior deterministic.
- Add or update tests for behavior changes.
- Bug fixes should include a regression test that fails before the fix and passes afterward.
- Avoid unrelated refactors in the same pull request.

## Pull requests

Please include a concise description of the problem, the approach taken, and how the change was tested. Keep commits focused enough that reviewers can follow the reasoning behind the change.
