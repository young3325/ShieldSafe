"""Labelled local configuration projects. No network or external repositories."""
import unittest
from pathlib import Path
from collections import Counter
import json
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/shield-safe/scripts"))
import config

P,F,R,U = "PASS","FAIL","REVIEW_REQUIRED","NOT_VERIFIED"
NEXT = "module.exports={poweredByHeader:false,productionBrowserSourceMaps:false}"
AUTH = "[auth]\nenable_refresh_token_rotation=true\n[auth.email]\nenable_confirmations=true\ndouble_confirm_changes=true"
HEADERS = json.dumps({"headers":[{"source":"/(.*)", "headers":[
    {"key":"X-Content-Type-Options","value":"nosniff"},
    {"key":"Referrer-Policy","value":"no-referrer"}]}]})
PROJECTS = [
    ("complete",NEXT,AUTH,HEADERS,[P]*7),
    ("static",NEXT,None,HEADERS,[P,P,U,U,U,P,P]),
    ("api",None,AUTH,None,[U,U,P,P,P,U,U]),
    ("review","module.exports=()=>({})",AUTH,HEADERS.replace("/(.*)","/sub"),[R,R,P,P,P,R,R]),
    ("conflicts",NEXT.replace("false","true"),AUTH.replace("true","false"),
     HEADERS.replace("nosniff","other"),[R,R,F,R,F,F,P]),
    ("partial","module.exports={}",None,"{}",[U]*7),
]


def run_case(nextjs, auth, headers):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp).resolve()
        for name, data in [("next.config.js",nextjs),("supabase/config.toml",auth),("vercel.json",headers)]:
            if data is not None:
                (path/name).parent.mkdir(exist_ok=True)
                (path/name).write_text(data, encoding="utf8")
        return [r["status"] for r in config.check(path,config.FILES,"en")["checks"]]


class LocalProfiles(unittest.TestCase):
    def test_projects(self):
        for name, *args, expected in PROJECTS:
            with self.subTest(name=name):
                self.assertEqual(run_case(*args), expected)


if __name__=="__main__":
    counts = Counter()
    for name, *args, expected in PROJECTS:
        counts.update(zip(expected,run_case(*args)))
    print("expected -> observed", counts)
    unittest.main()
