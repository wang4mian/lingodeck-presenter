#!/usr/bin/env python3
"""Command line interface for LingoDeck Presenter."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = REPO_ROOT / "scripts"
TEMPLATE_DIR = REPO_ROOT / "assets" / "templates"
RUN_MAIN = SCRIPT_DIR / "run_main.py"
VALIDATE = SCRIPT_DIR / "validate.py"


def list_templates() -> list[str]:
    names: set[str] = set()
    if not TEMPLATE_DIR.exists():
        return []

    for child in TEMPLATE_DIR.iterdir():
        if child.is_dir() and (child / "base.html").exists():
            names.add(child.name)

    if (TEMPLATE_DIR / "base.html").exists():
        names.add("base")
        names.add("classic")

    return sorted(names)


def run_command(cmd: list[str]) -> int:
    result = subprocess.run(cmd, check=False)
    return result.returncode


def cmd_build(args: argparse.Namespace) -> int:
    cmd = [
        sys.executable,
        str(RUN_MAIN),
        "--slides",
        args.slides,
        "--preset",
        args.preset,
        "--template",
        args.template,
        "--title",
        args.title,
        "--output",
        args.output,
    ]
    if args.no_validate:
        cmd.append("--no-validate")
    return run_command(cmd)


def cmd_validate(args: argparse.Namespace) -> int:
    cmd = [sys.executable, str(VALIDATE), "--file", args.file]
    if args.strict:
        cmd.append("--strict")
    return run_command(cmd)


def cmd_templates(_: argparse.Namespace) -> int:
    templates = list_templates()
    if not templates:
        print("No templates found.", file=sys.stderr)
        return 1

    print("Available templates:")
    for name in templates:
        print(f"- {name}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lingodeck",
        description="Generate and validate LingoDeck HTML presentations.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser("build", help="Run generate + validate pipeline")
    build.add_argument("--slides", required=True, help="Path to slide section HTML input")
    build.add_argument("--preset", default="dark", choices=["dark", "light", "corporate"])
    build.add_argument("--template", default="classic", help="Template name")
    build.add_argument("--title", default="LingoDeck Presentation")
    build.add_argument("--output", required=True, help="Output HTML path")
    build.add_argument("--no-validate", action="store_true", help="Skip validation")
    build.set_defaults(handler=cmd_build)

    validate = subparsers.add_parser("validate", help="Validate an existing HTML deck")
    validate.add_argument("--file", required=True, help="Generated HTML path")
    validate.add_argument("--strict", action="store_true", help="Treat warnings as errors")
    validate.set_defaults(handler=cmd_validate)

    templates = subparsers.add_parser("templates", help="List available templates")
    templates.set_defaults(handler=cmd_templates)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    code = args.handler(args)
    raise SystemExit(code)


if __name__ == "__main__":
    main()

