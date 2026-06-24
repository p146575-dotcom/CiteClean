"""Shared, format-neutral data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

Severity = Literal["info", "warning", "error"]


@dataclass(slots=True)
class Record:
    record_id: str
    index: int
    source_format: str
    record_type: str = ""
    title: str = ""
    authors: list[str] = field(default_factory=list)
    year: str = ""
    journal: str = ""
    volume: str = ""
    issue: str = ""
    pages: str = ""
    doi: str = ""
    url: str = ""
    raw: Any = None

    def display_title(self) -> str:
        return self.title.strip() or f"Record {self.record_id}"


@dataclass(slots=True)
class LibraryDocument:
    source_path: Path
    source_format: Literal["endnote-xml", "ris"]
    records: list[Record]
    raw_document: Any = None


@dataclass(slots=True, frozen=True)
class Issue:
    code: str
    severity: Severity
    record_id: str
    field: str
    message: str
    suggestion: str = ""


@dataclass(slots=True, frozen=True)
class DuplicatePair:
    left_id: str
    right_id: str
    method: Literal["doi", "title"]
    score: float
    safe_to_remove_right: bool = False


@dataclass(slots=True, frozen=True)
class FixAction:
    record_id: str
    field: str
    before: str
    after: str
    reason: str


@dataclass(slots=True)
class FixPlan:
    actions: list[FixAction] = field(default_factory=list)
    remove_record_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class AnalysisResult:
    document: LibraryDocument
    issues: list[Issue]
    duplicates: list[DuplicatePair]
    fix_plan: FixPlan | None = None

    @property
    def counts(self) -> dict[str, int]:
        return {
            severity: sum(issue.severity == severity for issue in self.issues)
            for severity in ("error", "warning", "info")
        }
