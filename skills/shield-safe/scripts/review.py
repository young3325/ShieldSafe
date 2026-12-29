"""ShieldSafe offline release evidence review. Python 3.11+."""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from integrity import read_bytes

VERSION = "1.0.0-rc.1"
CATALOG = Path(__file__).resolve().parents[1] / "references" / "controls.tsv"
with CATALOG.open(encoding="utf-8") as stream:
    RULES = {r["id"]: r for r in csv.DictReader(stream, delimiter="\t")}
STATES = ("PASS", "FAIL", "REVIEW_REQUIRED", "NOT_VERIFIED", "ERROR",
          "SKIPPED", "NOT_APPLICABLE")
PENDING = STATES[2:6]


def require(condition):
    if not condition:
        raise ValueError


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def load(path):
    raw = read_bytes(path, 131072)
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    require(type(data) is dict and set(data) == {"project", "release", "environment", "checks"})
    for key in ("project", "release"):
        require(type(data[key]) is int and 0 < data[key] <= 99999999)
    require(data["environment"] in ("production", "staging", "local"))
    checks = data["checks"]
    require(type(checks) is dict and checks.keys() <= RULES.keys())
    for key, item in checks.items():
        require(type(item) is dict and item.get("status") in STATES)
        status = item["status"]
        if status in ("PASS", "FAIL", "NOT_APPLICABLE"):
            require(set(item) == {"status", "source", "ref"})
            expected = "scope" if status == "NOT_APPLICABLE" else RULES[key]["source"]
            require(item["source"] == expected and type(item["ref"]) is str)
            require(re.fullmatch(r"E-[1-9][0-9]{0,5}", item["ref"]))
        else:
            require(set(item) == {"status"})
    return data


def review(data, previous=None, lang="en"):
    if previous:
        require(all(data[k] == previous[k] for k in ("project", "environment")))
        require(previous["release"] < data["release"])
    rows = []
    for key, rule in RULES.items():
        item = data["checks"].get(key, {"status": "NOT_VERIFIED"})
        retest = "-"
        if previous:
            old = previous["checks"].get(key, {})
            if old.get("status") == "FAIL":
                if item["status"] == "PASS" and item["ref"] != old["ref"]:
                    retest = "RETEST_PASS"
                else:
                    retest = "OPEN"
                    if item["status"] in ("PASS", "NOT_APPLICABLE"):
                        item = {"status": "REVIEW_REQUIRED"}
        rows.append(dict(id=key, priority=rule["priority"], action=rule[
            "korean" if lang == "ko" else "english"], required=rule["source"],
            retest=retest, **item))
    counts = Counter(r["status"] for r in rows)
    blocked = any(r["status"] == "FAIL" or r["retest"] == "OPEN" for r in rows)
    incomplete = (not counts["PASS"] or data["environment"] != "production"
                  or any(counts[s] for s in PENDING))
    gate = "HOLD" if blocked else "INCOMPLETE" if incomplete else "REVIEW_COMPLETE"
    return dict(version=VERSION, project=data["project"], release=data["release"],
                environment=data["environment"], previous=previous["release"] if previous else None,
                decision=gate, counts={s: counts[s] for s in STATES}, controls=rows)


def markdown(result, lang):
    def tr(en, ko):
        return ko if lang == "ko" else en

    rows = result["controls"]
    lines = ["# ShieldSafe v" + VERSION, "",
             f"P{result['project']} · R{result['release']} · {result['environment']}", "",
             "## 1. " + tr("Should I deploy?", "지금 배포해도 될까요?"),
             "**" + result["decision"] + "** — " + {
                 "HOLD": tr("Resolve open failures before release.", "미해결 문제로 배포 보류를 권고합니다."),
                 "INCOMPLETE": tr("Production review is incomplete.", "운영 환경 검토가 미완료입니다."),
                 "REVIEW_COMPLETE": tr("Recorded checks complete. Owner decides.", "기록 검토 완료. 최종 결정은 담당자가 내립니다.")
             }[result["decision"]], "",
             tr("Reported evidence only. No security guarantee.", "제출한 증빙 기록 기준이며 안전을 보증하지 않습니다."), "",
             " · ".join(f"{s} {n}" for s, n in result["counts"].items()), ""]

    def section(title, group):
        lines.extend(["## " + title, ""])
        if not group:
            lines.extend([tr("None recorded.", "기록 없음"), ""])
            return
        lines.extend([tr("|ID|Priority|Status|Required evidence / ref|Control or next action|",
                         "|ID|우선순위|상태|필요 증빙 / 번호|확인 기준 또는 다음 조치|"),
                      "|---|---|---|---|---|"])
        for r in group:
            lines.append(f"|{r['id']}|{r['priority']}|{r['status']}|"
                         f"{r.get('source', r['required'])} / {r.get('ref', '-')}|{r['action']}|")
        lines.append("")

    issues = [r for r in rows if r["status"] == "FAIL" or r["retest"] == "OPEN"]
    section(tr("2. What needs fixing first?", "2. 무엇을 먼저 수정해야 할까요?"),
            sorted(issues, key=lambda r: r["priority"]))
    section(tr("3. What passed?", "3. 어떤 항목이 통과했나요?"),
            [r for r in rows if r["status"] == "PASS"])
    section(tr("4. What remains unverified?", "4. 무엇이 아직 미확인인가요?"),
            sorted([r for r in rows if r["status"] in PENDING], key=lambda r: r["priority"]))
    section(tr("Out of scope", "적용 제외"), [r for r in rows if r["status"] == "NOT_APPLICABLE"])
    lines.extend(["## " + tr("5. Did the fixes pass retesting?", "5. 수정 후 재검증을 통과했나요?"), ""])
    if result["previous"]:
        lines.append(f"R{result['previous']} → R{result['release']}")
        lines.extend(f"- {r['id']} · {r['retest']}" for r in rows if r["retest"] != "-")
        if not any(r["retest"] != "-" for r in rows):
            lines.append(tr("No previous failures.", "이전 실패 기록 없음"))
    else:
        lines.append(tr("No baseline supplied.", "비교할 이전 기록이 없습니다."))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--template", action="store_true")
    parser.add_argument("--lang", choices=["ko", "en"], default="en")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.template:
        if args.file or args.previous:
            parser.error("Use --template alone")
        print(json.dumps(dict(project=1, release=1, environment="local",
                              checks={k: {"status": "NOT_VERIFIED"} for k in RULES}), indent=2))
        return 0
    if not args.file:
        parser.error("Provide an evidence file or --template")
    try:
        result = review(load(args.file), load(args.previous) if args.previous else None, args.lang)
    except (ValueError, OSError, RecursionError, OverflowError):
        print("Invalid evidence or baseline. Check the input guide. / 증빙 형식 또는 비교 대상 오류", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else markdown(result, args.lang))
    return {"HOLD": 1, "INCOMPLETE": 3, "REVIEW_COMPLETE": 0}[result["decision"]]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
