from citeclean.dedupe import find_duplicates, title_similarity
from citeclean.models import Record


def record(record_id: str, title: str, doi: str = "") -> Record:
    return Record(record_id, int(record_id), "ris", title=title, doi=doi)


def test_title_similarity_and_fuzzy_match_are_explainable():
    records = [
        record("1", "Social media engagement and consumer trust", "10.1000/one"),
        record("2", "Social media engagement & consumer trust", "10.1000/two"),
    ]
    assert title_similarity(records[0].title, records[1].title) >= 0.92
    pairs = find_duplicates(records)
    assert pairs[0].method == "title"
    assert pairs[0].safe_to_remove_right is False


def test_same_doi_requires_high_title_similarity_for_safe_removal():
    records = [
        record("1", "A complete and descriptive article title", "doi:10.1000/X"),
        record("2", "A complete and descriptive article title", "https://doi.org/10.1000/x"),
    ]
    pair = find_duplicates(records)[0]
    assert pair.method == "doi"
    assert pair.safe_to_remove_right is True
