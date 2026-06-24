from pathlib import Path

from citeclean.checks import run_checks
from citeclean.fixes import apply_fix_plan, build_fix_plan
from citeclean.pipeline import export_document, load_document

FIXTURES = Path(__file__).parent / "fixtures"


def test_xml_fix_export_preserves_unknown_and_removes_only_safe_duplicate(tmp_path):
    document = load_document(FIXTURES / "sample.xml")
    _, duplicates = run_checks(document.records)
    plan = build_fix_plan(document, duplicates, deduplicate="exact")
    assert "2" in plan.remove_record_ids
    apply_fix_plan(document, plan)
    output = tmp_path / "cleaned.xml"
    export_document(document, output, set(plan.remove_record_ids))
    text = output.read_text(encoding="utf-8")
    assert "must survive export" in text
    cleaned = load_document(output)
    assert len(cleaned.records) == 2
    assert cleaned.records[0].doi == "10.1234/abc.1"
    assert cleaned.records[0].title == "Consumer trust in digital platforms"


def test_ris_fix_export_preserves_unknown_tag(tmp_path):
    document = load_document(FIXTURES / "sample.ris")
    _, duplicates = run_checks(document.records)
    plan = build_fix_plan(document, duplicates, deduplicate="exact")
    apply_fix_plan(document, plan)
    output = tmp_path / "cleaned.ris"
    export_document(document, output, set(plan.remove_record_ids))
    text = output.read_text(encoding="utf-8")
    assert "N1  - must survive export" in text
    assert "DO  - 10.1234/abc.1" in text
    assert len(load_document(output).records) == 2
