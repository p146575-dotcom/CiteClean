"""Standalone local HTML report generation."""

# ruff: noqa: E501 -- Long lines keep the embedded standalone HTML readable as a template.

from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path

from .models import AnalysisResult


def _e(value: object) -> str:
    return escape(str(value), quote=True)


def render_html(result: AnalysisResult, mode: str = "check") -> str:
    counts = result.counts
    records = {record.record_id: record for record in result.document.records}
    issue_rows = (
        "".join(
            f"<tr><td><span class='badge {_e(issue.severity)}'>{_e(issue.severity)}</span></td>"
            f"<td><code>{_e(issue.code)}</code></td><td>{_e(issue.record_id)}</td>"
            f"<td>{_e(records[issue.record_id].display_title())}</td><td>{_e(issue.field)}</td>"
            f"<td>{_e(issue.message)}<small>{_e(issue.suggestion)}</small></td></tr>"
            for issue in result.issues
        )
        or "<tr><td colspan='6' class='empty'>No issues found.</td></tr>"
    )
    duplicate_rows = (
        "".join(
            f"<tr><td>{_e(pair.left_id)}</td><td>{_e(pair.right_id)}</td>"
            f"<td>{_e(pair.method.upper())}</td><td>{pair.score:.1%}</td>"
            f"<td>{'Yes' if pair.safe_to_remove_right else 'No — review manually'}</td></tr>"
            for pair in result.duplicates
        )
        or "<tr><td colspan='5' class='empty'>No duplicate candidates found.</td></tr>"
    )

    plan = result.fix_plan
    action_rows = ""
    removals = ""
    if plan is not None:
        action_rows = (
            "".join(
                f"<tr><td>{_e(action.record_id)}</td><td>{_e(action.field)}</td>"
                f"<td><del>{_e(action.before)}</del></td><td><ins>{_e(action.after)}</ins></td>"
                f"<td>{_e(action.reason)}</td></tr>"
                for action in plan.actions
            )
            or "<tr><td colspan='5' class='empty'>No deterministic field fixes proposed.</td></tr>"
        )
        removals = ", ".join(_e(item) for item in plan.remove_record_ids) or "None"

    fix_section = ""
    if plan is not None:
        fix_section = f"""
        <section>
          <h2>Safe fix {"result" if mode == "applied" else "preview"}</h2>
          <p class="note">Only deterministic normalization is applied. Fuzzy-title matches are never deleted automatically.</p>
          <table><thead><tr><th>Record</th><th>Field</th><th>Before</th><th>After</th><th>Reason</th></tr></thead>
          <tbody>{action_rows}</tbody></table>
          <p><strong>Conservatively removed duplicate record IDs:</strong> {removals}</p>
        </section>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CiteClean report — {_e(result.document.source_path.name)}</title>
<style>
:root{{--ink:#17202a;--muted:#667085;--line:#e4e7ec;--paper:#fff;--bg:#f6f7f9;--accent:#275d52}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}}
main{{max-width:1180px;margin:36px auto;padding:0 20px 60px}} header{{background:linear-gradient(135deg,#183d36,#347c6d);color:white;border-radius:18px;padding:28px 32px;box-shadow:0 12px 28px #173d3624}}
h1{{margin:0 0 6px;font-size:32px}} h2{{font-size:21px;margin:0 0 14px}} .meta{{opacity:.85}}
.cards{{display:grid;grid-template-columns:repeat(4,minmax(120px,1fr));gap:14px;margin:18px 0}}
.card,section{{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:20px;box-shadow:0 4px 14px #1018280a}}
.card strong{{display:block;font-size:27px}} .card span,.note,small{{color:var(--muted)}} section{{margin-top:18px;overflow:auto}}
table{{border-collapse:collapse;width:100%;min-width:780px}} th,td{{border-bottom:1px solid var(--line);padding:10px 9px;text-align:left;vertical-align:top}} th{{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}}
.badge{{display:inline-block;border-radius:999px;padding:2px 8px;font-weight:650}} .error{{background:#fee4e2;color:#b42318}} .warning{{background:#fef0c7;color:#93370d}} .info{{background:#e0f2fe;color:#075985}}
small{{display:block;margin-top:3px}} code{{background:#f2f4f7;padding:2px 5px;border-radius:5px}} del{{color:#b42318}} ins{{color:#067647;text-decoration:none}} .empty{{text-align:center;color:var(--muted);padding:24px}}
@media(max-width:700px){{.cards{{grid-template-columns:repeat(2,1fr)}}header{{padding:22px}}}}
</style>
</head>
<body><main>
<header><h1>CiteClean</h1><div class="meta">{_e(result.document.source_path)} · {_e(result.document.source_format)} · generated {_e(datetime.now().astimezone().isoformat(timespec="seconds"))}</div></header>
<div class="cards">
  <div class="card"><strong>{len(result.document.records)}</strong><span>records</span></div>
  <div class="card"><strong>{counts["error"]}</strong><span>errors</span></div>
  <div class="card"><strong>{counts["warning"]}</strong><span>warnings</span></div>
  <div class="card"><strong>{len(result.duplicates)}</strong><span>duplicate pairs</span></div>
</div>
<section><h2>Issues</h2><table><thead><tr><th>Severity</th><th>Rule</th><th>Record</th><th>Title</th><th>Field</th><th>Finding</th></tr></thead><tbody>{issue_rows}</tbody></table></section>
<section><h2>Duplicate candidates</h2><table><thead><tr><th>Keep candidate</th><th>Review candidate</th><th>Match</th><th>Title score</th><th>Safe auto-removal</th></tr></thead><tbody>{duplicate_rows}</tbody></table></section>
{fix_section}
<p class="note">CiteClean 0.1.0 works locally and does not upload library data.</p>
</main></body></html>"""


def write_html_report(result: AnalysisResult, output_path: str | Path, mode: str = "check") -> None:
    Path(output_path).write_text(render_html(result, mode), encoding="utf-8")
