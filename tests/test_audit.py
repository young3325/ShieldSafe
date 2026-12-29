import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT/"skills/shield-safe/scripts"
sys.path.insert(0,str(SCRIPTS))
import audit


class Unified(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        self.app=self.root/"app"
        self.app.mkdir()
        self.inputs=self.root/"inputs"
        self.inputs.mkdir()
        self.previous=self.root/"old.json"
        self.policy=self.root/"policy.json"

    def cli(self,expected,*args,fmt="json"):
        res=subprocess.run([sys.executable,"-I","-B",SCRIPTS/"audit.py",self.app,
                            "--project","7","--format",fmt,*args],
                           capture_output=True,encoding="utf8",timeout=30)
        self.assertEqual(res.returncode,expected,res.stderr+res.stdout[:200])
        self.assertNotIn("PRIVATE_MARKER",res.stderr+res.stdout)
        if res.stdout:
            return json.loads(res.stdout) if fmt=="json" else res.stdout

    def test_no_project_execution_or_implicit_policy(self):
        (self.app/"package.json").write_text('{"dependencies":{"next":"1"},"scripts":{"test":"PRIVATE_MARKER"}}')
        (self.app/"policy.json").write_text("PRIVATE_MARKER")
        (self.app/".env").write_text("PRIVATE_MARKER")
        (self.app/"next.config.js").write_text("throw Error('PRIVATE_MARKER')")
        opts=audit.argparse.Namespace(root=self.app,project=7,inputs=None,policy=None,previous=None,
             lang="en",skill=None,manifest=None,skill_key=None,source=None,ledger_key=None,signed_ledger=None)
        with patch("subprocess.Popen",side_effect=AssertionError),patch("socket.getaddrinfo",side_effect=AssertionError), \
                patch("socket.socket",side_effect=AssertionError):
            doc=audit.run(opts)
        self.assertEqual(doc["modules"],["next","osv"])
        self.assertEqual(doc["decision"],"INCOMPLETE")

    def test_baseline_requires_evidence(self):
        doc=self.cli(3,"--baseline","--lang","ko")
        self.assertEqual(doc["decision"],"INCOMPLETE")
        self.assertEqual({r["id"] for r in doc["rows"]},
                         {"evidence.scope","gitleaks.missing","osv.missing"})
        self.assertTrue(all(r["status"]=="NOT_VERIFIED" for r in doc["rows"]))
        for tool in ("osv","gitleaks"):
            shutil.copyfile(ROOT/f"examples/scans/empty-{tool}.json",self.inputs/f"{tool}.json")
        doc=self.cli(3,"--baseline","--inputs",self.inputs)
        self.assertEqual(doc["counts"]["PASS"],2)
        self.assertEqual(doc["counts"]["NOT_VERIFIED"],1)
        (self.inputs/"osv.json").write_text("PRIVATE_MARKER")
        self.cli(2,"--baseline","--inputs",self.inputs)

    def test_discovery(self):
        shutil.copytree(ROOT/"examples/app",self.app,dirs_exist_ok=True)
        shutil.copyfile(ROOT/"examples/infra/Dockerfile",self.app/"Dockerfile")
        (self.app/"compose.yaml").write_text("PRIVATE_MARKER")
        (self.app/".mcp.json").write_text('{"mcpServers":{"PRIVATE_MARKER":{"url":"https://example.invalid"}}}')
        result=self.cli(3)
        self.assertEqual(result["modules"],["compose","dockerfile","mcp","next","supabase","vercel"])

    def test_dedup_errors_and_html(self):
        shutil.copytree(ROOT/"examples/audit/inputs",self.inputs,dirs_exist_ok=True)
        args=["--inputs",self.inputs,"--policy",ROOT/"examples/audit/policy.json"]
        doc=self.cli(1,*args)
        self.assertEqual(doc["rows"][0]["exception"],"EXPIRED")
        self.assertEqual(sum(r["id"].startswith("osv.") for r in doc["rows"]),1)
        doc["rows"][0]["action"]="<script>alert(1)</script>"
        html=audit.render(doc,"ko","html")
        self.assertIn("&lt;script&gt;",html)
        self.assertNotIn("<script>",html)
        self.assertIn("default-src 'none'",html)
        (self.inputs/"osv.json").write_text("PRIVATE_MARKER")
        doc=self.cli(2,*args)
        self.assertEqual(doc["decision"],"HOLD")
        self.assertEqual(doc["counts"]["ERROR"],1)

    def test_expiry_and_evidence_binding(self):
        data=dict(project=7,release=1,environment="production",checks={
            k:dict(status="PASS",source=r["source"],ref="E-1") for k,r in audit.review.RULES.items()})
        data["checks"]["AUTH01"].update(status="FAIL",ref="E-2")
        (self.inputs/"evidence.json").write_text(json.dumps(data))
        exception=dict(id="AUTH01",ref="E-2",owner="O-1",reason="deferred",expires="2099-01-01")
        policy=dict(project=7,required=["evidence"],priority={},exceptions=[exception])
        self.policy.write_text(json.dumps(policy))
        args=["--policy",self.policy,"--inputs",self.inputs]
        doc=self.cli(4,*args)
        self.assertEqual(doc["counts"]["FAIL"],1)
        self.assertEqual(doc["decision"],"ACCEPTED_RISK")
        exception["ref"]="E-3"
        self.policy.write_text(json.dumps(policy))
        self.cli(1,*args)
        policy["project"]=99
        self.policy.write_text(json.dumps(policy))
        self.cli(2,*args)

    def test_prior_change_and_omission(self):
        p=self.app/"Dockerfile"
        p.write_text("FROM scratch\nUSER 0")
        self.previous.write_text(json.dumps(self.cli(1)))
        args=["--previous",self.previous]
        p.write_text("FROM scratch\nUSER 101")
        self.assertEqual(self.cli(3,*args)["changes"]["IMPROVED"],1)
        p.unlink()
        doc=self.cli(3,*args)
        self.assertTrue(any(r["id"].startswith("history.") for r in doc["rows"]))
        self.previous.write_text(json.dumps(doc))
        self.assertTrue(any(r["id"].startswith("history.") for r in self.cli(3,*args)["rows"]))

    def test_reject_links(self):
        p=self.root/"out"
        p.write_text("PRIVATE_MARKER")
        try:
            os.link(p,self.app/"Dockerfile")
        except PermissionError:
            self.skipTest("Creating a hard link requires permission")
        self.cli(2)
        with self.assertRaises(ValueError):
            audit.review.load(self.app/"Dockerfile")

    def test_bad_policy_and_untrusted_server(self):
        self.policy.write_text('{"required":[],"required":["PRIVATE_MARKER"]}')
        self.cli(2,"--policy",self.policy)
        (self.app/".mcp.json").write_text('{"mcpServers":{"PRIVATE_MARKER":{"headers":{"Authorization":"PRIVATE_MARKER"}}}}')
        self.cli(1,fmt="html")
        self.cli(1,fmt="md")

    def test_optional_inputs(self):
        for name in ["aws","azure","gcs","inspect","compose"]:
            shutil.copyfile(ROOT/f"examples/infra/{name}.json",self.inputs/f"{name}.json")
        doc=self.cli(3,"--inputs",self.inputs)
        self.assertEqual(doc["modules"],["aws","azure","compose","gcs","inspect"])
        self.cli(2,"--skill",self.app)
        self.cli(2,"--signed-ledger",self.previous)
