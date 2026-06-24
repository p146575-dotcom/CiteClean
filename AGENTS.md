# Repository instructions

- Preserve non-destructive, preview-first behavior.
- Never add automatic fuzzy-match deletion.
- Keep the source file untouched unless the user explicitly selects the same output and uses
  the overwrite flag.
- Preserve unknown EndNote XML elements and RIS tags in same-format exports.
- Add tests and update rule documentation for behavior changes.
- Run `python -m pytest`, `python -m ruff check .`, and `python -m build` before release.

