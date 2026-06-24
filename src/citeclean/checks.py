"""The fifteen explainable CiteClean 0.1 validation rules."""

from __future__ import annotations

from datetime import datetime

from .dedupe import find_duplicates
from .models import DuplicatePair, Issue, Record
from .normalization import (
    canonicalize_doi,
    collapse_whitespace,
    doi_from_text,
    valid_doi,
)

RULE_COUNT = 15
JOURNAL_TYPES = {
    "journal article",
    "electronic article",
    "journal",
    "jour",
    "jfull",
    "ejour",
    "mgzn",
}


def _issue(
    code: str,
    severity: str,
    record: Record,
    field: str,
    message: str,
    suggestion: str,
) -> Issue:
    return Issue(code, severity, record.record_id, field, message, suggestion)  # type: ignore[arg-type]


def _is_journal_article(record: Record) -> bool:
    return record.record_type.strip().casefold() in JOURNAL_TYPES


def run_checks(
    records: list[Record], threshold: float = 0.92
) -> tuple[list[Issue], list[DuplicatePair]]:
    issues: list[Issue] = []
    max_year = datetime.now().year + 1
    by_id = {record.record_id: record for record in records}
    for record in records:
        # CC001: title required.
        if not record.title.strip():
            issues.append(
                _issue("CC001", "error", record, "title", "Title is missing.", "Add the title.")
            )
        # CC002: unusually short titles are often truncated imports.
        elif len(collapse_whitespace(record.title)) < 10:
            issues.append(
                _issue(
                    "CC002",
                    "warning",
                    record,
                    "title",
                    "Title is unusually short.",
                    "Verify that the imported title is complete.",
                )
            )
        # CC003: author required.
        if not record.authors:
            issues.append(
                _issue(
                    "CC003", "warning", record, "authors", "No authors found.", "Verify authors."
                )
            )
        # CC004: multiple authors may have been collapsed into one field.
        elif len(record.authors) == 1 and any(
            marker in record.authors[0] for marker in (";", " and ", "；")
        ):
            issues.append(
                _issue(
                    "CC004",
                    "warning",
                    record,
                    "authors",
                    "Possible multiple authors stored as one author.",
                    "Split authors into separate fields.",
                )
            )
        # CC005 and CC006: year presence and range.
        if not record.year.strip():
            issues.append(
                _issue("CC005", "warning", record, "year", "Year is missing.", "Add a year.")
            )
        elif not record.year.isdigit() or not 1000 <= int(record.year) <= max_year:
            issues.append(
                _issue(
                    "CC006",
                    "warning",
                    record,
                    "year",
                    f"Year '{record.year}' is not a plausible four-digit year.",
                    "Verify and use YYYY format.",
                )
            )
        # CC007-CC009: journal completeness.
        if _is_journal_article(record):
            if not record.journal.strip():
                issues.append(
                    _issue(
                        "CC007",
                        "warning",
                        record,
                        "journal",
                        "Journal title is missing.",
                        "Add the journal title.",
                    )
                )
            if not record.volume.strip():
                issues.append(
                    _issue(
                        "CC008",
                        "info",
                        record,
                        "volume",
                        "Volume is missing for a journal article.",
                        "Verify whether the journal uses volumes.",
                    )
                )
            if not record.pages.strip():
                issues.append(
                    _issue(
                        "CC009",
                        "info",
                        record,
                        "pages",
                        "Pages or article number are missing.",
                        "Add pages or the article number when available.",
                    )
                )
        # CC010 and CC011: DOI validity and canonical form.
        if record.doi.strip() and not valid_doi(record.doi):
            issues.append(
                _issue(
                    "CC010",
                    "error",
                    record,
                    "doi",
                    f"DOI '{record.doi}' is invalid.",
                    "Verify the DOI against the publisher or Crossref.",
                )
            )
        elif record.doi.strip() and record.doi != canonicalize_doi(record.doi):
            issues.append(
                _issue(
                    "CC011",
                    "info",
                    record,
                    "doi",
                    "DOI is valid but not in canonical form.",
                    f"Normalize to {canonicalize_doi(record.doi)}.",
                )
            )
        # CC012: a DOI embedded in the URL conflicts with the DOI field.
        url_doi = doi_from_text(record.url)
        if url_doi and record.doi and url_doi != canonicalize_doi(record.doi):
            issues.append(
                _issue(
                    "CC012",
                    "warning",
                    record,
                    "url",
                    "DOI in URL conflicts with the DOI field.",
                    "Verify which DOI belongs to this record.",
                )
            )
        # CC013: fixable whitespace anomalies.
        dirty_fields = [
            name
            for name in ("title", "journal")
            if getattr(record, name) != collapse_whitespace(getattr(record, name))
        ]
        if dirty_fields:
            issues.append(
                _issue(
                    "CC013",
                    "info",
                    record,
                    ", ".join(dirty_fields),
                    "Repeated or surrounding whitespace detected.",
                    "Use CiteClean's safe whitespace normalization.",
                )
            )

    duplicates = find_duplicates(records, threshold)
    for pair in duplicates:
        right = by_id[pair.right_id]
        if pair.method == "doi":
            issues.append(
                _issue(
                    "CC014",
                    "warning",
                    right,
                    "doi",
                    f"DOI matches record {pair.left_id}.",
                    "Review the pair; exact matching records can be removed conservatively.",
                )
            )
        else:
            issues.append(
                _issue(
                    "CC015",
                    "warning",
                    right,
                    "title",
                    f"Title is {pair.score:.1%} similar to record {pair.left_id}.",
                    "Review manually; fuzzy-title matches are never auto-deleted.",
                )
            )
    return issues, duplicates
