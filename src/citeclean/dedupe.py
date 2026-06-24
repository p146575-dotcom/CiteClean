"""Explainable DOI and fuzzy-title duplicate detection."""

from __future__ import annotations

from collections import defaultdict
from difflib import SequenceMatcher

from .models import DuplicatePair, Record
from .normalization import canonicalize_doi, normalized_title


def title_similarity(left: str, right: str) -> float:
    left_norm = normalized_title(left)
    right_norm = normalized_title(right)
    if not left_norm or not right_norm:
        return 0.0
    return SequenceMatcher(None, left_norm, right_norm, autojunk=False).ratio()


def find_duplicates(records: list[Record], threshold: float = 0.92) -> list[DuplicatePair]:
    pairs: dict[tuple[str, str], DuplicatePair] = {}
    by_doi: dict[str, list[Record]] = defaultdict(list)
    for record in records:
        doi = canonicalize_doi(record.doi)
        if doi:
            by_doi[doi].append(record)
    for group in by_doi.values():
        for index, left in enumerate(group):
            for right in group[index + 1 :]:
                score = title_similarity(left.title, right.title)
                safe = bool(left.title and right.title and score >= 0.98)
                pairs[(left.record_id, right.record_id)] = DuplicatePair(
                    left.record_id, right.record_id, "doi", score, safe
                )

    # Blocking keeps the common case much faster than comparing every pair.
    title_blocks: dict[str, list[Record]] = defaultdict(list)
    for record in records:
        title = normalized_title(record.title)
        if len(title) >= 10:
            title_blocks[title[:4]].append(record)
    for group in title_blocks.values():
        for index, left in enumerate(group):
            left_title = normalized_title(left.title)
            for right in group[index + 1 :]:
                key = (left.record_id, right.record_id)
                if key in pairs:
                    continue
                right_title = normalized_title(right.title)
                length_ratio = min(len(left_title), len(right_title)) / max(
                    len(left_title), len(right_title)
                )
                if length_ratio < threshold - 0.08:
                    continue
                score = title_similarity(left.title, right.title)
                if score >= threshold:
                    pairs[key] = DuplicatePair(
                        left.record_id, right.record_id, "title", score, False
                    )
    return sorted(pairs.values(), key=lambda item: (item.left_id, item.right_id))
