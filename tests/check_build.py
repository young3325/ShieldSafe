"""Exercise real release archives with disposable keys and no network."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import preflight
import release


class BuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.out = self.root / "artifacts"
        preflight.build(self.out)

    def test_exact_rebuild(self):
        preflight.check(self.out)
        extra = self.out / "unexpected.txt"
        extra.write_bytes(b"extra")
        with self.assertRaises(ValueError):
            preflight.check(self.out)
        extra.unlink()
        for path in self.out.iterdir():
            data = path.read_bytes()
            path.write_bytes(data + b"x")
            with self.assertRaises(ValueError):
                preflight.check(self.out)
            path.write_bytes(data)

    def test_signed_archives(self):
        key = self.root / "test"
        pub = self.root / "test.pub"
        trust = self.root / "policy.json"
        doc = self.out / (release.PREFIX + ".json")
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
        trust.write_text(json.dumps(dict(version=release.VERSION, revoked=[],
                                         active=release.fingerprint(pub.read_text()))))
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", release.NAMESPACE,
                        str(doc)], check=True)
        release.verify(self.out, pub, trust)
        with self.assertRaises(ValueError):
            preflight.check(self.out)
        if release.VERSION == "1.0.0":
            preflight.check(self.out, stable=True, public=pub, trust=trust)
        else:
            with self.assertRaises(ValueError):
                preflight.check(self.out, stable=True, public=pub, trust=trust)
        with patch.object(preflight, "VERSION", "0.0.0"):
            with self.assertRaises(ValueError):
                preflight.versions()


if __name__ == "__main__":
    unittest.main()
