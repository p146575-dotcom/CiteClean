# CiteClean

**CiteClean is an open-source linter for EndNote XML and RIS reference libraries.**

It checks bibliographic metadata, explains every finding, detects DOI and fuzzy-title
duplicates, previews deterministic fixes, and exports a new library without changing the
source file.

> Status: `0.1.0` (MVP). Test with a copy of important libraries and review every report.

## Why CiteClean?

Reference libraries gradually accumulate duplicate records, malformed DOI values, missing
fields, and import artifacts. CiteClean treats a library like source code: validate it with
named rules, inspect a local report, and apply only reviewable changes.

- Local-first: no library data is uploaded.
- Explainable: each finding has a stable rule ID and recommendation.
- Conservative: fuzzy-title matches are never deleted automatically.
- Non-destructive: `fix` is preview-only unless `--apply` and a separate output are supplied.
- Format-aware: unknown XML elements and RIS tags are retained during same-format export.

## Install

Python 3.10 or newer is required.

```bash
python -m pip install .
```

For development:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

Export a library from EndNote as **EndNote XML** or **RIS**, then run:

```bash
citeclean check library.xml --report citeclean-report.html --fail-on never
```

Open the generated HTML file locally. The report contains rule findings, duplicate pairs,
match methods, and confidence scores.

Preview safe normalization and conservative DOI-based removals:

```bash
citeclean fix library.xml --deduplicate exact --report fix-preview.html
```

The preview command does **not** write a library. Apply the reviewed plan to a new file:

```bash
citeclean fix library.xml --deduplicate exact --apply \
  --output library-cleaned.xml --report fix-applied.html
```

RIS uses the same commands with `.ris` input and output files.

## What `0.1.0` checks

CiteClean ships with 15 rules covering required metadata, suspicious years and author
fields, journal completeness, DOI validity and normalization, whitespace, and duplicate
candidates. See [RULES.md](RULES.md) for the complete contract.

Duplicate detection uses:

1. Exact DOI matching after canonicalization.
2. Fuzzy comparison of normalized titles, with a configurable threshold (default `0.92`).

Automatic removal is intentionally narrower: it is available only when DOI values match
and title similarity is at least `0.98`. All other candidates require manual review.

## Safety model and limitations

- Always keep the original library and attachments.
- CiteClean reads exported XML/RIS; it does not open proprietary `.enl` databases.
- Version `0.1.0` performs no online metadata lookup.
- Same-format export is supported. XML-to-RIS conversion is outside this release.
- Complex rich-text styling inside a field may be flattened only when that field is fixed.
- Near-duplicate detection is a decision aid, not proof that two works are identical.

Please report format compatibility problems with a minimal, anonymized fixture. Do not attach
copyrighted PDFs or private research data.

## Development

```bash
python -m pytest
python -m ruff check .
python -m build
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [ROADMAP.md](ROADMAP.md), and
[SECURITY.md](SECURITY.md). CiteClean is not affiliated with or endorsed by Clarivate.
EndNote is a trademark of its respective owner.

## License

MIT

