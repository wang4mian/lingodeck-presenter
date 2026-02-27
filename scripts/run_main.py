#!/usr/bin/env python3
"""
LingoDeck run_main.py
---------------------
The single entry point for the LingoDeck generation pipeline.
Orchestrates the full workflow: generate → validate → report.

This is the script the AI agent should call after writing the slides HTML file.

Usage:
    python3 run_main.py \
        --slides  /path/to/slides_content.html \
        --preset  dark|light|corporate \
        --template classic|minimal|bold \
        --title   "My Presentation Title" \
        --output  /path/to/output.html

Pipeline:
    1. [generate] Inject slides into base template with selected preset
    2. [validate] Run structural checks on the generated file
    3. [report]   Print a summary and the path to the output file

Exit codes:
    0 = Success (generation + validation both passed)
    1 = Generation failed
    2 = Validation failed (file was generated but has structural errors)
"""

import argparse
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
GENERATE  = SKILL_DIR / "scripts" / "generate.py"
VALIDATE  = SKILL_DIR / "scripts" / "validate.py"


def run_step(step_name: str, cmd: list[str]) -> bool:
    """Run a subprocess step and return True if it succeeded."""
    print(f"\n{'─' * 50}")
    print(f"[STEP] {step_name}")
    print(f"       {' '.join(cmd)}")
    print(f"{'─' * 50}")
    result = subprocess.run(cmd, capture_output=False, text=True)
    if result.returncode != 0:
        print(f"[FAIL] {step_name} exited with code {result.returncode}", file=sys.stderr)
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description="LingoDeck Main Runner")
    parser.add_argument("--slides",  required=True, help="Path to the slides HTML file")
    parser.add_argument("--preset",  default="dark", choices=["dark", "light", "corporate"])
    parser.add_argument(
        "--template",
        default="classic",
        help="Template name (classic|minimal|bold)",
    )
    parser.add_argument("--title",   default="LingoDeck Presentation")
    parser.add_argument("--output",  required=True, help="Path for the output HTML file")
    parser.add_argument("--no-validate", action="store_true", help="Skip validation step")
    args = parser.parse_args()

    print("\n╔══════════════════════════════════════════╗")
    print("║         LingoDeck Generation Pipeline       ║")
    print("╚══════════════════════════════════════════╝")

    # ── Step 1: Generate ──────────────────────────────────────────────────────
    gen_ok = run_step(
        "Generate HTML",
        [
            sys.executable, str(GENERATE),
            "--slides",  args.slides,
            "--preset",  args.preset,
            "--template", args.template,
            "--title",   args.title,
            "--output",  args.output,
        ]
    )
    if not gen_ok:
        print("\n[ABORT] Generation failed. Check the slides file for syntax errors.")
        sys.exit(1)

    # ── Step 2: Validate ──────────────────────────────────────────────────────
    if not args.no_validate:
        val_ok = run_step(
            "Validate Output",
            [sys.executable, str(VALIDATE), "--file", args.output]
        )
        if not val_ok:
            print(
                "\n[WARN] Validation found issues. The file was generated but may have "
                "structural problems. Review the errors above and fix the slides content."
            )
            print(f"       Output file: {args.output}")
            sys.exit(2)

    # ── Done ──────────────────────────────────────────────────────────────────
    print("\n╔══════════════════════════════════════════╗")
    print("║              Pipeline Complete              ║")
    print("╚══════════════════════════════════════════╝")
    print(f"\n  Output:  {args.output}")
    print(f"  Preset:  {args.preset}")
    print(f"  Template: {args.template}")
    print(f"  Title:   {args.title}")
    print("\n  Open the file in a browser, then click 'Export PDF' to save as PDF.")
    print("  Shortcut: Cmd+P (Mac) / Ctrl+P (Windows)\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
