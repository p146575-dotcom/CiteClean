# Public roadmap

This roadmap is directional. Compatibility and data safety take priority over feature count.

## 0.1 — Installable MVP (released)

- EndNote XML and RIS input/output
- Fifteen explainable validation rules
- Canonical DOI and fuzzy-title duplicate detection
- Standalone local HTML reports
- Preview-first deterministic fixes and conservative duplicate removal
- Tests, continuous integration, contributor documentation

## 0.2 — Compatibility and auditability

- Larger anonymized compatibility corpus across EndNote versions
- JSON and SARIF output for CI annotations
- Stable machine-readable fix plans
- Performance benchmarks for libraries with 10,000+ records
- Improved Unicode and CJK normalization

## 0.3 — Metadata verification

- Opt-in Crossref and PubMed verification adapters
- Cached, rate-limited lookups with provenance
- Confidence thresholds and field-level approval
- Retraction and correction notices from authoritative sources

## 0.4 — Collaboration

- Semantic library diff and merge
- Git pre-commit hook and reusable GitHub Action
- Rule configuration and organization-specific rule packs

## Not planned for the near term

- Editing proprietary `.enl` databases directly
- Automatic downloading of copyrighted PDFs
- Silent deletion based only on fuzzy or AI similarity
- A full reference-manager replacement

