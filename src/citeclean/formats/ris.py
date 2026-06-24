"""RIS reader and conservative writer."""

from __future__ import annotations

import re
from pathlib import Path

from ..models import LibraryDocument, Record

TAG_RE = re.compile(r"^([A-Z0-9]{2})  - ?(.*)$")


def _first(tags: list[tuple[str, str]], names: tuple[str, ...]) -> str:
    for name in names:
        for tag, value in tags:
            if tag == name:
                return value.strip()
    return ""


def parse_ris(path: str | Path) -> LibraryDocument:
    source = Path(path)
    raw_records: list[list[tuple[str, str]]] = []
    current: list[tuple[str, str]] = []
    for raw_line in source.read_text(encoding="utf-8-sig").splitlines():
        match = TAG_RE.match(raw_line)
        if match:
            tag, value = match.groups()
            current.append((tag, value))
            if tag == "ER":
                raw_records.append(current)
                current = []
        elif current and raw_line.strip():
            tag, value = current[-1]
            current[-1] = (tag, f"{value} {raw_line.strip()}")
    if current:
        raw_records.append(current)

    records: list[Record] = []
    used_ids: set[str] = set()
    for index, tags in enumerate(raw_records, start=1):
        authors = [value.strip() for tag, value in tags if tag in {"AU", "A1"} and value.strip()]
        start_page = _first(tags, ("SP",))
        end_page = _first(tags, ("EP",))
        pages = f"{start_page}-{end_page}" if start_page and end_page else start_page
        year = _first(tags, ("PY", "Y1", "DA"))
        if "/" in year:
            year = year.split("/", 1)[0]
        record_id = _first(tags, ("ID", "AN")) or str(index)
        if record_id in used_ids:
            record_id = f"{record_id}#{index}"
        used_ids.add(record_id)
        records.append(
            Record(
                record_id=record_id,
                index=index,
                source_format="ris",
                record_type=_first(tags, ("TY",)),
                title=_first(tags, ("TI", "T1", "CT")),
                authors=authors,
                year=year,
                journal=_first(tags, ("JO", "JF", "T2", "JA")),
                volume=_first(tags, ("VL",)),
                issue=_first(tags, ("IS",)),
                pages=pages,
                doi=_first(tags, ("DO", "M3")),
                url=_first(tags, ("UR", "L1")),
                raw=list(tags),
            )
        )
    return LibraryDocument(source, "ris", records, raw_records)


def _replace_tags(
    tags: list[tuple[str, str]], names: set[str], new_items: list[tuple[str, str]]
) -> list[tuple[str, str]]:
    positions = [index for index, (tag, _) in enumerate(tags) if tag in names]
    insertion = positions[0] if positions else max(len(tags) - 1, 0)
    kept = [item for item in tags if item[0] not in names]
    if positions:
        insertion -= sum(1 for pos in positions if pos < insertion)
    return kept[:insertion] + new_items + kept[insertion:]


def _sync_record(record: Record) -> list[tuple[str, str]]:
    tags = list(record.raw)
    replacements = [
        ({"TI", "T1", "CT"}, [("TI", record.title)]),
        ({"AU", "A1"}, [("AU", author) for author in record.authors]),
        ({"PY", "Y1", "DA"}, [("PY", record.year)]),
        ({"JO", "JF", "T2", "JA"}, [("JO", record.journal)]),
        ({"VL"}, [("VL", record.volume)]),
        ({"IS"}, [("IS", record.issue)]),
        ({"DO", "M3"}, [("DO", record.doi)]),
    ]
    start, end = record.pages, ""
    if "-" in record.pages:
        start, end = record.pages.split("-", 1)
    replacements.append(({"SP", "EP"}, [("SP", start)] + ([("EP", end)] if end else [])))
    if record.url or any(tag in {"UR", "L1"} for tag, _ in tags):
        replacements.append(({"UR", "L1"}, [("UR", record.url)]))
    for names, items in replacements:
        items = [(tag, value) for tag, value in items if value]
        tags = _replace_tags(tags, names, items)
    if not any(tag == "TY" for tag, _ in tags):
        tags.insert(0, ("TY", record.record_type or "GEN"))
    tags = [(tag, value) for tag, value in tags if tag != "ER"]
    tags.append(("ER", ""))
    return tags


def export_ris(
    document: LibraryDocument,
    output_path: str | Path,
    removed_record_ids: set[str] | None = None,
) -> None:
    removed = removed_record_ids or set()
    lines: list[str] = []
    for record in document.records:
        if record.record_id in removed:
            continue
        for tag, value in _sync_record(record):
            lines.append(f"{tag}  - {value}" if value else f"{tag}  -")
        lines.append("")
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")
