"""Small, explicitly labelled policy benchmark plus HTTP boundary tests."""
import http.client
import json
import os
from pathlib import Path
import ssl
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/shield-safe/scripts"))
import hosted

REF = "x"*20
PROJECT = "prj_Example"
TEAM = "team_Example"
GOOD = dict(auth=dict(refresh_token_rotation_enabled=True, mailer_autoconfirm=False,
                      mailer_secure_email_change_enabled=True),
            ssl=dict(appliedSuccessfully=True, currentConfig=dict(database=True)),
            project=dict(id=PROJECT, accountId=TEAM, gitForkProtection=True,
                         ssoProtection=dict(deploymentType="all"), protectionBypass={}))
BAD = dict(auth=dict(refresh_token_rotation_enabled=False, mailer_autoconfirm=True,
                     mailer_secure_email_change_enabled=False),
           ssl=dict(appliedSuccessfully=True, currentConfig=dict(database=False)),
           project=dict(id=PROJECT, accountId=TEAM, gitForkProtection=False,
                        ssoProtection=None, passwordProtection=None,
                        protectionBypass={"PRIVATE_MARKER":{}}))
P, F, R, U = "PASS", "FAIL", "REVIEW_REQUIRED", "NOT_VERIFIED"
PROFILES = [
    ("private", GOOD, [P]*7),
    ("password", dict(GOOD, project=dict(GOOD["project"], ssoProtection=None,
                       passwordProtection={"deploymentType":"preview"})), [P]*7),
    ("policy-conflicts", BAD, [F,R,F,F,R,R,R]),
    ("mixed", dict(GOOD, auth=BAD["auth"], project=BAD["project"]), [F,R,F,P,R,R,R]),
    ("incomplete", dict(auth={}, ssl={}, project=dict(id=PROJECT, accountId=TEAM)), [U]*7),
    ("staged-change", dict(GOOD, ssl=dict(appliedSuccessfully=False,currentConfig={"database":True}),
                            auth=dict(GOOD["auth"], external_email_enabled=False),
                            project=dict(GOOD["project"], ssoProtection={"deploymentType":"unknown"})),
     [P,R,R,U,P,U,P]),
]


def evaluate_profile(profile):
    with patch.object(hosted, "get", side_effect=lambda endpoint, *_: (profile[endpoint], None)):
        return hosted.check(REF, PROJECT, TEAM, "ko")


class HostedTests(unittest.TestCase):
    def test_interactive_tokens(self):
        with patch.object(hosted.sys.stdin, "isatty", return_value=True), \
                patch.object(hosted.getpass, "getpass", side_effect=["one","two"]) as ask, \
                patch.object(hosted, "get", return_value=({}, "AUTH_DENIED")) as get:
            hosted.check(REF, PROJECT, TEAM, "en", True)
            self.assertEqual(ask.call_count, 2)
            self.assertEqual([c.args[2] for c in get.call_args_list], ["one","one","two"])

    def test_profiles(self):
        for name, profile, expected in PROFILES:
            with self.subTest(name=name):
                doc = evaluate_profile(profile)
                self.assertEqual([item["status"] for item in doc["checks"]], expected)
                self.assertNotIn("PRIVATE_MARKER", str(doc)+hosted.render(doc,"ko"))

    def test_missing_token_no_request(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(http.client, "HTTPSConnection") as conn:
            doc = hosted.check(REF, PROJECT, TEAM, "ko")
            conn.assert_not_called()
            self.assertEqual({r["reason"] for r in doc["checks"]}, {"NO_TOKEN"})

    def test_target_mismatch(self):
        for key in ("accountId", "id"):
            doc = evaluate_profile(dict(GOOD, project=dict(GOOD["project"], **{key:"wrong"})))
            self.assertEqual({r["reason"] for r in doc["checks"][4:]}, {"TARGET_MISMATCH"})

    def test_invalid_target(self):
        with patch.object(hosted, "get") as request:
            for args in ((REF,"../other",None), ("x?x",None,None), (REF,PROJECT,"team_x&value=1")):
                with self.assertRaises(ValueError):
                    hosted.check(*args,"en")
            request.assert_not_called()

    def test_transport(self):
        with patch.dict(os.environ, {"SHIELDSAFE_SUPABASE_TOKEN":"TOKEN_ONE",
                                     "SHIELDSAFE_VERCEL_TOKEN":"TOKEN_TWO"}), \
                patch.object(http.client, "HTTPSConnection") as conn:
            clients = [MagicMock() for _ in range(3)]
            conn.side_effect = clients
            for client, payload in zip(clients, GOOD.values()):
                res = client.getresponse.return_value.__enter__.return_value
                res.status = 200
                res.headers.get_content_type.return_value = "application/json"
                res.read.return_value = json.dumps(dict(payload,secret="PRIVATE_MARKER")).encode()
            doc = hosted.check(REF,PROJECT,TEAM,"en")
            self.assertEqual(doc["decision"], "SETTINGS_MATCH")
            self.assertEqual([call.args[0] for call in conn.call_args_list],
                             ["api.supabase.com"]*2+["api.vercel.com"])
            for call in conn.call_args_list:
                self.assertEqual(call.kwargs["context"].verify_mode, ssl.CERT_REQUIRED)
                self.assertTrue(call.kwargs["context"].check_hostname)
            paths = ["/v1/projects/"+REF+"/config/auth", "/v1/projects/"+REF+"/ssl-enforcement",
                     "/v9/projects/"+PROJECT+"?teamId="+TEAM]
            for i, client in enumerate(clients):
                self.assertEqual(client.request.call_args.args, ("GET", paths[i]))
                self.assertEqual(client.request.call_args.kwargs["headers"]["Authorization"],
                                 "Bearer TOKEN_TWO" if i==2 else "Bearer TOKEN_ONE")
                client.close.assert_called_once()
            for text in ["TOKEN_", "PRIVATE_MARKER", PROJECT, TEAM, REF]:
                self.assertNotIn(text, json.dumps(doc)+hosted.render(doc,"en"))

    def test_reject_redirect_and_bad_data(self):
        with patch.dict(os.environ, {"SHIELDSAFE_VERCEL_TOKEN":"demo"}), \
                patch.object(http.client, "HTTPSConnection") as conn:
            res = conn.return_value.getresponse.return_value.__enter__.return_value
            for code, reason in [(302,"HTTP_ERROR"),(403,"AUTH_DENIED"),(429,"RATE_LIMIT")]:
                res.status = code
                doc = hosted.check(None, PROJECT,None,"en")
                self.assertEqual(doc["checks"][0]["reason"], reason)
            self.assertEqual(conn.call_count,3)
            res.read.assert_not_called()
            res.status = 200
            res.headers.get_content_type.return_value = "application/json"
            for raw in [b'{"id":"A","id":"B"}', b'x'*(hosted.LIMIT+1), b'[]']:
                res.read.return_value = raw
                self.assertEqual(hosted.check(None,PROJECT,None,"en")["checks"][0]["status"], "ERROR")

    def test_partial_outage(self):
        with patch.object(hosted, "get", side_effect=[TimeoutError("PRIVATE_MARKER"),(GOOD["ssl"],None)]):
            doc = hosted.check(REF,None,None,"en")
            self.assertEqual([r["status"] for r in doc["checks"]], ["ERROR"]*3+[P])
            self.assertNotIn("PRIVATE_MARKER", str(doc))


if __name__ == "__main__":
    from collections import Counter
    counts = Counter()
    for name, profile, expected in PROFILES:
        actual = [item["status"] for item in evaluate_profile(profile)["checks"]]
        counts.update(zip(expected, actual))
    print("expected -> observed", counts)
    unittest.main()
