import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import stat

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/shield-safe/scripts/config.py"
sys.path.insert(0, str(SCRIPT.parent))
import config


class ConfigTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "app"
        shutil.copytree(ROOT / "examples/app", self.root)

    def run_check(self, code, *args):
        p = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.root), "--json", *args],
                           capture_output=True, encoding="utf8")
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        self.assertNotIn("DO_NOT_PRINT", p.stdout + p.stderr)
        data = json.loads(p.stdout)
        self.assertFalse(data["production_verified"])
        return data

    def put(self, file, contents):
        (self.root / file).write_text(contents, encoding="utf8")

    def test_example(self):
        data = self.run_check(0, "--lang", "ko")
        self.assertEqual(data["decision"], "LOCAL_MATCH")
        self.assertEqual(len(data["checks"]), 7)
        self.assertEqual({r["status"] for r in data["checks"]}, {"PASS"})

    def test_dynamic_code_is_not_executed(self):
        self.put("next.config.ts", "throw Error('DO_NOT_PRINT'); export default {poweredByHeader:false}")
        self.assertEqual(self.run_check(3)["checks"][0]["reason"], "unsupported")

    def test_next_comments_and_literals(self):
        self.put("next.config.ts", """// poweredByHeader: false
        module.exports = {productionBrowserSourceMaps:true, note:'DO_NOT_PRINT'};""")
        rows = self.run_check(3, "--platform", "next")["checks"]
        self.assertEqual([r["status"] for r in rows], ["REVIEW_REQUIRED", "NOT_VERIFIED"])

    def test_supabase_policy(self):
        self.put("supabase/config.toml", "[auth]\nenable_refresh_token_rotation = false")
        self.assertEqual(self.run_check(1)["decision"], "HOLD")

    def test_missing_and_ambiguous(self):
        (self.root / "supabase/config.toml").unlink()
        self.put("next.config.js", "module.exports = {}")
        result = self.run_check(3)
        self.assertEqual(result["checks"][0]["reason"], "multiple")
        self.assertEqual(result["checks"][2]["reason"], "missing")

    def test_jsonc(self):
        (self.root / "supabase/config.toml").unlink()
        self.put("supabase/config.jsonc", '{"auth":{/* comment */"enabled": false,},}')
        self.assertEqual(self.run_check(3)["checks"][2]["reason"], "inactive")

    def test_invalid_type(self):
        self.put("supabase/config.toml", '[auth]\nenable_refresh_token_rotation = "true"')
        self.assertEqual(self.run_check(2)["checks"][2]["status"], "ERROR")

    def test_vercel_scoped(self):
        self.put("vercel.json", '{"headers":[{"source":"/admin","headers":'
                 '[{"key":"X-Content-Type-Options","value":"nosniff"}]}]}')
        self.assertEqual(self.run_check(3)["checks"][5]["reason"], "scoped")

    def test_invalid_or_large(self):
        for text in ['{"headers":[],"headers":[]}', 'DO_NOT_PRINT', 'x'*262145]:
            self.put("vercel.json", text)
            self.run_check(2)

    def test_vercel_mismatch(self):
        self.put("vercel.json", '{"headers":[{"source":"/(.*)","headers":'
                 '[{"key":"x-content-type-options","value":"DO_NOT_PRINT"}]}]}')
        self.assertEqual(self.run_check(1)["checks"][5]["status"], "FAIL")

    def test_symlink(self):
        file = self.root / "vercel.json"
        file.unlink()
        try:
            file.symlink_to(ROOT / "examples/app/vercel.json")
        except OSError:
            self.skipTest("Symlink creation unavailable")
        self.assertEqual(self.run_check(2)["checks"][5]["reason"], "invalid")

    def test_reparse_and_symlink_metadata(self):
        for mode, attr in [(stat.S_IFREG, stat.FILE_ATTRIBUTE_REPARSE_POINT), (stat.S_IFLNK, 0)]:
            info = SimpleNamespace(st_mode=mode, st_file_attributes=attr)
            with patch.object(Path, "lstat", return_value=info), self.assertRaises(ValueError):
                config.safe_stat(self.root)
