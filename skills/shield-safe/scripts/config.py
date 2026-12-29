"""Read selected local configuration declarations without executing project code."""
import argparse
import json
import re
import stat
import sys
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from findings import read_local

VERSION = "1.0.0-rc.1"
FILES = {
    "next": ("next.config.js", "next.config.mjs", "next.config.ts", "next.config.mts"),
    "supabase": ("supabase/config.toml", "supabase/config.jsonc"),
    "vercel": ("vercel.json", "vercel.ts"),
}
# setting, desired value, policy when an explicit declaration differs
POLICY = {
    "next": (("productionBrowserSourceMaps", False, "REVIEW_REQUIRED"),
             ("poweredByHeader", False, "REVIEW_REQUIRED")),
    "supabase": (("auth.enable_refresh_token_rotation", True, "FAIL"),
                 ("auth.email.enable_confirmations", True, "REVIEW_REQUIRED"),
                 ("auth.email.double_confirm_changes", True, "FAIL")),
    "vercel": (("X-Content-Type-Options", "nosniff", "FAIL"),
               ("Referrer-Policy", "no-referrer / same-origin / strict-origin / strict-origin-when-cross-origin",
                "REVIEW_REQUIRED")),
}
MESSAGES = {
    "missing": ("No file. Confirm the effective setting.", "파일 없음. 실제 설정을 확인하세요."),
    "absent": ("Not declared. Check defaults or overrides.", "선언 없음. 기본값과 재정의를 확인하세요."),
    "unsupported": ("Dynamic or unsupported syntax. Review manually.", "동적 또는 미지원 구문입니다. 직접 검토하세요."),
    "multiple": ("Multiple configuration files. Resolve precedence.", "설정 파일이 여러 개입니다. 적용 순서를 확인하세요."),
    "invalid": ("Invalid input, unsafe path or read error.", "형식 오류, 허용되지 않은 경로 또는 읽기 오류입니다."),
    "scoped": ("Conditional, duplicate or scoped rule. Verify coverage.", "조건부·중복·부분 규칙입니다. 적용 범위를 확인하세요."),
    "match": ("Explicit declaration matches.", "명시한 값이 기준과 일치합니다."),
    "other": ("Different value. Confirm policy or update it.", "기준과 다른 값입니다. 의도를 확인하거나 수정하세요."),
    "inactive": ("Parent feature is disabled. Check applicability.", "상위 기능이 꺼져 있습니다. 적용 여부를 확인하세요."),
}


class Manual(Exception):
    pass


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def reject(_):
    raise ValueError


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique, parse_constant=reject)


def safe_stat(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError
    return info


def select(root, platform):
    candidates = []
    for name in FILES[platform]:
        path = root / name
        try:
            if path.parent != root and not stat.S_ISDIR(safe_stat(path.parent).st_mode):
                raise ValueError
            info = safe_stat(path)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError
        except FileNotFoundError:
            continue
        candidates.append(name)
    return candidates


# Tokenize only a deliberately small literal subset. No eval, imports or node.
TOKEN = re.compile(r"""(?P<space>\s+|//[^\r\n]*|/\*.*?\*/)|(?P<string>"(?:[^"\\\r\n]|\\.)*"|'(?:[^'\\\r\n]|\\.)*')|(?P<word>[a-zA-Z_$][\w$]*)|(?P<number>-?(?:0|[1-9]\d*)(?:\.\d+)?)|(?P<symbol>[{}\[\]:,;.=])""", re.S)


def literals(text, js=False):
    if js and ("\u2028" in text or "\u2029" in text):
        raise Manual
    tokens = []
    pos = 0
    while pos < len(text):
        token = TOKEN.match(text, pos)
        if not token:
            raise Manual
        pos = token.end()
        if token.lastgroup != "space":
            tokens.append(token.group())
    if js:
        # Strip a type-only NextConfig import and a static export wrapper.
        if tokens[:5] == ["import", "type", "{", "NextConfig", "}"] and tokens[5:7] in (
                ["from", "'next'"], ["from", '"next"']):
            tokens = tokens[7:]
            if tokens[:1] == [";"]:
                tokens.pop(0)
        if tokens[-1:] == [";"]:
            tokens.pop()
        if tokens[:2] == ["export", "default"]:
            tokens = tokens[2:]
        elif tokens[:4] == ["module", ".", "exports", "="]:
            tokens = tokens[4:]
        elif tokens[:1] == ["const"] and len(tokens) > 6:
            name = tokens[1]
            if tokens[-3:] == ["export", "default", name]:
                tokens = tokens[2:-3]
            elif tokens[-5:] == ["module", ".", "exports", "=", name]:
                tokens = tokens[2:-5]
            else:
                raise Manual
            if tokens[-1:] == [";"]:
                tokens.pop()
            if tokens[:2] == [":", "NextConfig"]:
                tokens = tokens[2:]
            if tokens[:1] != ["="]:
                raise Manual
            tokens.pop(0)
        else:
            raise Manual
        if tokens[-2:] == ["satisfies", "NextConfig"]:
            tokens = tokens[:-2]
    normalized = []
    for i, token in enumerate(tokens):
        following = tokens[i+1:i+2]
        if token == "," and following in (["}"], ["]"]):
            if not i or tokens[i-1] in ("{", "[", ","):
                raise ValueError
            continue
        if js and token.startswith("'"):
            if "\\" in token:
                raise Manual
            token = json.dumps(token[1:-1])
        elif js and re.fullmatch(r"[a-zA-Z_$][\w$]*", token):
            if following == [":"]:
                token = json.dumps(token)
            elif token not in ("true", "false", "null"):
                raise Manual
        normalized.append(token)
    return parse_json(" ".join(normalized))


def setting(doc, key):
    for part in key.split("."):
        if not isinstance(doc, dict):
            raise ValueError
        if part not in doc:
            return None
        doc = doc[part]
        if type(doc) not in (bool, dict):
            raise ValueError
    if type(doc) is not bool:
        raise ValueError
    return doc


def header(doc, key, expected):
    rules = doc.get("headers", [])
    if not isinstance(rules, list):
        raise ValueError
    matches = []
    for rule in rules:
        if not isinstance(rule, dict) or not isinstance(rule.get("source"), str) or not isinstance(rule.get("headers"), list):
            raise ValueError
        for entry in rule["headers"]:
            if not isinstance(entry, dict) or not isinstance(entry.get("key"), str):
                raise ValueError
            if entry["key"].lower() == key.lower():
                if not isinstance(entry.get("value"), str):
                    raise Manual
                if rule["source"] != "/(.*)" or set(rule) != {"source", "headers"}:
                    return "scoped"
                matches.append(entry["value"].strip().lower())
    if len(matches) > 1 or "routes" in doc:
        return "scoped"
    if not matches:
        return "absent"
    return "match" if matches[0] in expected.split(" / ") else "other"


def evaluate(doc, platform, key, expected):
    if not isinstance(doc, dict):
        raise ValueError
    if platform == "vercel":
        return header(doc, key, expected)
    if platform == "supabase" and (setting(doc, "auth.enabled") is False or
            (key.startswith("auth.email.") and setting(doc, "auth.email.enable_signup") is False
             and key.endswith("enable_confirmations"))):
        return "inactive"
    value = setting(doc, key)
    return "absent" if value is None else "match" if value is expected else "other"


def inspect(root, platform, lang):
    name = "-"
    reason = None
    try:
        files = select(root, platform)
        if len(files) != 1:
            reason = "multiple" if files else "missing"
        else:
            name = files[0]
            if name == "vercel.ts":
                raise Manual
            raw = read_local(root / name, 262144)
            if len(raw) > 262144:
                raise ValueError
            text = raw.decode("utf-8-sig")
            if platform == "next":
                doc = literals(text, js=True)
            elif name.endswith(".toml"):
                doc = tomllib.loads(text)
            elif name.endswith(".jsonc"):
                doc = literals(text)
            else:
                doc = parse_json(text)
    except Manual:
        reason = "unsupported"
    except (OSError, ValueError, RecursionError, OverflowError):
        reason = "invalid"
    rows = []
    for key, expected, mismatch in POLICY[platform]:
        try:
            code = reason or evaluate(doc, platform, key, expected)
        except Manual:
            code = "unsupported"
        except ValueError:
            code = "invalid"
        status = {"missing": "NOT_VERIFIED", "absent": "NOT_VERIFIED", "invalid": "ERROR",
                  "other": mismatch, "match": "PASS"}.get(code, "REVIEW_REQUIRED")
        rows.append(dict(platform=platform, file=name, setting=key, expected=expected,
                         status=status, reason=code, message=MESSAGES[code][lang == "ko"]))
    return rows


def check(root, platforms, lang):
    if ".." in root.parts or str(root).startswith(("//", "\\\\")):
        raise ValueError
    root = root.absolute()
    for parent in [*reversed(root.parents), root]:
        if not stat.S_ISDIR(safe_stat(parent).st_mode):
            raise ValueError
    rows = [row for p in platforms for row in inspect(root, p, lang)]
    states = {r["status"] for r in rows}
    decision = ("HOLD" if "FAIL" in states else "LOCAL_MATCH" if states == {"PASS"}
                else "INCOMPLETE")
    return dict(version=VERSION, scope="local_declarations", production_verified=False,
                decision=decision, checks=rows)


def render(result, lang):
    ko = lang == "ko"
    title = "로컬 설정 검토" if ko else "Local configuration review"
    note = ("운영 환경과 배포 가능 여부는 확인하지 않았습니다." if ko else
            "Production settings and release readiness remain unverified.")
    lines = [f"# ShieldSafe v{VERSION} · {title}", "", f"**{result['decision']}** · {note}", "",
             "|플랫폼|파일|설정|기준|상태|설명|" if ko else "|Platform|File|Setting|Expected|Status|Details|",
             "|---|---|---|---|---|---|"]
    for r in result["checks"]:
        expected = str(r["expected"]).lower()
        lines.append(f"|{r['platform']}|{r['file']}|{r['setting']}|{expected}|{r['status']}|{r['message']}|")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--platform", choices=FILES, action="append")
    parser.add_argument("--lang", choices=["en", "ko"], default="en")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = check(args.root, dict.fromkeys(args.platform or FILES), args.lang)
    except (OSError, ValueError):
        print("Invalid local directory / 로컬 폴더를 확인하세요.", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result, args.lang))
    if any(r["status"] == "ERROR" for r in result["checks"]):
        return 2
    return {"LOCAL_MATCH": 0, "HOLD": 1, "INCOMPLETE": 3}[result["decision"]]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
