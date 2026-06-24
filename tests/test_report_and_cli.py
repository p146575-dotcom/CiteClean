from pathlib import Path

from citeclean.cli import main
from citeclean.pipeline import analyze_file
from citeclean.report import render_html

FIXTURES = Path(__file__).parent / "fixtures"


def test_report_escapes_untrusted_record_content():
    result = analyze_file(FIXTURES / "sample.ris")
    result.document.records[0].title = "<script>alert(1)</script>"
    result.issues[0] = result.issues[0].__class__(
        result.issues[0].code,
        result.issues[0].severity,
        "R1",
        result.issues[0].field,
        result.issues[0].message,
        result.issues[0].suggestion,
    )
    html = render_html(result)
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "<script>alert(1)</script>" not in html


def test_cli_preview_never_writes_a_library(tmp_path):
    report = tmp_path / "preview.html"
    code = main(["fix", str(FIXTURES / "sample.xml"), "--report", str(report)])
    assert code == 0
    assert report.exists()
    assert list(tmp_path.glob("*.xml")) == []


def test_cli_apply_requires_explicit_output_and_writes_copy(tmp_path):
    output = tmp_path / "cleaned.ris"
    report = tmp_path / "applied.html"
    code = main(
        [
            "fix",
            str(FIXTURES / "sample.ris"),
            "--deduplicate",
            "exact",
            "--apply",
            "--output",
            str(output),
            "--report",
            str(report),
        ]
    )
    assert code == 0
    assert output.exists()
    assert report.exists()
