"""Deterministic normalization helpers used by checks and fixes."""

from __future__ import annotations

import re
import unicodedata

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)
DOI_IN_TEXT_RE = re.compile(r"10\.\d{4,9}/[^\s<>\"']+", re.IGNORECASE)
DOI_PREFIX_RE = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", re.IGNORECASE)


def collapse_whitespace(value: str) -> str:
    return " ".join((value or "").split())


def canonicalize_doi(value: str) -> str:
    value = collapse_whitespace(value).strip()
    value = DOI_PREFIX_RE.sub("", value)
    return value.rstrip(".,;)").lower()


def valid_doi(value: str) -> bool:
    return bool(DOI_RE.fullmatch(canonicalize_doi(value)))


def doi_from_text(value: str) -> str:
    match = DOI_IN_TEXT_RE.search(value or "")
    return canonicalize_doi(match.group(0)) if match else ""


def normalized_title(value: str) -> str:
    value = unicodedata.normalize("NFKD", collapse_whitespace(value).casefold())
    return "".join(char for char in value if char.isalnum() or char.isspace())


def normalized_signature(value: str) -> str:
    return collapse_whitespace(value).casefold()
