from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile
import unittest

from optimus.demo import render_report, run_demo


class DemoTests(unittest.TestCase):
    def test_fixture_expectations(self):
        exchanges = run_demo()
        self.assertTrue(exchanges)
        self.assertEqual(len({exchange.id for exchange in exchanges}), len(exchanges))
        self.assertEqual({exchange.expected_status for exchange in exchanges},
                         {"verified", "discrepancy", "incomplete", "unsupported"})
        for exchange in exchanges:
            with self.subTest(exchange=exchange.id):
                self.assertEqual(exchange.result.status, exchange.expected_status)

    def test_html_escapes_transcript_text(self):
        first, *_ = run_demo()
        exchange = replace(first, pilot="<script>demo</script>")
        report = render_report([exchange])
        self.assertIn("&lt;script&gt;demo&lt;/script&gt;", report)
        self.assertNotIn("<script>", report)


class CommandLineTests(unittest.TestCase):
    def test_direct_script_runs_demo_from_another_directory(self):
        root = Path(__file__).resolve().parents[1]
        process = subprocess.run(
            [sys.executable, str(root / "optimus" / "__main__.py")],
            cwd=root / "optimus", capture_output=True, text=True, encoding="utf-8", check=True,
        )
        self.assertEqual(len(json.loads(process.stdout)), len(run_demo()))

    def test_check_returns_structured_field_evidence(self):
        process = subprocess.run(
            [sys.executable, "-m", "optimus", "check", "--controller", "Heading 160",
             "--pilot", "Heading 161"],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        result = json.loads(process.stdout)
        self.assertEqual(result["status"], "discrepancy")
        self.assertEqual(result["checks"], [
            {"field": "heading", "expected": "160", "received": "161", "outcome": "mismatch"},
        ])

    def test_blank_transcript_is_usage_error(self):
        process = subprocess.run(
            [sys.executable, "-m", "optimus", "check", "--controller", "", "--pilot", "Roger"],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(process.returncode, 2)
        self.assertIn("Both transcripts must contain text", process.stderr)

    def test_demo_writes_utf8_html_and_json(self):
        with NamedTemporaryFile(dir=Path.cwd(), suffix=".html", delete=False) as temporary:
            report = Path(temporary.name)
        self.addCleanup(report.unlink)
        process = subprocess.run(
            [sys.executable, "-m", "optimus", "demo", "--html", str(report)],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        exchanges = json.loads(process.stdout)
        content = report.read_text(encoding="utf-8")
        self.assertEqual(len(exchanges), content.count("<article>"))
        self.assertIn("For academic demonstration only", content)
        self.assertIn("runway_side", content)
        self.assertIn("unrecognized clause", content)


if __name__ == "__main__":
    unittest.main()
