import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/shield-safe/scripts"))
import infra
import release
import findings


class ReleaseTests(unittest.TestCase):
    def test_stages(self):
        self.assertEqual(infra.dockerfile("FROM a AS b\nUSER root\nFROM b AS c\nFROM c")["user"], infra.F)
        self.assertEqual(infra.dockerfile("FROM a AS b\nUSER root\nFROM b\nUSER 123")["user"], infra.P)
        with self.assertRaises(ValueError):
            infra.dockerfile("FROM a AS b\nFROM a AS B")

    def test_substituted_file(self):
        with tempfile.TemporaryDirectory() as temp:
            a, b = [Path(temp).resolve()/n for n in ("one","two")]
            a.write_bytes(b"aaa")
            b.write_bytes(b"bbb")
            with patch.object(Path, "open", side_effect=b.open):
                with self.assertRaises(ValueError):
                    findings.read_local(a, 10)

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH required")
    def test_signature(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for key in ("key", "other"):
                subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-f",key],cwd=root,check=True)
            for kind in ("source","skill"):
                (root/f"{release.PREFIX}-{kind}.zip").write_bytes(b"fixture")
            sbom = root/(release.PREFIX+".cdx.json")
            sbom.write_bytes(b"{}")
            doc = root/(release.PREFIX+".json")
            doc.write_text(json.dumps(release.manifest(root)),encoding="ascii")
            public = root/"key.pub"
            trust = root/"trust.json"
            fp = release.fingerprint(public.read_text())
            def policy(revoked):
                trust.write_text(json.dumps(dict(version=release.VERSION, active=fp, revoked=revoked)))
            policy([])
            with self.assertRaises(OSError):
                release.verify(root,public,trust)
            subprocess.run(["ssh-keygen","-Y","sign","-f","key","-n",release.NAMESPACE,doc.name],
                           cwd=root,check=True)
            release.verify(root,public,trust)
            with self.assertRaises(ValueError):
                release.verify(root,root/"other.pub",trust)
            policy([fp])
            with self.assertRaises(ValueError):
                release.verify(root,public,trust)
            policy([])
            for p in [doc, sbom, *root.glob("*.zip")]:
                data = p.read_bytes()
                p.write_bytes(data+b" ")
                with self.assertRaises(ValueError):
                    release.verify(root,public,trust)
                p.write_bytes(data)
