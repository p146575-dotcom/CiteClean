"""Command-line interface for CiteClean."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .fixes import apply_fix_plan, build_fix_plan
from .pipeline import analyze_file, export_document
from .report import write_html_report


def _threshold(value: str) -> float:
    number = float(value)
    if not 0.75 <= number <= 1.0:
        raise argparse.ArgumentTypeError("threshold must be between 0.75 and 1.0")
    return number


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="citeclean",
        description="Check and safely clean EndNote XML and RIS reference libraries.",
    )
    parser.add_argument("--version", action="version", version=f"CiteClean {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser("check", help="Analyze a library and write an HTML report.")
    check.add_argument("input", type=Path)
    check.add_argument("--report", type=Path, default=Path("citeclean-report.html"))
    check.add_argument("--threshold", type=_threshold, default=0.92)
    check.add_argument("--fail-on", choices=("error", "warning", "never"), default="error")

    fix = subparsers.add_parser(
        "fix", help="Preview safe fixes by default; use --apply to write a new library."
    )
    fix.add_argument("input", type=Path)
    fix.add_argument("--report", type=Path, default=Path("citeclean-fix-preview.html"))
    fix.add_argument("--threshold", type=_threshold, default=0.92)
    fix.add_argument("--deduplicate", choices=("none", "exact"), default="none")
    fix.add_argument("--apply", action="store_true", help="Apply the plan and export a new file.")
    fix.add_argument("--output", type=Path, help="Required with --apply.")
    fix.add_argument("--overwrite", action="store_true", help="Allow replacing an existing output.")
    return parser


def _ensure_report_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _run_check(args: argparse.Namespace) -> int:
    result = analyze_file(args.input, args.threshold)
    _ensure_report_parent(args.report)
    write_html_report(result, args.report)
    counts = result.counts
    print(
        f"Checked {len(result.document.records)} records: "
        f"{counts['error']} errors, {counts['warning']} warnings, "
        f"{len(result.duplicates)} duplicate pairs."
    )
    print(f"Report: {args.report.resolve()}")
    if args.fail_on == "error" and counts["error"]:
        return 1
    if args.fail_on == "warning" and (counts["error"] or counts["warning"]):
        return 1
    return 0


def _run_fix(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    if args.apply and args.output is None:
        parser.error("fix --apply requires --output")
    if not args.apply and args.output is not None:
        parser.error("--output is only used with --apply")
    result = analyze_file(args.input, args.threshold)
    plan = build_fix_plan(result.document, result.duplicates, args.deduplicate)
    result.fix_plan = plan
    mode = "preview"
    if args.apply:
        input_resolved = args.input.resolve()
        output_resolved = args.output.resolve()
        if input_resolved == output_resolved and not args.overwrite:
            parser.error(
                "refusing to overwrite the input; choose another --output or add --overwrite"
            )
        if args.output.exists() and not args.overwrite:
            parser.error("output exists; choose another path or add --overwrite")
        expected_suffix = ".xml" if result.document.source_format == "endnote-xml" else ".ris"
        if args.output.suffix.casefold() != expected_suffix:
            parser.error(f"output must use {expected_suffix} for this input format")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        apply_fix_plan(result.document, plan)
        export_document(result.document, args.output, set(plan.remove_record_ids))
        mode = "applied"
        print(f"Cleaned library: {args.output.resolve()}")
    _ensure_report_parent(args.report)
    write_html_report(result, args.report, mode=mode)
    print(
        f"{'Applied' if args.apply else 'Previewed'} {len(plan.actions)} field fixes and "
        f"{len(plan.remove_record_ids)} conservative removals."
    )
    print(f"Report: {args.report.resolve()}")
    if not args.apply:
        print("No library file was changed. Add --apply --output PATH to write the result.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            return _run_check(args)
        return _run_fix(args, parser)
    except (OSError, ValueError) as exc:
        print(f"citeclean: {exc}", file=sys.stderr)
        return 2
