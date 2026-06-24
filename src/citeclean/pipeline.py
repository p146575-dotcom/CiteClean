"""High-level public workflow."""

from __future__ import annotations

from pathlib import Path

from .checks import run_checks
from .formats import export_endnote_xml, export_ris, parse_endnote_xml, parse_ris
from .models import AnalysisResult, LibraryDocument


def detect_format(path: str | Path) -> str:
    source = Path(path)
    suffix = source.suffix.casefold()
    if suffix == ".xml":
        return "endnote-xml"
    if suffix == ".ris":
        return "ris"
    head = source.read_text(encoding="utf-8-sig", errors="ignore")[:500].lstrip()
    if head.startswith("<") and "<record" in head:
        return "endnote-xml"
    if head.startswith("TY  -"):
        return "ris"
    raise ValueError("Could not detect format. Use an EndNote XML (.xml) or RIS (.ris) file.")


def load_document(path: str | Path) -> LibraryDocument:
    source_format = detect_format(path)
    return parse_endnote_xml(path) if source_format == "endnote-xml" else parse_ris(path)


def analyze_file(path: str | Path, threshold: float = 0.92) -> AnalysisResult:
    document = load_document(path)
    issues, duplicates = run_checks(document.records, threshold)
    return AnalysisResult(document, issues, duplicates)


def export_document(
    document: LibraryDocument,
    output_path: str | Path,
    removed_record_ids: set[str] | None = None,
) -> None:
    if document.source_format == "endnote-xml":
        export_endnote_xml(document, output_path, removed_record_ids)
    else:
        export_ris(document, output_path, removed_record_ids)
