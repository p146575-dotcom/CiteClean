"""Safe, deterministic fix planning and application."""

from __future__ import annotations

from .models import DuplicatePair, FixAction, FixPlan, LibraryDocument
from .normalization import canonicalize_doi, collapse_whitespace, valid_doi


def build_fix_plan(
    document: LibraryDocument,
    duplicates: list[DuplicatePair],
    deduplicate: str = "none",
) -> FixPlan:
    plan = FixPlan()
    for record in document.records:
        for field in ("title", "journal", "volume", "issue", "pages", "year", "url"):
            before = getattr(record, field)
            after = collapse_whitespace(before)
            if before != after:
                plan.actions.append(
                    FixAction(record.record_id, field, before, after, "Normalize whitespace")
                )
        for index, author in enumerate(record.authors):
            after = collapse_whitespace(author)
            if author != after:
                plan.actions.append(
                    FixAction(
                        record.record_id,
                        f"authors[{index}]",
                        author,
                        after,
                        "Normalize author whitespace",
                    )
                )
        if record.doi and valid_doi(record.doi):
            after = canonicalize_doi(record.doi)
            if record.doi != after:
                plan.actions.append(
                    FixAction(record.record_id, "doi", record.doi, after, "Canonicalize DOI")
                )
    if deduplicate == "exact":
        plan.remove_record_ids = sorted(
            {pair.right_id for pair in duplicates if pair.safe_to_remove_right}
        )
    return plan


def apply_fix_plan(document: LibraryDocument, plan: FixPlan) -> None:
    by_id = {record.record_id: record for record in document.records}
    for action in plan.actions:
        record = by_id[action.record_id]
        if action.field.startswith("authors["):
            index = int(action.field.removeprefix("authors[").removesuffix("]"))
            record.authors[index] = action.after
        else:
            setattr(record, action.field, action.after)
