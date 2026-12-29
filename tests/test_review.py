import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/shield-safe/scripts/review.py"
sys.path.insert(0, str(SCRIPT.parent))
import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name).resolve(strict=True) / "input.json"
        self.data = dict(project=7, release=2, environment="production", checks={})
        self.old = review.load(ROOT / "examples/prior.json")

    def run_review(self, old=None):
        self.file.write_text(json.dumps(self.data), encoding="utf-8")
        return review.review(review.load(self.file), old)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args],
                              capture_output=True, encoding="utf-8")

    def test_empty(self):
        self.assertEqual(self.run_review()["counts"]["NOT_VERIFIED"], 33)
        self.assertEqual(self.cli(self.file).returncode, 3)

    def test_complete(self):
        self.data["checks"] = {k: dict(status="PASS", source=v["source"], ref=f"E-{i}")
                               for i, (k, v) in enumerate(review.RULES.items(), 1)}
        self.assertEqual(self.run_review()["decision"], "REVIEW_COMPLETE")
        self.assertEqual(self.cli(self.file).returncode, 0)
        for state in review.PENDING:
            self.data["checks"]["AUTH01"] = dict(status=state)
            self.assertEqual(self.run_review()["decision"], "INCOMPLETE")
        self.data["checks"]["AUTH01"] = dict(status="PASS", source="settings", ref="E-34")
        self.data["environment"] = "local"
        self.assertEqual(self.run_review()["decision"], "INCOMPLETE")

    def test_all_excluded(self):
        self.data["checks"] = {k: dict(status="NOT_APPLICABLE", source="scope", ref="E-1")
                               for k in review.RULES}
        self.assertEqual(self.run_review()["decision"], "INCOMPLETE")

    def test_no_silent_closure(self):
        self.assertEqual(self.run_review(self.old)["decision"], "HOLD")
        self.data["checks"]["AUTH01"] = dict(status="PASS", source="settings", ref="E-1")
        result = self.run_review(self.old)
        self.assertEqual(result["controls"][0]["retest"], "OPEN")
        self.assertEqual(result["counts"]["PASS"], 0)

    def test_wrong_baseline(self):
        for key, value in (("environment", "local"), ("release", 1), ("project", 8)):
            with self.assertRaises(ValueError):
                self.run_review(dict(self.old, **{key: value if key != "release" else 2}))

    def test_bad_records(self):
        for item in [dict(status="PASS"), dict(status="PASS", source="test", ref="E-1"),
                     dict(status="NOT_APPLICABLE"), dict(status="FAIL", source="settings", ref="E-01"),
                     dict(status="ERROR", detail="private"), dict(status="OK")]:
            self.data["checks"]["AUTH01"] = item
            with self.assertRaises(ValueError):
                self.run_review()

    def test_no_raw_echo(self):
        for raw in ['{"private":"secret-text"}', '{"checks":{},"checks":{}}', "x"*131073]:
            self.file.write_text(raw, encoding="utf-8")
            p = self.cli(self.file)
            self.assertEqual(p.returncode, 2)
            self.assertNotIn("secret-text", p.stdout + p.stderr)

    def test_template(self):
        self.file.write_text(self.cli("--template").stdout, encoding="utf-8")
        self.assertEqual(len(review.load(self.file)["checks"]), 33)

    def test_reports(self):
        args = [ROOT / "examples/current.json", "--previous", ROOT / "examples/prior.json"]
        for lang in ["en", "ko"]:
            p = self.cli(*args, "--lang", lang)
            self.assertEqual(p.returncode, 1)
            self.assertIn("RETEST_PASS", p.stdout)
            self.assertIn("OPEN", p.stdout)
            self.assertIn("배포" if lang == "ko" else "deploy", p.stdout)
        self.assertEqual(json.loads(self.cli(*args, "--json").stdout)["decision"], "HOLD")
