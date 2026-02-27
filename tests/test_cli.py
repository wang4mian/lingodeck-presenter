import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "lingodeck.cli", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class LingoDeckCliTests(unittest.TestCase):
    def test_templates_command_lists_default_templates(self) -> None:
        result = run_cli("templates")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("classic", result.stdout)
        self.assertIn("minimal", result.stdout)
        self.assertIn("bold", result.stdout)

    def test_build_command_supports_template_selector(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output_path = Path(tmp) / "cli-output.html"
            result = run_cli(
                "build",
                "--slides",
                "examples/slides_content_quickstart.html",
                "--preset",
                "light",
                "--template",
                "bold",
                "--title",
                "CLI Template Test",
                "--output",
                str(output_path),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(output_path.exists())
            html_output = output_path.read_text(encoding="utf-8")
            self.assertIn('data-template="bold"', html_output)


if __name__ == "__main__":
    unittest.main()
