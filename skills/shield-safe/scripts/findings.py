"""Combine existing scanner JSON reports into a private release ledger."""
import argparse
import hashlib
import json
import re
import stat
import os
import sys
from collections import Counter
from pathlib import Path

VERSION = "1.0.0-rc.1"
TOOLS = ("gitleaks", "osv")
LIMIT = 16 * 1024 * 1024
MAX_EVENTS = 25000
STATES = {
    "NEW": "신규", "OPEN": "지속", "ABSENT": "미탐지·확인 필요",
    "UNVERIFIED": "도구 결과 없음", "CONFIRMED": "담당자 수정 확인",
    "REOPENED": "수정 확인 후 재발", "RETURNED": "다시 탐지", "CLOSED": "기존 수정 기록",
}


def require(ok):
    if not ok:
        raise ValueError


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def invalid(_):
    raise ValueError


def read_local(path, limit):
    require(".." not in path.parts and not str(path).startswith(("//", "\\\\")))
    path = path.absolute()
    for entry in [*reversed(path.parents), path]:
        info = entry.lstat()
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= limit)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    for check in (before, after, path.lstat()):
        require(os.path.samestat(info, check) and check.st_nlink == 1 and
                check.st_size == info.st_size == len(raw) <= limit and
                check.st_mtime_ns == info.st_mtime_ns)
    return raw


def read(path):
    raw = read_local(path, LIMIT)
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_constant=invalid)


def array(value):
    require(type(value) is list)
    return value


def number(value):
    require(type(value) is int and 1 <= value <= 99999999)
    return value


def field(obj, key):
    value = obj[key]
    require(type(value) is str and 0 < len(value) <= 4096 and value.strip())
    return value


def identity(tool, *parts):
    payload = json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode()
    return tool + "-" + hashlib.sha256(payload).hexdigest()[:32]


def entries(tool, doc, index):
    if tool == "gitleaks":
        for i, item in enumerate(array(doc), 1):
            commit = item.get("Commit", "")
            require(isinstance(commit, str) and len(commit) <= 128)
            coords = [number(item["StartLine"])]
            for key in ("StartColumn", "EndLine", "EndColumn"):
                value = item.get(key, 0)
                require(type(value) is int and 0 <= value <= 99999999)
                coords.append(value)
            yield identity(tool, field(item, "RuleID"), field(item, "File"), commit, coords), f"{index}.{i}"
        return
    require(not doc.get("errors") and not doc.get("error") and not doc.get("experimental_generic_findings"))
    for i, group in enumerate(array(doc["results"]), 1):
        path = field(group["source"], "path")
        for j, row in enumerate(array(group["packages"]), 1):
            pkg = row["package"]
            field(pkg, "name")
            vulns = array(row.get("vulnerabilities", []))
            require(vulns or not row.get("groups"))
            for k, vuln in enumerate(vulns, 1):
                key = identity(tool, path, field(pkg, "ecosystem"), field(pkg, "name"),
                               field(pkg, "version"), field(vuln, "id"))
                yield key, f"{index}.{i}.{j}.{k}"


def ledger(args):
    project, release = number(args.project), number(args.release)
    runs = []
    if args.previous:
        old = read(args.previous)
        require(old["schema"] == "shieldsafe-ledger-1" and number(old["project"]) == project)
        runs = array(old["runs"])
        require(runs and old["release"] == runs[-1]["release"])
    counts, locations, sources = Counter(), {}, []
    total = 0
    for tool in TOOLS:
        paths = getattr(args, tool)
        if paths:
            sources.append(tool)
        for index, path in enumerate(paths, 1):
            require(index <= 32)
            for key, loc in entries(tool, read(path), index):
                total += 1
                require(total <= MAX_EVENTS)
                counts[key] += 1
                locations.setdefault(key, loc)
    require(sources)
    fixes = unique([item.split("=", 1) for item in args.confirm])
    runs.append(dict(release=release, sources=sources, seen=dict(counts), fixes=fixes))
    rows, history = replay(runs)
    for row in rows:
        row["location"] = locations.get(row["id"])
    states = Counter(r["state"] for r in rows)
    status = ("FINDINGS" if counts else "INCOMPLETE" if len(sources) < 2 or
              any(r["state"] in ("ABSENT", "UNVERIFIED") for r in rows) else "NO_CURRENT_ALERTS")
    return dict(schema="shieldsafe-ledger-1", version=VERSION, project=project,
                release=release, status=status, raw_count=total, unique_count=len(counts),
                duplicates=total-len(counts), states=dict(states), findings=rows, runs=history)


def replay(runs):
    # Rebuild from bounded, strictly validated observations. Never trust prior summaries.
    records, clean, refs = {}, [], set()
    prior = events = 0
    require(len(runs) <= 500)
    for run in runs:
        require(set(run) == {"release", "sources", "seen", "fixes"})
        release = number(run["release"])
        require(release > prior)
        prior = release
        sources = array(run["sources"])
        require(sources in (["gitleaks"], ["osv"], list(TOOLS)))
        seen, fixes = run["seen"], run["fixes"]
        require(type(seen) is dict and type(fixes) is dict)
        events += len(seen) + len(fixes)
        require(events <= MAX_EVENTS and sum(number(n) for n in seen.values()) <= MAX_EVENTS)
        for key in seen:
            require(re.fullmatch(r"(gitleaks|osv)-[0-9a-f]{32}", key))
            tool = key.split("-")[0]
            require(tool in sources)
            if key not in records:
                records[key] = dict(id=key, tool=tool, first=release, last=release,
                                    state="NEW", evidence=None, fixed_at=None)
            else:
                rec = records[key]
                rec["state"] = ("REOPENED" if rec["fixed_at"] else
                                "RETURNED" if rec["state"] in ("ABSENT", "UNVERIFIED") else "OPEN")
                rec.update(last=release, evidence=None, fixed_at=None)
        for key, ref in fixes.items():
            require(key in records and key not in seen and records[key]["tool"] in sources)
            require(not records[key]["fixed_at"] and re.fullmatch(r"E-[1-9][0-9]{0,5}", ref))
            require((key, ref) not in refs)
            refs.add((key, ref))
            records[key].update(fixed_at=release, evidence=ref, state="CONFIRMED")
        for key, rec in records.items():
            if key not in seen and key not in fixes:
                rec["state"] = ("CLOSED" if rec["fixed_at"] else
                                "ABSENT" if rec["tool"] in sources else "UNVERIFIED")
        clean.append(dict(release=release, sources=sources, seen=dict(sorted(seen.items())),
                          fixes=dict(sorted(fixes.items()))))
    return [records[k] for k in sorted(records)], clean


def render(doc, lang):
    ko = lang == "ko"
    run = doc["runs"][-1]
    lines = [f"# ShieldSafe v{VERSION} · P{doc['project']} · R{doc['release']}", "",
             f"**{doc['status']}** · " + ", ".join(run["sources"]), "",
             ("입력 → 고유 항목 · 중복 제거" if ko else "Input → unique · duplicates removed") +
             f"  {doc['raw_count']} → {doc['unique_count']} · {doc['duplicates']}", "",
             ("미탐지는 수정 증명이 아닙니다. 담당자 확인은 제출된 증빙 번호에 근거합니다." if ko else
              "Absence does not prove remediation. Confirmations are operator declarations."), "",
             ("|ID|상태|최초|최근 탐지|현재 횟수|원본 순번|수정 릴리스|증빙|" if ko else
              "|ID|State|First|Last seen|Count|Source index|Fixed at|Evidence|"),
             "|---|---|---|---|---|---|---|---|"]
    for row in doc["findings"]:
        key = row["id"]
        state = STATES[row["state"]] if ko else row["state"]
        lines.append(f"|{key}|{state}|{row['first']}|{row['last']}|{run['seen'].get(key, 0)}|"
                     f"{row['location'] or '-'}|{row['fixed_at'] or '-'}|{row['evidence'] or '-'}|")
    lines += ["", "## " + ("릴리스별 기록" if ko else "Release history"), ""]
    for event in doc["runs"]:
        lines.append(f"- R{event['release']} · {', '.join(event['sources'])} · "
                     f"{sum(event['seen'].values())} → {len(event['seen'])}")
        lines.extend(f"  - {k} · {v}" for k, v in event["fixes"].items())
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=int, required=True)
    parser.add_argument("--release", type=int, required=True)
    for tool in TOOLS:
        parser.add_argument("--" + tool, type=Path, action="append", default=[])
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--confirm", action="append", default=[], metavar="ID=E-N")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--lang", choices=["ko", "en"], default="en")
    args = parser.parse_args()
    try:
        doc = ledger(args)
        result = json.dumps(doc, indent=2) if args.json else render(doc, args.lang)
    except (ValueError, TypeError, AttributeError, KeyError, OSError, OverflowError, RecursionError, IndexError):
        print("Invalid report, history or confirmation / 입력 보고서·이력·확인 정보를 검토하세요.", file=sys.stderr)
        return 2
    print(result)
    return {"NO_CURRENT_ALERTS": 0, "FINDINGS": 1, "INCOMPLETE": 3}[doc["status"]]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
