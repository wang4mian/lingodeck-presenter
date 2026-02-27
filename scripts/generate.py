#!/usr/bin/env python3
"""
LingoDeck generate.py
---------------------
Injects user-provided slide HTML blocks into the base template and applies
the selected style preset. Outputs a single, self-contained HTML file.

Usage:
    python3 generate.py \
        --slides  /path/to/slides_content.html \
        --preset  dark|light|corporate \
        --template classic|minimal|bold \
        --title   "My Presentation Title" \
        --output  /path/to/output.html

The `--slides` file should contain ONLY the <section class="slide ..."> blocks,
one after another, with no surrounding HTML.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────────────
SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_ROOT = SKILL_DIR / "assets" / "templates"
DEFAULT_TEMPLATE = "classic"
TITLE_TAG_RE = re.compile(r"<title>.*?</title>", flags=re.IGNORECASE | re.DOTALL)
SLIDE_MARKER_RE = re.compile(r"<!-- ===== SLIDES (START|END) ===== -->")

# ── Style Presets (mirrored from STYLE_PRESETS.md) ───────────────────────────
PRESETS = {
    "dark": {
        "--background":  "#212737",
        "--foreground":  "#eaedf3",
        "--accent":      "#ff6b01",
        "--muted":       "#343f60",
        "--border":      "#3d4663",
        "--surface":     "#2a3249",
        "--surface-2":   "#323b56",
        "--body-bg":     "#111520",
        "--cover-bg":    "linear-gradient(135deg, #1a2035 0%, #212737 60%, #2a1f3d 100%)",
    },
    "light": {
        "--background":  "#fdfdfd",
        "--foreground":  "#282728",
        "--accent":      "#006cac",
        "--muted":       "#e6e6e6",
        "--border":      "#ece9e9",
        "--surface":     "#f4f4f4",
        "--surface-2":   "#ebebeb",
        "--body-bg":     "#e8e8e8",
        "--cover-bg":    "linear-gradient(135deg, #e8f0fe 0%, #fdfdfd 60%, #fce8e6 100%)",
    },
    "corporate": {
        "--background":  "#ffffff",
        "--foreground":  "#1d2c4e",
        "--accent":      "#c9a46a",
        "--muted":       "#f0f2f5",
        "--border":      "#e4e6eb",
        "--surface":     "#f8f9fa",
        "--surface-2":   "#f0f2f5",
        "--body-bg":     "#dce1e9",
        "--cover-bg":    "linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%)",
    },
}


def available_templates() -> list[str]:
    names: set[str] = set()
    if not TEMPLATE_ROOT.exists():
        return []

    for child in TEMPLATE_ROOT.iterdir():
        if child.is_dir() and (child / "base.html").exists():
            names.add(child.name)
        elif child.is_file() and child.suffix == ".html":
            names.add(child.stem)

    # Legacy single-template layout: assets/templates/base.html
    if (TEMPLATE_ROOT / "base.html").exists():
        names.add("classic")
        names.add("base")

    return sorted(names)


def resolve_template_path(template_name: str) -> Path | None:
    name = (template_name or DEFAULT_TEMPLATE).strip().lower()
    if name == "default":
        name = DEFAULT_TEMPLATE

    dir_candidate = TEMPLATE_ROOT / name / "base.html"
    if dir_candidate.exists():
        return dir_candidate

    file_candidate = TEMPLATE_ROOT / f"{name}.html"
    if file_candidate.exists():
        return file_candidate

    # Backward-compatible fallback.
    if name in {"classic", "base"}:
        legacy = TEMPLATE_ROOT / "base.html"
        if legacy.exists():
            return legacy

    return None


def apply_preset(template_html: str, preset_name: str) -> str:
    """Inject CSS variable overrides into the <style> block of the template."""
    selected_preset = preset_name.lower()
    preset = PRESETS.get(selected_preset, PRESETS["dark"])

    # Build a :root override block
    override_lines = ["    :root {"]
    for k, v in preset.items():
        override_lines.append(f"      {k}: {v};")
    override_lines.append("    }")
    override_block = "\n".join(override_lines)

    # Insert right before the closing </style> tag of the first <style> block
    output = template_html.replace(
        "/* ===== END PRESET OVERRIDE ===== */",
        f"{override_block}\n    /* ===== END PRESET OVERRIDE ===== */"
    )

    # Also update body background and cover gradient in JS section
    body_bg = preset["--body-bg"]
    cover_bg = preset["--cover-bg"]
    output = output.replace(
        "/* PRESET_BODY_BG */",
        f"document.body.style.background = '{body_bg}';"
    )
    output = output.replace(
        "/* PRESET_COVER_BG */",
        f"el.style.background = '{cover_bg}';"
    )

    # Ensure first render also reflects the selected preset, not just CSS vars.
    output = output.replace("background: #111520;", f"background: {body_bg};", 1)
    output = output.replace(
        "background: linear-gradient(135deg, #1a2035 0%, #212737 60%, #2a1f3d 100%);",
        f"background: {cover_bg};",
        1,
    )
    output = output.replace(
        "let isDark = true;",
        f"let isDark = {'true' if selected_preset == 'dark' else 'false'};",
        1,
    )

    return output


def inject_slides(template_html: str, slides_html: str, title: str) -> str:
    """Replace the example slides in the template with user-provided slides."""
    safe_title = html.escape(title, quote=True)
    if TITLE_TAG_RE.search(template_html):
        rendered = TITLE_TAG_RE.sub(f"<title>{safe_title}</title>", template_html, count=1)
    else:
        rendered = template_html.replace("</head>", f"  <title>{safe_title}</title>\n</head>", 1)

    # Find the marker comments in the template and replace the content between them
    start_marker = "<!-- ===== SLIDES START ===== -->"
    end_marker = "<!-- ===== SLIDES END ===== -->"
    start_idx = rendered.find(start_marker)
    end_idx = rendered.find(end_marker)

    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        # Fallback: inject slides between toolbar and script (or before </body>).
        print(
            "[WARN] Slide markers not found in template. Using fallback injection.",
            file=sys.stderr,
        )
        between_toolbar_and_script = re.compile(
            r"(<div id=\"toolbar\".*?</div>)(.*?)(<script>)",
            flags=re.DOTALL,
        )
        match = between_toolbar_and_script.search(rendered)
        if match:
            return between_toolbar_and_script.sub(rf"\1\n\n{slides_html}\n\n\3", rendered, count=1)

        return rendered.replace("</body>", f"\n{slides_html}\n</body>", 1)

    before = rendered[:start_idx + len(start_marker)]
    after = rendered[end_idx:]
    return f"{before}\n\n{slides_html}\n\n{after}"


def main():
    parser = argparse.ArgumentParser(description="LingoDeck HTML Generator")
    parser.add_argument("--slides",  required=True, help="Path to the slides HTML file")
    parser.add_argument("--preset",  default="dark", choices=["dark", "light", "corporate"])
    parser.add_argument(
        "--template",
        default=DEFAULT_TEMPLATE,
        help="Template name (e.g. classic, minimal, bold)",
    )
    parser.add_argument("--title",   default="LingoDeck Presentation")
    parser.add_argument("--output",  required=True, help="Path for the output HTML file")
    args = parser.parse_args()

    # Read base template
    template_path = resolve_template_path(args.template)
    if template_path is None:
        templates = ", ".join(available_templates()) or "(none found)"
        print(f"[ERROR] Unknown template: {args.template}", file=sys.stderr)
        print(f"        Available templates: {templates}", file=sys.stderr)
        sys.exit(1)
    template_html = template_path.read_text(encoding="utf-8")

    # Read slides content
    slides_path = Path(args.slides)
    if not slides_path.exists():
        print(f"[ERROR] Slides file not found: {slides_path}", file=sys.stderr)
        sys.exit(1)
    slides_html = slides_path.read_text(encoding="utf-8")
    # Strip any slide markers that might be present in the content file
    slides_html = SLIDE_MARKER_RE.sub("", slides_html).strip()

    # Process
    output_html = apply_preset(template_html, args.preset)
    output_html = inject_slides(output_html, slides_html, args.title)

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output_html, encoding="utf-8")

    print(f"[OK] Generated: {output_path}")
    print(f"     Preset:    {args.preset}")
    print(f"     Template:  {args.template}")
    print(f"     Title:     {args.title}")


if __name__ == "__main__":
    main()
