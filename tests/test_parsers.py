from pathlib import Path

from citeclean.checks import RULE_COUNT, run_checks
from citeclean.pipeline import load_document

FIXTURES = Path(__file__).parent / "fixtures"


def test_endnote_xml_parser_and_rules():
    document = load_document(FIXTURES / "sample.xml")
    assert document.source_format == "endnote-xml"
    assert len(document.records) == 3
    assert document.records[0].authors == ["Smith,  Jane", "Li, Wei"]
    issues, duplicates = run_checks(document.records)
    codes = {issue.code for issue in issues}
    assert RULE_COUNT == 15
    assert {"CC001", "CC004", "CC006", "CC010", "CC011", "CC014"} <= codes
    assert any(pair.method == "doi" and pair.safe_to_remove_right for pair in duplicates)


def test_ris_parser_reads_pages_and_unknown_tags():
    document = load_document(FIXTURES / "sample.ris")
    assert document.source_format == "ris"
    assert len(document.records) == 3
    assert document.records[0].pages == "10-25"
    assert ("N1", "must survive export") in document.records[0].raw
