import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT/"examples/infra"
SCRIPT = ROOT/"skills/shield-safe/scripts/infra.py"
sys.path.insert(0,str(SCRIPT.parent))
import infra


class Infrastructure(unittest.TestCase):
    def test_examples(self):
        for kind in ["dockerfile","inspect","compose","aws","azure","gcs"]:
            with self.subTest(kind=kind):
                path = EX/("Dockerfile" if kind=="dockerfile" else kind+".json")
                doc = infra.review(kind,path,"ko")
                self.assertEqual(doc["decision"], "INCOMPLETE" if kind=="compose" else "SNAPSHOT_MATCH")

    def test_final_stage(self):
        d=infra.dockerfile("FROM scratch\nARG BUILD_TOKEN\nUSER 1010\nFROM app:latest\nUSER 0:0")
        self.assertEqual(d,dict(base="REVIEW_REQUIRED",user="FAIL",build="REVIEW_REQUIRED"))
        self.assertEqual(infra.dockerfile("FROM scratch\nUSER 123\nFROM scratch")["user"],"NOT_VERIFIED")
        self.assertEqual(infra.dockerfile("FROM example@sha256:"+"a"*64+"\nUSER 1001")["base"],"PASS")
        self.assertEqual(infra.dockerfile("FROM scratch\nRUN echo <<EOF")["user"],"NOT_VERIFIED")

    def test_compose(self):
        d = infra.containers(dict(privileged=True,network_mode="host",read_only=False,
            user="root",volumes=[dict(type="bind",source="/var/run/docker.sock",target="/demo")],
            cap_drop=["ALL"],cap_add=["SYS_ADMIN"],security_opt=["no-new-privileges:false"]),False)
        self.assertEqual(list(d.values()).count("FAIL"),4)
        self.assertEqual(list(d.values()).count("REVIEW_REQUIRED"),3)

    def test_inspect(self):
        obj=json.loads((EX/"inspect.json").read_text())[0]
        obj["HostConfig"]["PidMode"]="host"
        obj["Config"]["User"]=""
        obj["Mounts"]=[{"Type":"bind","Source":"/example"}]
        d=infra.containers(obj,True)
        self.assertEqual((d["isolation"],d["user"],d["mounts"]),("FAIL","NOT_VERIFIED","REVIEW_REQUIRED"))
        self.assertEqual(set(infra.containers({},False).values()),{"NOT_VERIFIED"})

    def test_cloud(self):
        aws=infra.cloud("aws",dict(PublicAccessBlockConfiguration={"BlockPublicPolicy":False}))
        self.assertEqual(list(aws.values()).count("NOT_VERIFIED"),3)
        self.assertEqual(aws["aws2"],"FAIL")
        azure=infra.cloud("azure",dict(allowBlobPublicAccess=True,minimumTlsVersion="TLS1_0",
                                       enableHttpsTrafficOnly=False,allowSharedKeyAccess=True))
        self.assertEqual(azure,dict(blobs="FAIL",tls="FAIL",https="FAIL",shared="REVIEW_REQUIRED"))
        gcs=infra.cloud("gcs",dict(iamConfiguration=dict(publicAccessPrevention="inherited")))
        self.assertEqual(gcs,dict(public="REVIEW_REQUIRED",uniform="NOT_VERIFIED"))

    def test_malformed(self):
        with self.assertRaises(ValueError):
            infra.cloud("aws",dict(PublicAccessBlockConfiguration={"BlockPublicAcls":"false"}))
        with self.assertRaises(ValueError):
            infra.containers(dict(privileged=1),False)
        with self.assertRaises(ValueError):
            infra.containers(dict(extends="other"),False)

    def test_cli_privacy_and_exits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp).resolve()/"private.json"
            for content, code in [('{"services":{"PRIVATE_MARKER":{"privileged":true},"two":{}}}',1),
                                  ('{"services":{},"services":{"PRIVATE_MARKER":{}}}',2),
                                  ('{"services":{"PRIVATE_MARKER":{}}}',3)]:
                path.write_text(content,encoding="utf8")
                p=subprocess.run([sys.executable,"-I",SCRIPT,"compose",path,"--json"],capture_output=True)
                self.assertEqual(p.returncode,code)
                self.assertNotIn(b"PRIVATE_MARKER",p.stderr+p.stdout)
                if code==1:
                    self.assertEqual(len(json.loads(p.stdout)["checks"]),14)
