# Contributing to CiteClean

Thank you for helping improve reliable reference management.

## Set up

1. Fork and clone the repository.
2. Create a virtual environment with Python 3.10 or newer.
3. Run `python -m pip install -e ".[dev]"`.
4. Run `python -m pytest` and `python -m ruff check .`.

## Pull requests

- Keep changes focused and explain the user-visible behavior.
- Add tests for every parser bug, rule, fixer, or exporter change.
- Use synthetic or anonymized fixtures; never commit copyrighted PDFs or private libraries.
- Preserve unknown XML elements and RIS tags wherever possible.
- Update `RULES.md` and `CHANGELOG.md` when behavior changes.

## Adding a rule

A rule must have a stable ID, an explainable condition, severity, concrete recommendation,
and positive and negative tests. Automatic fixes must be deterministic, reversible through
the original file, and visible in the preview report. Statistical or AI guesses must never be
silently applied.

## Compatibility reports

Include the CiteClean version, operating system, export format, minimal anonymized input,
expected result, and actual result. Remove attachment paths and personal notes first.

