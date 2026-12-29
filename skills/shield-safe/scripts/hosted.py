"""Explicitly requested, read-only hosted project policy checks."""
import argparse
import getpass
import warnings
from datetime import datetime, timezone
import hashlib
import http.client
import json
import os
import re
import ssl
import sys

VERSION = "1.0.0-rc.1"
HOSTS = {"auth": "api.supabase.com", "ssl": "api.supabase.com", "project": "api.vercel.com"}
LIMIT = 2 * 1024 * 1024
TYPES = ("all", "all_except_custom_domains", "preview", "prod_deployment_urls_and_all_previews")
LABELS = {
    "rotation": ("Enable refresh token rotation", "갱신 토큰 교체 사용"),
    "confirm": ("Require email confirmation", "이메일 소유 확인 요구"),
    "change": ("Confirm both email addresses on change", "이메일 변경 시 양쪽 주소 확인"),
    "tls": ("Enforce SSL for database connections", "DB 연결 SSL 강제"),
    "fork": ("Require approval for Git forks", "Git 포크 배포 승인 요구"),
    "protection": ("Configure Vercel Authentication or password protection", "Vercel 인증 또는 암호 보호 설정"),
    "exceptions": ("Review deployment protection bypass entries", "배포 보호 예외 목록 검토"),
}
GROUPS = {"auth": ("rotation", "confirm", "change"), "ssl": ("tls",),
          "project": ("fork", "protection", "exceptions")}


def reject(_):
    raise ValueError


def unique(pairs):
    doc = dict(pairs)
    if len(doc) != len(pairs):
        raise ValueError
    return doc


def get(endpoint, path, token):
    if not token:
        return {}, "NO_TOKEN"
    if not re.fullmatch(r"[!-~]{1,8192}", token):
        return {}, "INVALID_TOKEN_FORMAT"
    # No URL overrides, proxy discovery, redirects, local config or TLS key logging.
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_default_certs()
    conn = http.client.HTTPSConnection(HOSTS[endpoint], timeout=12, context=ctx)
    try:
        conn.request("GET", path, headers={"Authorization": "Bearer " + token,
                                           "Accept": "application/json", "User-Agent": "ShieldSafe/1.0.0-rc.1"})
        with conn.getresponse() as response:
            if response.status != 200:
                return {}, {401: "AUTH_DENIED", 403: "AUTH_DENIED", 404: "NOT_FOUND",
                            429: "RATE_LIMIT"}.get(response.status, "HTTP_ERROR")
            if response.headers.get_content_type() != "application/json":
                raise ValueError
            data = response.read(LIMIT + 1)
            if len(data) > LIMIT:
                raise ValueError
            doc = json.loads(data.decode("utf8"), object_pairs_hook=unique, parse_constant=reject)
            if not isinstance(doc, dict) or "error" in doc:
                raise ValueError
            return doc, None
    finally:
        conn.close()


def evaluate(key, doc):
    if key == "tls":
        if doc.get("appliedSuccessfully") is not True:
            return "NOT_VERIFIED", "APPLICATION_UNCONFIRMED"
        config = doc.get("currentConfig")
        value = config.get("database") if isinstance(config, dict) else None
    elif key == "protection":
        methods = [doc.get(k) for k in ("ssoProtection", "passwordProtection")]
        for obj in methods:
            if isinstance(obj, dict) and obj.get("deploymentType") in TYPES:
                return "PASS", "CONFIGURED_" + obj["deploymentType"].upper()
        if all(k in doc and doc[k] is None for k in ("ssoProtection", "passwordProtection")):
            return "REVIEW_REQUIRED", "CHECK_OTHER_METHODS"
        return "NOT_VERIFIED", "MISSING_OR_UNKNOWN"
    elif key == "exceptions":
        entries = doc.get("protectionBypass")
        if not isinstance(entries, dict):
            return "NOT_VERIFIED", "MISSING_OR_UNKNOWN"
        return ("REVIEW_REQUIRED", "EXCEPTIONS_PRESENT") if entries else ("PASS", "EMPTY")
    else:
        if key in ("confirm", "change") and doc.get("external_email_enabled") is False:
            return "REVIEW_REQUIRED", "EMAIL_DISABLED"
        value = doc.get({"rotation": "refresh_token_rotation_enabled", "confirm": "mailer_autoconfirm",
                         "change": "mailer_secure_email_change_enabled", "fork": "gitForkProtection"}[key])
    if type(value) is not bool:
        return "NOT_VERIFIED", "MISSING_OR_UNKNOWN"
    if value == (key != "confirm"):
        return "PASS", "MATCH"
    return ("REVIEW_REQUIRED" if key in ("confirm", "fork") else "FAIL"), "MISMATCH"


def check(ref, project, team, lang, prompt=False):
    requests = []
    if ref:
        if not re.fullmatch("[a-z0-9]{20}", ref):
            raise ValueError
        base = "/v1/projects/" + ref
        requests.extend([("auth", base + "/config/auth"), ("ssl", base + "/ssl-enforcement")])
    if project:
        if not re.fullmatch("prj_[a-zA-Z0-9]{1,100}", project):
            raise ValueError
        if team and not re.fullmatch("team_[a-zA-Z0-9]{1,100}", team):
            raise ValueError
        requests.append(("project", "/v9/projects/" + project + ("?teamId=" + team if team else "")))
    if not requests or (team and not project):
        raise ValueError
    rows = []
    tokens = {}
    if prompt:
        if not sys.stdin.isatty():
            raise ValueError
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            for provider, selected in (("supabase", ref), ("vercel", project)):
                if selected:
                    tokens[provider] = getpass.getpass(provider + " token: ")
    for endpoint, path in requests:
        vercel = endpoint == "project"
        service = "vercel" if vercel else "supabase"
        target = hashlib.sha256((project if vercel else ref).encode()).hexdigest()[:12]
        try:
            token = tokens.get(service) if prompt else os.environ.get("SHIELDSAFE_" + service.upper() + "_TOKEN")
            doc, error = get(endpoint, path, token)
            if not error and vercel and (doc.get("id") != project or (team and doc.get("accountId") != team)):
                error = "TARGET_MISMATCH"
        except (http.client.HTTPException, OSError, UnicodeError, ValueError, RecursionError, OverflowError):
            error = "REQUEST_OR_FORMAT_ERROR"
        for key in GROUPS[endpoint]:
            if error:
                status = "NOT_VERIFIED" if error in ("NO_TOKEN", "AUTH_DENIED", "NOT_FOUND", "RATE_LIMIT") else "ERROR"
                reason = error
            else:
                status, reason = evaluate(key, doc)
            rows.append(dict(service=service, target=target, id=key, status=status, reason=reason,
                             check=LABELS[key][lang == "ko"]))
    states = {r["status"] for r in rows}
    decision = ("HOLD" if "FAIL" in states else "SETTINGS_MATCH" if states == {"PASS"} else "INCOMPLETE")
    return dict(version=VERSION, scope="selected_management_settings", checked_at=datetime.now(timezone.utc).isoformat(),
                decision=decision, checks=rows)


def render(doc, lang):
    ko = lang == "ko"
    lines = [f"# ShieldSafe v{VERSION} · {doc['decision']}", "", doc["checked_at"], "",
             "선택한 관리 설정만 확인합니다. 배포 승인이나 실제 접근 시험은 포함하지 않습니다." if ko else
             "Selected management settings only. No deployment approval or effective access tests.", "",
             "|서비스|대상 ID 해시|기준|판정|근거|" if ko else "|Service|Target hash|Check|Status|Reason|",
             "|---|---|---|---|---|"]
    for row in doc["checks"]:
        lines.append("|{service}|{target}|{check}|{status}|{reason}|".format(**row))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--live", action="store_true", required=True)
    parser.add_argument("--prompt", action="store_true", help="Read tokens privately from an interactive terminal")
    parser.add_argument("--supabase-ref")
    parser.add_argument("--vercel-project")
    parser.add_argument("--vercel-team")
    parser.add_argument("--lang", choices=["en", "ko"], default="en")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        doc = check(args.supabase_ref, args.vercel_project, args.vercel_team, args.lang, args.prompt)
    except (ValueError, EOFError, getpass.GetPassWarning, OSError):
        parser.error("Check project IDs and terminal / 프로젝트 식별자와 터미널을 확인하세요")
    print(json.dumps(doc, ensure_ascii=False, indent=2) if args.json else render(doc, args.lang))
    if any(row["status"] == "ERROR" for row in doc["checks"]):
        return 2
    return {"HOLD": 1, "SETTINGS_MATCH": 0, "INCOMPLETE": 3}[doc["decision"]]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    sys.exit(main())
