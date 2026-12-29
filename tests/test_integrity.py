import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT/"skills/shield-safe/scripts/integrity.py"


@unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH required")
class Integrity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.ssh("-q", "-t", "ed25519", "-N", "", "-f", "key")
        for n in (1, 2):
            shutil.copyfile(ROOT/f"examples/scans/r{n}.json", self.root/f"r{n}")
            self.sign(f"r{n}")

    def ssh(self, *args):
        subprocess.run(["ssh-keygen", *args], cwd=self.root, check=True, capture_output=True, timeout=10)

    def sign(self, file):
        self.ssh("-Y", "sign", "-f", "key", "-n", "shieldsafe-ledger-v1", file)

    def verify(self, code, *args):
        p = subprocess.run([sys.executable, "-I", SCRIPT, "--project", "7",
                            "--public-key", "key.pub", *args], cwd=self.root,
                           capture_output=True, encoding="utf8")
        self.assertEqual(p.returncode, code, p.stdout+p.stderr)
        return p.stdout

    def test_tamper_and_rollback(self):
        self.verify(1, "r1", "--initial")
        self.verify(1, "r2", "--previous", "r1")
        self.verify(2, "r1", "--previous", "r2")
        self.verify(2, "r2", "--initial")
        self.verify(2, "r1", "--project", "8")
        with (self.root/"r2").open("ab") as stream:
            stream.write(b" ")
        self.verify(2, "r2")

    def test_recurrence_recomputed(self):
        obj = json.loads((self.root/"r2").read_bytes())
        obj["runs"].append(dict(obj["runs"][0], release=3))
        obj.update(release=3, states={}, findings=[])
        (self.root/"r3").write_text(json.dumps(obj), encoding="utf8")
        self.sign("r3")
        self.assertIn("REOPENED=1", self.verify(4, "r3", "--previous", "r2"))
        obj["runs"][0]["release"] = 2
        (self.root/"bad").write_text(json.dumps(obj), encoding="utf8")
        self.sign("bad")
        self.verify(2, "bad", "--previous", "r2")

    def test_missing_signature(self):
        self.verify(2, "missing")
        shutil.copyfile(self.root/"r1", self.root/"unsigned")
        self.verify(2, "unsigned")
