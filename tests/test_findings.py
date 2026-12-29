import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/shield-safe/scripts/findings.py"
SAMPLES = ROOT / "examples/scans"
BOTH = ["--gitleaks", SAMPLES/"gitleaks.json", "--osv", SAMPLES/"osv.json"]
EMPTY = ["--gitleaks", SAMPLES/"empty-gitleaks.json", "--osv", SAMPLES/"empty-osv.json"]


class LedgerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.temp = Path(tmp.name).resolve()
        self.old = self.temp/"old.json"
        self.data = self.temp/"report.json"

    def call(self, code, release, *args):
        p = subprocess.run([sys.executable, "-I", SCRIPT, "--project", "7", "--release",
                            str(release), "--json", *args], capture_output=True, encoding="utf8")
        self.assertEqual(p.returncode, code, p.stderr)
        for text in ("UNSAFE_INPUT", "demo.txt", "REDACTED", "example-only"):
            self.assertNotIn(text, p.stdout+p.stderr)
        if code == 2:
            self.assertFalse(p.stdout)
            return
        self.old.write_text(p.stdout, encoding="utf8")
        return json.loads(p.stdout)

    def test_repeat_and_reopen(self):
        first = self.call(1, 1, *BOTH)
        self.assertEqual((first["raw_count"], first["unique_count"], first["duplicates"]), (4, 2, 2))
        prev = ["--previous", self.old]
        self.assertEqual(self.call(1, 2, *BOTH, *prev)["states"], {"OPEN":2})
        self.assertEqual(self.call(3, 3, *EMPTY, *prev)["states"], {"ABSENT":2})
        flags = []
        for i, item in enumerate(first["findings"], 1):
            flags.extend(["--confirm", item["id"]+f"=E-{i}"])
        self.assertEqual(self.call(0, 4, *EMPTY, *prev, *flags)["states"], {"CONFIRMED":2})
        doc = self.call(1, 5, *BOTH, *prev)
        self.assertEqual(doc["states"], {"REOPENED":2})
        self.assertEqual(len(doc["runs"][3]["fixes"]), 2)
        self.call(2, 6, *EMPTY, *prev, *flags)

    def test_scope(self):
        self.call(1, 1, *BOTH)
        prev = ["--previous", self.old]
        self.call(2, 1, *EMPTY, *prev)
        self.call(2, 2, *EMPTY, *prev, "--project", "8")
        self.assertEqual(self.call(3, 2, *EMPTY[:2], *prev)["states"], {"ABSENT":1,"UNVERIFIED":1})
        self.assertEqual(self.call(1, 3, *BOTH, *prev)["states"], {"RETURNED":2})

    def test_no_automatic_confirmation(self):
        key = self.call(1, 1, *BOTH)["findings"][0]["id"]
        flags = ["--previous", self.old, "--confirm", key+"=E-1"]
        self.call(2, 2, *BOTH, *flags)
        self.call(2, 2, *EMPTY[2:], *flags)

    def test_private_and_distinct(self):
        rows = json.loads(BOTH[1].read_text())
        rows[1].update(StartColumn=6, Secret="UNSAFE_INPUT", Match="UNSAFE_INPUT")
        self.data.write_text(json.dumps(rows))
        doc = self.call(1, 1, "--gitleaks", self.data, "--gitleaks", self.data)
        self.assertEqual(doc["unique_count"], 2)
        self.assertEqual(doc["duplicates"], 2)

    def test_different_versions(self):
        obj = json.loads(BOTH[3].read_text())
        obj["results"][0]["packages"][0]["package"]["version"] = "2"
        self.data.write_text(json.dumps(obj))
        self.assertEqual(self.call(1, 1, *BOTH, "--osv", self.data)["unique_count"], 3)

    def test_untrusted_input(self):
        for raw in ['{"results":[],"results":[]}', '{"results":null}', '{"error":"UNSAFE_INPUT","results":[]}',
                    '{"results":[{}]}', 'UNSAFE_INPUT']:
            self.data.write_text(raw)
            self.call(2, 1, "--osv", self.data)
        doc = self.call(1, 1, *BOTH)
        doc["runs"][0]["seen"]["UNSAFE_INPUT"] = 1
        self.old.write_text(json.dumps(doc))
        self.call(2, 2, *EMPTY, "--previous", self.old)
