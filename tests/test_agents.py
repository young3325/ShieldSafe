import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT/"skills/shield-safe/scripts"
SAMPLES = ROOT/"examples/agents"
sys.path.insert(0,str(SCRIPTS))
import agents
import provenance


class Permissions(unittest.TestCase):
    def test_approved(self):
        cfg = agents.load(SAMPLES/"codex.toml","codex")
        policy = agents.load(SAMPLES/"policy.json","json")
        self.assertEqual(agents.audit("codex",cfg,cfg,policy=policy)["decision"],"DECLARATIONS_MATCH")
        for name, tools in [("other",["read_docs"]),("docs",["write"]),("docs",["*"])]:
            change = {"mcp_servers":{name:{"url":"https://example.invalid","enabled_tools":tools}}}
            result = agents.audit("codex",change,policy=policy)
            self.assertIn("FAIL",[r["status"] for r in result["checks"] if r["rule"]=="policy"])

    def test_untrusted_config(self):
        for kind, data in [
            ("codex",{"sandbox_mode":"danger-full-access"}),
            ("claude",{"permissions":{"defaultMode":"bypassPermissions"}}),
            ("gemini",{"mcpServers":{"PRIVATE":{"trust":True}}}),
            ("codex",{"mcp_servers":{"PRIVATE":{"http_headers":{"Authorization":"Bearer PRIVATE"}}}}),
            ("claude",{"mcpServers":{"PRIVATE":{"url":"http://example.invalid"}}}),
            ("codex",{"shell_environment_policy":{"set":{"API_KEY":"PRIVATE"}}}),
            ("codex",{"mcp_servers":{"PRIVATE":{"tools":{"change":{"approval_mode":"approve"}}}}}),
        ]:
            result = agents.audit(kind,data)
            self.assertEqual(result["decision"],"HOLD")
            self.assertNotIn("PRIVATE",json.dumps(result))

    def test_no_false_assurance(self):
        for kind in ("claude","gemini"):
            data = agents.load(SAMPLES/(kind+".json"),kind)
            self.assertEqual(agents.audit(kind,data)["decision"],"INCOMPLETE")
            self.assertEqual(agents.audit(kind,data,{})["decision"],"HOLD")
        self.assertEqual(agents.secret_state({"env":{"API_KEY":"$API_KEY"}}),"PASS")
        self.assertEqual(agents.secret_state({"args":["--api-key","PRIVATE"]}),"REVIEW_REQUIRED")

    def test_rejection_no_echo(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp).resolve()/"a.json"
            for raw in ['{"PRIVATE":1,"PRIVATE":2}','{"mcpServers":null}',"PRIVATE"]:
                file.write_text(raw)
                p=subprocess.run([sys.executable,"-I",SCRIPTS/"agents.py","claude",file],capture_output=True)
                self.assertEqual(p.returncode,2)
                self.assertNotIn(b"PRIVATE",p.stdout+p.stderr)


@unittest.skipUnless(shutil.which("ssh-keygen"),"OpenSSH required")
class Provenance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.copy = self.root/"installed"
        shutil.copytree(SCRIPTS.parent,self.copy,ignore=shutil.ignore_patterns("__pycache__"))
        self.ref = "demo/skills@"+"a"*40+":skills/shield-safe"
        self.manifest = self.root/"manifest.json"
        self.key = self.root/"key.pub"
        self.manifest.write_bytes(subprocess.check_output([sys.executable,"-I",SCRIPTS/"provenance.py",
                                   self.copy,"--inventory","--source",self.ref]))
        self.ssh("-q","-t","ed25519","-N","","-f","key")
        self.ssh("-Y","sign","-n",provenance.NAMESPACE,"-f","key","manifest.json")

    def ssh(self,*args):
        subprocess.run(["ssh-keygen",*args],check=True,cwd=self.root,capture_output=True,timeout=12)

    def test_tree(self):
        def compare():
            return provenance.verify(self.copy,self.ref,self.manifest,self.key)
        self.assertFalse(any(compare().values()))
        (self.copy/"extra").write_text("added")
        (self.copy/"references/controls.tsv").unlink()
        (self.copy/"SKILL.md").write_text("changed")
        self.assertEqual(compare(),dict(added=1,removed=1,changed=1))

    def test_wrong_source_key_and_tamper(self):
        self.ssh("-q","-t","ed25519","-N","","-f","other")
        with self.assertRaises(ValueError):
            provenance.verify(self.copy,self.ref,self.manifest,self.root/"other.pub")
        with self.assertRaises(ValueError):
            provenance.verify(self.copy,self.ref+"1",self.manifest,self.key)
        with self.manifest.open("ab") as f:
            f.write(b" ")
        with self.assertRaises(ValueError):
            provenance.verify(self.copy,self.ref,self.manifest,self.key)
