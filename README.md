# LingoDeck Presenter

[![CI](https://github.com/wang4mian/lingodeck-presenter/actions/workflows/ci.yml/badge.svg)](https://github.com/wang4mian/lingodeck-presenter/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![Release](https://img.shields.io/github/v/release/wang4mian/lingodeck-presenter?sort=semver)](https://github.com/wang4mian/lingodeck-presenter/releases)

**Make polished slides from structured content, not pixel pushing.**

LingoDeck Presenter is an AI skill + script pipeline that turns slide blocks into a ready-to-export HTML deck with consistent design and built-in PDF export.

- Zero frontend framework dependencies
- One command pipeline: `build (generate -> validate)`
- AI-friendly structure: explicit layout classes and reusable content blocks
- Browser-native export: open HTML, click `Export PDF`
- Multi-template support: `classic`, `minimal`, `bold`

---

## 30-Second Quick Start

```bash
git clone https://github.com/wang4mian/lingodeck-presenter
cd lingodeck-presenter
python3 -m lingodeck.cli build \
  --slides examples/slides_content_quickstart.html \
  --preset dark \
  --template classic \
  --title "LingoDeck Quick Start" \
  --output /tmp/lingodeck/presentation.html
```

Then open `/tmp/lingodeck/presentation.html` in your browser and click **Export PDF**.

---

## What Makes This Different

1. **Content-Design Separation**
   The AI only generates slide sections. Design system stays fixed in one template.
2. **Deterministic Layout System**
   Each slide must use one known layout class (`cover`, `section`, `content`, `two-col`, `image-only`).
3. **Validation Gate**
   Output is checked for missing required sections, invalid layout usage, empty slides, and unclosed tags.
4. **Portable Skill Workflow**
   `SKILL.md` uses path strategy (`SKILL_ROOT`, `WORK_DIR`) instead of machine-specific absolute paths.
5. **Template Routing**
   `--template` selects a visual system without changing content blocks.

---

## Repository Structure

```text
lingodeck-presenter/
├── SKILL.md
├── README.md
├── LICENSE
├── assets/
│   └── templates/
│       ├── base.html                 # legacy fallback template
│       ├── classic/base.html
│       ├── minimal/base.html
│       └── bold/base.html
├── scripts/
│   ├── run_main.py
│   ├── generate.py
│   └── validate.py
├── lingodeck/
│   └── cli.py
├── references/
│   ├── STYLE_PRESETS.md
│   ├── BLOCK_REFERENCE.md
│   └── TROUBLESHOOTING.md
├── tests/
│   ├── test_cli.py
│   └── test_pipeline.py
└── examples/
    ├── example-presentation.html
    └── slides_content_quickstart.html
```

---

## Style Presets

| Preset | Description | Best For |
| :--- | :--- | :--- |
| `dark` | High-contrast dark with orange accent | Tech demos, internal reviews |
| `light` | Clean light theme with blue accent | Reports, docs, classroom decks |
| `corporate` | Formal navy + gold style | Investor, strategy, sales decks |

Reference: `references/STYLE_PRESETS.md`

---

## Templates

| Template | Visual Direction |
| :--- | :--- |
| `classic` | Balanced default, high readability |
| `minimal` | Compact spacing, lighter chrome |
| `bold` | Strong typography and higher visual contrast |

List templates from CLI:

```bash
python3 -m lingodeck.cli templates
```

---

## Slide Layouts

| Layout Class | Use Case |
| :--- | :--- |
| `.slide.cover` | Opening / closing slides |
| `.slide.section` | Section transitions |
| `.slide.content` | Standard narrative content |
| `.slide.two-col` | Side-by-side comparisons |
| `.slide.image-only` | Full visual slides |

Reference: `references/BLOCK_REFERENCE.md`

---

## Pipeline Commands

### Install local CLI entrypoint (optional)

```bash
python3 -m pip install -e .
lingodeck templates
```

### Build (recommended)

```bash
python3 -m lingodeck.cli build \
  --slides examples/slides_content_quickstart.html \
  --preset light \
  --template minimal \
  --title "Q2 Business Review" \
  --output /tmp/lingodeck/q2-review.html
```

### Generate only

```bash
python3 scripts/generate.py \
  --slides examples/slides_content_quickstart.html \
  --preset corporate \
  --template bold \
  --title "Board Update" \
  --output /tmp/lingodeck/board-update.html
```

### Validate generated deck

```bash
python3 scripts/validate.py --file /tmp/lingodeck/board-update.html
```

### Full pipeline script (legacy-compatible)

```bash
python3 scripts/run_main.py \
  --slides examples/slides_content_quickstart.html \
  --preset light \
  --template classic \
  --title "Q2 Business Review" \
  --output /tmp/lingodeck/q2-review.html
```

Exit codes:

- `0`: generation and validation passed
- `1`: generation failed
- `2`: validation failed

---

## Quality and Safety

- Title injection is escaped before writing `<title>...</title>`
- Validation checks run in CI and locally
- CI blocks regressions on pull requests

---

## Local Development

### Lint

```bash
ruff check scripts tests
```

### Test

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

### Combined

```bash
make ci
```

---

## Open Source Workflow

- Read `CONTRIBUTING.md` before opening a PR
- Use provided issue templates for bugs/features
- Follow `CODE_OF_CONDUCT.md`
- Report vulnerabilities through `SECURITY.md`

---

## Roadmap (Near Term)

1. CLI install experience (`lingodeck` command)
2. Multi-template architecture (`--template`)
3. More real-world examples (pitch, product launch, training)
4. Stronger diagnostics with error codes and quick fixes

---

## License

MIT. See `LICENSE`.
