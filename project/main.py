#!/usr/bin/env python3
"""
main.py — CLI entry point for the LexisMultiAgent Legal Aid Orchestrator.

Usage examples:
  # Minimal — scenario via CLI argument
  python main.py --scenario "My landlord is withholding my security deposit..."

  # Pipe scenario from stdin
  echo "My contract has a non-compete clause..." | python main.py --stdin

  # With a RAG context file directory
  python main.py --scenario "..." --context-dir ./context_docs

  # With inline context
  python main.py --scenario "..." --context "GDPR Article 17 states..."

  # Save output to a Markdown file
  python main.py --scenario "..." --output report.md

  # Use a different Groq model
  python main.py --scenario "..." --model mixtral-8x7b-32768
"""

import argparse
import sys
import textwrap
from pathlib import Path

from dotenv import load_dotenv

from legal_aid import run_orchestrator, build_context

# Load .env automatically (silently ignored if the file does not exist)
load_dotenv()


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lexis-multiagent",
        description="LexisMultiAgent — AI Legal Aid Orchestrator (Groq-powered)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(__doc__ or ""),
    )
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--scenario", "-s",
        metavar="TEXT",
        help="Legal problem scenario as a quoted string.",
    )
    input_group.add_argument(
        "--stdin",
        action="store_true",
        help="Read the scenario from standard input (pipe-friendly).",
    )
    parser.add_argument(
        "--context", "-c",
        metavar="TEXT",
        default="",
        help="Optional inline regulatory / factual context string.",
    )
    parser.add_argument(
        "--context-dir", "-d",
        metavar="DIR",
        default="",
        help="Directory of .txt/.md files to use as RAG context.",
    )
    parser.add_argument(
        "--model", "-m",
        default="llama3-70b-8192",
        help="Groq model to use (default: llama3-70b-8192).",
    )
    parser.add_argument(
        "--output", "-o",
        metavar="FILE",
        default="",
        help="Save the Markdown report to this file path.",
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress agent progress messages; print only the final report.",
    )
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    # ── Read scenario ──
    if args.stdin:
        print("Reading scenario from stdin (press Ctrl+D / Ctrl+Z when done)…")
        scenario = sys.stdin.read().strip()
        if not scenario:
            parser.error("Stdin was empty. Provide a legal scenario.")
    else:
        scenario = args.scenario.strip()
        if not scenario:
            parser.error("--scenario cannot be empty.")

    # ── Build context ──
    context = build_context(
        context_string=args.context,
        context_dir=args.context_dir,
    )

    # ── Suppress progress output if --quiet ──
    if args.quiet:
        import io
        import contextlib
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            result = run_orchestrator(scenario=scenario, context=context, model=args.model)
    else:
        print("\n╔══════════════════════════════════════════════════════╗")
        print("║   LexisMultiAgent — Legal Aid Orchestrator           ║")
        print("╚══════════════════════════════════════════════════════╝\n")
        print("▶ Dispatching scenario to specialized agents…\n")
        result = run_orchestrator(scenario=scenario, context=context, model=args.model)
        print()

    # ── Render Markdown report ──
    report = result.render_markdown()

    # ── Output ──
    if args.output:
        out_path = Path(args.output)
        out_path.write_text(report, encoding="utf-8")
        if not args.quiet:
            print(f"✔ Report saved to: {out_path.resolve()}")
    else:
        print(report)


if __name__ == "__main__":
    main()
