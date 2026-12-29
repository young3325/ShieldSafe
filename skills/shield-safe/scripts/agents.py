"""Offline permission review of an explicit agent configuration and trusted baseline."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import tomllib
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from integrity import read_bytes
from findings import unique, invalid, require

VERSION = "1.0.0-rc.1"
LABELS = {
    "baseline": ("Compare complete declarations against approved settings", "승인한 전체 설정과 비교"),
    "sandbox": ("Restrict writes and host access", "쓰기와 호스트 접근 제한"),
    "approval": ("Review automatic approvals", "자동 승인 검토"),
    "roots": ("Review extra writable directories", "추가 쓰기 경로 검토"),
    "network": ("Review workspace network access", "작업 공간 네트워크 접근 검토"),
    "allow": ("Narrow preapproved tools", "사전 허용 도구 범위 축소"),
    "secrets": ("Review literal credentials and command arguments", "직접 입력한 인증정보와 명령 인수 검토"),
    "transport": ("Check HTTPS or review the local process", "HTTPS 또는 로컬 실행 프로세스 확인"),
    "tools": ("Set explicit tool limits", "허용 도구 범위 지정"),
    "servers": ("Check MCP server declarations", "MCP 서버 선언 확인"),
    "overrides": ("Review additional policies and profiles", "별도 정책과 프로필 확인"),
    "policy": ("Compare server and tool names with the separate allowlist", "별도 허용 목록과 서버·도구 이름 비교"),
}
SECRET = re.compile(r"token|password|passwd|secret|api[-_]?key|authorization|cookie|private[-_]?key|credential|access[-_]?key", re.I)
REF = re.compile(r"(?:Bearer )?\$(?:[A-Za-z_]\w*|\{[A-Za-z_]\w*\})", re.I)
P, F, R, U = "PASS", "FAIL", "REVIEW_REQUIRED", "NOT_VERIFIED"


def load(path, kind):
    raw = read_bytes(path, 1024*1024).decode("utf-8-sig")
    data = (tomllib.loads(raw) if kind == "codex" else
            json.loads(raw, object_pairs_hook=unique, parse_constant=invalid))
    require(type(data) is dict)
    return data


def secret_state(obj):
    result = P
    for group in ("env", "http_headers", "headers"):
        values = obj.get(group, {})
        require(type(values) is dict)
        for name, value in values.items():
            require(type(value) is str)
            if value and not REF.fullmatch(value):
                if SECRET.search(name) or value.lower().startswith(("bearer ", "basic ")):
                    return F
                result = R
    for k, value in obj.items():
        if k.lower() in ("token", "apikey", "api_key", "password", "secret", "clientsecret"):
            if not isinstance(value, str) or not REF.fullmatch(value):
                return F
    args = strings(obj.get("args", []))
    if any(SECRET.search(arg) or "://" in arg for arg in args):
        result = R
    return result


def strings(values):
    require(type(values) is list and all(isinstance(v, str) and v.strip() for v in values))
    return values


def transport(server):
    urls = [server[k] for k in ("httpUrl", "url") if k in server]
    if not urls:
        return R if server.get("command") else U
    if len(urls) != 1 or server.get("command"):
        return R
    require(isinstance(urls[0], str))
    url = urlsplit(urls[0])
    if not url.hostname:
        return U
    if url.scheme != "https" or url.username is not None or url.password is not None:
        return F
    if url.query or url.fragment or "\\" in urls[0] or any(c.isspace() for c in urls[0]):
        return R
    return P


def audit(kind, data, baseline=None, lang="en", policy=None):
    rows = []

    def add(scope, key, status):
        rows.append(dict(scope=scope, rule=key, status=status, action=LABELS[key][lang=="ko"]))

    def compare(current, expected):
        if expected is None:
            return U
        canonical = lambda x: json.dumps(x, sort_keys=True, allow_nan=False)
        return P if canonical(current) == canonical(expected) else F

    field = "mcp_servers" if kind == "codex" else "mcpServers"
    if policy is not None:
        require(set(policy)=={"agent","servers"} and policy["agent"]==kind)
        require(type(policy["servers"]) is dict)
        for server_name, names in policy["servers"].items():
            require(server_name.strip() and "*" not in server_name)
            require(all("*" not in t for t in strings(names)))
    servers = data.get(field, {})
    require(type(servers) is dict and len(servers) <= 256)
    require(("mcpServers" if kind=="codex" else "mcp_servers") not in data)
    old = baseline.get(field, {}) if baseline is not None else {}
    require(type(old) is dict)
    add("agent", "baseline", compare(data, baseline))
    add("agent", "secrets", secret_state(data))
    if kind=="codex" and "shell_environment_policy" in data:
        shell = data["shell_environment_policy"]
        require(type(shell) is dict)
        add("shell","secrets",secret_state({"env":shell.get("set",{})}))
    if kind == "codex":
        mode = data.get("sandbox_mode")
        add("agent","sandbox", {"read-only":P,"workspace-write":R,"danger-full-access":F}.get(mode,U))
        add("agent","approval", {"never":R,"on-request":R,"on-failure":R,"untrusted":P}.get(data.get("approval_policy"),U))
        workspace = data.get("sandbox_workspace_write", {})
        require(type(workspace) is dict)
        if mode == "workspace-write" or workspace:
            add("agent","roots", R if strings(workspace.get("writable_roots", [])) else P)
            net = workspace.get("network_access")
            add("agent","network", P if net is False else R if net is True else U)
        if any(k in data for k in ("profiles","profile","permissions","shell_environment_policy")):
            add("agent","overrides",R)
    elif kind == "claude":
        perm = data.get("permissions", {})
        require(type(perm) is dict)
        mode = perm.get("defaultMode")
        add("agent","approval", F if mode=="bypassPermissions" else P if mode in ("default","plan") else R if mode else U)
        allowed = strings(perm.get("allow", []))
        add("agent","allow", F if any(v in ("*","Bash","Bash(*)","mcp__*") for v in allowed) else R if allowed else U)
        if data.get("enableAllProjectMcpServers") or perm.get("additionalDirectories"):
            add("agent","overrides",R)
    else:
        tools = data.get("tools", {})
        require(type(tools) is dict)
        add("agent","allow", R if tools.get("allowed") else U)
        if data.get("security") or data.get("mcp"):
            add("agent","overrides",R)
    if not servers:
        add("agent","servers",U)
    for index, (name, server) in enumerate(servers.items(), 1):
        require(isinstance(server, dict) and name.strip())
        scope = f"MCP-{index}"
        add(scope,"baseline", U if baseline is None else F if name not in old else compare(server,old[name]))
        add(scope,"secrets",secret_state(server))
        add(scope,"transport",transport(server))
        tools = server.get("enabled_tools" if kind=="codex" else "includeTools") if kind!="claude" else None
        add(scope,"tools", U if tools is None else R if not strings(tools) or any("*" in x for x in tools) else P)
        if policy is not None:
            allowed = policy["servers"].get(name)
            add(scope,"policy", F if allowed is None else U if not tools else
                P if set(tools).issubset(allowed) else F)
        overrides = server.get("tools", {})
        require(type(overrides) is dict and all(type(v) is dict for v in overrides.values()))
        modes = [server.get("default_tools_approval_mode")] + [v.get("approval_mode") for v in overrides.values()]
        if server.get("trust") is True or "approve" in modes:
            approval = F
        elif kind == "codex" and all(m=="prompt" for m in modes):
            approval = P
        elif kind == "gemini" and server.get("trust") is False:
            approval = P
        else:
            approval = U
        add(scope,"approval",approval)
        if any(server.get(k) for k in ("env_vars","env_http_headers","bearer_token_env_var","http_headers_helper")):
            add(scope,"overrides",R)
    counts = Counter(row["status"] for row in rows)
    result = "HOLD" if counts[F] else "INCOMPLETE" if counts[R]+counts[U] else "DECLARATIONS_MATCH"
    return dict(version=VERSION, agent=kind, decision=result, counts=dict(counts), checks=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=("codex","claude","gemini"))
    parser.add_argument("file", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--policy", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--lang", choices=("ko","en"), default="en")
    args = parser.parse_args()
    try:
        if args.baseline:
            require(not args.file.samefile(args.baseline))
        doc = audit(args.agent, load(args.file,args.agent),
                    load(args.baseline,args.agent) if args.baseline else None, args.lang,
                    load(args.policy,"json") if args.policy else None)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        print("Invalid configuration or baseline / 설정 또는 비교 파일 오류", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(doc, ensure_ascii=False, indent=2))
    else:
        print("# ShieldSafe v"+VERSION+" · "+args.agent+" · "+doc["decision"])
        for r in doc["checks"]:
            print("- {scope} · {rule} · {status} · {action}".format(**r))
    return {"HOLD":1,"INCOMPLETE":3,"DECLARATIONS_MATCH":0}[doc["decision"]]


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    sys.exit(main())
