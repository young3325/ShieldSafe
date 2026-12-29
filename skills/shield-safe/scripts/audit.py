"""Offline, evidence-aware project review. No project code or network access."""
import argparse
from collections import Counter
from datetime import date, datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import agents
import config
import findings
import hosted
import infra
import integrity
import provenance
import review
from findings import require
from integrity import read_bytes

VERSION = "1.0.0-rc.1"
LOCAL = {"dockerfile":"Dockerfile","codex":".codex/config.toml","claude":".claude/settings.json",
         "mcp":".mcp.json","gemini":".gemini/settings.json"}
INPUTS = ("aws","azure","gcs","compose","inspect","evidence","hosted","gitleaks","osv")
MODULES = (*config.FILES,*LOCAL,*INPUTS,"signed","skill")
ERRORS = (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError,RecursionError,subprocess.SubprocessError)
LEVELS = ("HIGH","MEDIUM","LOW")
STATES = frozenset(review.STATES)
FIXED = {
    "gap":("Supply the missing configuration or evidence","설정 또는 증빙을 제공하세요"),
    "error":("Check input type, size and path","자료 형식·크기·경로를 확인하세요"),
    "lost":("Prior item absent. Confirm scope before closing","이전 항목 누락. 종료 전 범위를 확인하세요"),
    "release":("Provide production evidence with applicable checks","운영 환경에서 적용할 항목의 증빙을 확인하세요"),
    "alert":("Review this alert in the private scanner report","비공개 원본에서 이 경고를 검토하세요"),
    "empty":("No alerts in submitted data. Confirm coverage","제출 자료에 경고 없음. 범위를 확인하세요"),
    "unknown":("No supported markers. Select the application root","지원 표식 없음. 앱 루트를 지정하세요"),
    "compare":("Compare with a private approved baseline","비공개 승인 기준과 비교하세요"),
    "skill":("Verify source, signature and installed files","출처·서명·설치 파일 일치 확인"),
    "signed":("Verify signed ledger and review outstanding alerts","서명 이력과 미해결 경고 확인"),
}


def directory(path):
    require(".." not in path.parts and not str(path).startswith(("//","\\\\")))
    path = path.absolute()
    for part in [*reversed(path.parents),path]:
        require(stat.S_ISDIR(config.safe_stat(part).st_mode))
    return path


def present(root, relative):
    path = root/relative
    try:
        if path.parent != root:
            directory(path.parent)
        info = config.safe_stat(path)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink==1)
        return True
    except FileNotFoundError:
        return False


def document(path,limit=1048576):
    obj = config.parse_json(read_bytes(path,limit).decode("utf-8-sig"))
    require(type(obj) is dict)
    return obj


def policy(path, project):
    if not path:
        return set(),{},{}
    doc = document(path)
    require(set(doc)=={"project","required","priority","exceptions"})
    require(project and findings.number(doc["project"])==project)
    required = doc["required"]
    require(type(required) is list and set(required)<=set(MODULES))
    levels = doc["priority"]
    require(type(levels) is dict and levels.keys()<=set(MODULES) and all(v in LEVELS for v in levels.values()))
    require(type(doc["exceptions"]) is list)
    exceptions = {}
    for item in doc["exceptions"]:
        require(set(item)=={"id","owner","reason","expires","ref"})
        key = item["id"]
        require(key in review.RULES and key not in exceptions)
        require(re.fullmatch(r"O-[1-9]\d{0,5}",item["owner"],re.ASCII))
        require(re.fullmatch(r"E-[1-9]\d{0,5}",item["ref"],re.ASCII))
        require(item["reason"] in ("mitigated","deferred","risk_accepted"))
        require(date.fromisoformat(item["expires"]).isoformat()==item["expires"])
        exceptions[key]=item
    return set(required),levels,exceptions


def discover(root, inputs):
    selected = set()
    for name, files in config.FILES.items():
        if any(present(root,f) for f in files):
            selected.add(name)
    selected.update(k for k,f in LOCAL.items() if present(root,f))
    if any(present(root,f) for f in ("compose.yaml","compose.yml","docker-compose.yaml","docker-compose.yml")):
        selected.add("compose")
    if present(root,"package.json"):
        pkg = document(root/"package.json")
        for section in ("dependencies","devDependencies","optionalDependencies"):
            deps = pkg.get(section,{})
            require(type(deps) is dict)
            for key,dep in (("next","next"),("supabase","@supabase/supabase-js"),("vercel","@vercel/node")):
                if dep in deps:
                    selected.add(key)
        selected.add("osv")
    if any(present(root,f) for f in ("requirements.txt","go.mod","Cargo.lock","package-lock.json","pnpm-lock.yaml","yarn.lock")):
        selected.add("osv")
    if inputs:
        selected.update(k for k in INPUTS if present(inputs,k+".json"))
    return selected


def run(args):
    root = directory(args.root)
    inputs = directory(args.inputs) if args.inputs else None
    project = findings.number(args.project) if args.project is not None else None
    required,levels,exceptions = policy(args.policy,project)
    selected = discover(root,inputs) | required
    if getattr(args, "baseline", False):
        selected.update(("gitleaks", "osv", "evidence"))
    if args.signed_ledger:
        require(args.ledger_key and project)
        selected.add("signed")
    else:
        require(not args.ledger_key)
    if args.skill:
        require(args.manifest and args.skill_key and args.source)
        selected.add("skill")
    else:
        require(not (args.manifest or args.skill_key or args.source))
    ko = args.lang=="ko"
    today = datetime.now(timezone.utc).date().isoformat()
    rows = {}
    def add(module,key,status,action,priority="MEDIUM",ref=None):
        code = module+"."+key
        require(code not in rows and status in STATES and len(rows)<5000)
        rows[code]=dict(id=code,status=status,action=action,priority=levels.get(module,priority),
                        ref=ref,change="NEW" if args.previous else "-",exception=None)

    def fixed(module,key,status,reason,priority="MEDIUM"):
        add(module,key,status,FIXED[reason][ko],priority)

    def collect(m):
        if m=="skill":
            if not args.skill:
                fixed(m,"missing","NOT_VERIFIED","gap")
                return
            diff=provenance.verify(args.skill,args.source,args.manifest,args.skill_key)
            fixed(m,"signature","FAIL" if any(diff.values()) else "PASS","skill","HIGH")
        elif m=="signed":
            if not args.signed_ledger:
                fixed(m,"missing","NOT_VERIFIED","gap")
                return
            records,runs=integrity.verify(args.signed_ledger,read_bytes(args.ledger_key,4096).decode("utf8"),project)
            states={r["state"] for r in records}
            status=("FAIL" if states & {"REOPENED","RETURNED"} else
                    "REVIEW_REQUIRED" if states-{"CONFIRMED","CLOSED"} or len(runs[-1]["sources"])<2 else "PASS")
            fixed(m,"ledger",status,"signed","HIGH")
        elif m in config.FILES:
            for r in config.inspect(root,m,args.lang):
                add(m,r["setting"],r["status"],f'{r["expected"]} · {r["message"]}')
        elif m in LOCAL and m!="dockerfile":
            path = root/LOCAL[m]
            kind = "claude" if m=="mcp" else m
            if not present(root,LOCAL[m]):
                fixed(m,"missing","NOT_VERIFIED","gap")
                return
            for r in agents.audit(kind,agents.load(path,kind),lang=args.lang)["checks"]:
                add(m,r["scope"]+"."+r["rule"],r["status"],r["action"],"HIGH")
        elif m=="dockerfile" or (inputs and present(inputs,m+".json")):
            path = root/"Dockerfile" if m=="dockerfile" else inputs/(m+".json")
            if m=="dockerfile" and not present(root,"Dockerfile"):
                fixed(m,"missing","NOT_VERIFIED","gap")
            elif m=="evidence":
                src=review.load(path)
                require(project and src["project"]==project)
                doc=review.review(src,lang=args.lang)
                if src["environment"]!="production" or not doc["counts"]["PASS"]:
                    fixed(m,"scope","NOT_VERIFIED","release")
                for r in doc["controls"]:
                    add(m,r["id"],r["status"],r["action"],r["priority"],r.get("ref"))
            elif m=="hosted":
                doc=document(path)
                require(doc["scope"]=="selected_management_settings" and type(doc["checks"]) is list)
                ids=set()
                for r in doc["checks"]:
                    key=r["id"]
                    require(key in hosted.LABELS and key not in ids)
                    require(r["status"] in ("FAIL","ERROR","PASS","REVIEW_REQUIRED","NOT_VERIFIED"))
                    ids.add(key)
                    add(m,key,r["status"],hosted.LABELS[key][ko],"HIGH")
                sup=set(hosted.GROUPS["auth"]+hosted.GROUPS["ssl"])
                ver=set(hosted.GROUPS["project"])
                require(ids in (sup,ver,sup|ver))
                fixed(m,"scope","REVIEW_REQUIRED","compare")
            elif m in findings.TOOLS:
                counts=Counter()
                for i,(key,_) in enumerate(findings.entries(m,findings.read(path),1),1):
                    require(i<=findings.MAX_EVENTS)
                    counts[key]+=1
                    require(len(counts)<=1000)
                if not counts:
                    fixed(m,"report","PASS","empty")
                for key,count in counts.items():
                    add(m,key,"REVIEW_REQUIRED",FIXED["alert"][ko]+f" ×{count}","HIGH")
            else:
                for r in infra.review(m,path,args.lang)["checks"]:
                    add(m,str(r["target"])+"."+r["rule"],r["status"],r["action"],"HIGH")
        elif m in findings.TOOLS:
            add(m,"missing","NOT_VERIFIED",
                (f"비공개 입력 폴더에 {m}.json 검사 결과를 제공하세요. 자동 실행하지 않습니다."
                 if ko else f"Supply {m}.json in the private input folder. No scanner was run."))
        elif m=="evidence":
            fixed(m,"scope","NOT_VERIFIED","release")
        else:
            fixed(m,"missing","NOT_VERIFIED","gap")

    if not selected:
        fixed("discovery","empty","NOT_VERIFIED","unknown")
    for m in sorted(selected):
        before = set(rows)
        try:
            collect(m)
        except ERRORS:
            for key in rows.keys()-before:
                del rows[key]
            fixed(m,"invalid","ERROR","error","HIGH")
    if "evidence" not in selected:
        fixed("evidence","scope","NOT_VERIFIED","release")
    for key,item in exceptions.items():
        row=rows.get("evidence."+key)
        if row and row["status"]=="FAIL" and row["ref"]==item["ref"]:
            row["exception"]="ACTIVE" if item["expires"]>=today else "EXPIRED"
        else:
            fixed("policy",key,"REVIEW_REQUIRED","compare")

    if args.previous:
        previous=document(args.previous,8*1024*1024)
        require(project and previous["schema"]=="shieldsafe-audit-1" and
                findings.number(previous["project"])==project and type(previous["rows"]) is list)
        require(0<len(previous["rows"])<=5000)
        seen=set()
        current_hashes = {hashlib.sha256(k.encode()).hexdigest()[:24] for k in rows}
        for old in previous["rows"]:
            k=old["id"]
            require(re.fullmatch(r"[A-Za-z0-9.-]{1,128}",k) and k not in seen and old["status"] in STATES)
            seen.add(k)
            if k not in rows:
                # Do not reflect arbitrary strings from the comparison file.
                if re.fullmatch(r"history\.[a-f0-9]{24}",k):
                    code=k.split(".")[1]
                else:
                    code=hashlib.sha256(k.encode()).hexdigest()[:24]
                if code not in current_hashes and k.split(".")[0] in MODULES+("history",):
                    if not k.endswith((".missing",".scope",".invalid",".report")):
                        fixed("history",code,"NOT_VERIFIED","lost","HIGH")
                continue
            r=rows[k]
            a,b=old["status"],r["status"]
            if a=="FAIL" and b=="NOT_APPLICABLE":
                r.update(status="REVIEW_REQUIRED",change="RECHECK",action=FIXED["compare"][ko])
            elif a==b:
                r["change"]="UNCHANGED"
            elif b=="PASS" and a in ("FAIL","REVIEW_REQUIRED","ERROR"):
                if a=="FAIL" and k.startswith("evidence.") and (not old.get("ref") or old.get("ref")==r["ref"]):
                    r.update(status="REVIEW_REQUIRED",change="RECHECK",action=FIXED["compare"][ko])
                else:
                    r["change"]="IMPROVED"
            elif b=="FAIL" or a=="PASS":
                r["change"]="WORSE"
            else:
                r["change"]="CHANGED"

    def rank(r):
        return (("ERROR","FAIL","REVIEW_REQUIRED","NOT_VERIFIED","SKIPPED","PASS","NOT_APPLICABLE").index(r["status"]),
                LEVELS.index(r["priority"]),r["id"])
    ordered=sorted(rows.values(),key=rank)
    counts=Counter(r["status"] for r in ordered)
    blocked=any(r["status"]=="FAIL" and r["exception"]!="ACTIVE" for r in ordered)
    decision=("HOLD" if blocked else "INCOMPLETE" if any(counts[x] for x in review.PENDING)
              else "ACCEPTED_RISK" if counts["FAIL"] else "REVIEW_COMPLETE")
    return dict(schema="shieldsafe-audit-1",version=VERSION,project=project,date=today,decision=decision,
                modules=sorted(selected),counts=dict(counts),changes=dict(Counter(r["change"] for r in ordered)),
                exceptions=list(exceptions.values()),rows=ordered)


def render(doc,lang,fmt):
    if fmt=="json":
        return json.dumps(doc,ensure_ascii=False,indent=2)
    ko=lang=="ko"
    title="배포 전 통합 검토" if ko else "Release review"
    note={
        "HOLD":("Resolve blocking failures before release.","배포 보류를 권고합니다. 미해결 위반을 먼저 수정하세요."),
        "INCOMPLETE":("Review missing evidence and errors.","검토 미완료입니다. 오류와 미확인 항목을 확인하세요."),
        "ACCEPTED_RISK":("Review accepted risks before deciding.","수용된 위험이 남았습니다. 담당자가 배포 여부를 결정하세요."),
        "REVIEW_COMPLETE":("Selected checks complete. Owner decides.","선택한 항목의 검토를 마쳤습니다. 담당자가 배포 여부를 결정하세요.")
    }[doc["decision"]][ko]
    caption=("선택한 파일 기준이며 보안 인증이 아닙니다. 누락은 수정 완료를 뜻하지 않습니다." if ko else
             "Selected inputs only. No safety certification. Missing items do not prove remediation.")
    modules=" · ".join(doc["modules"]) or "—"
    headings=(["항목","상태","우선순위","변화","증빙 / 예외","확인 기준 및 조치"] if ko else
              ["Control","Status","Priority","Change","Evidence / exception","Check or next action"])
    rows=[[r["id"],r["status"],r["priority"],r["change"],
           " ".join(filter(None,[r["ref"],r["exception"]])) or "—",r["action"]] for r in doc["rows"]]
    totals=" · ".join(f"{key} {n}" for key,n in doc["counts"].items())
    changes=" · ".join(f"{k} {n}" for k,n in doc["changes"].items() if k!="-") or (
        "이전 보고서 없음" if ko else "No previous report")
    footer=["{id} · {owner} · {ref} · {reason} · {expires} UTC".format(**i) for i in doc["exceptions"]]
    label="위험 수용 기록 · 만료일" if ko else "Risk decisions · expiration"
    if fmt=="md":
        lines=[f"# ShieldSafe · {title}","","**"+doc["decision"]+"** — "+note,"",doc["date"]+" · "+modules,
               "",totals,"",changes,"","|"+"|".join(headings)+"|","|"+("---|"*len(headings))]
        lines.extend("|"+"|".join(escape(v).replace("|","&#124;") for v in row)+"|" for row in rows)
        if footer:
            lines.extend(["","## "+label,"",*["- "+f for f in footer]])
        return "\n".join([*lines,"",caption])
    css="""body{margin:0;background:#f3f6fa;color:#172841;font:15px/1.55 system-ui,sans-serif}
    main{max-width:1180px;margin:auto;padding:4vw}header{background:#122943;color:white;padding:30px;border-radius:14px}
    h1{margin:6px 0;font-size:clamp(23px,4vw,34px)}small{letter-spacing:1px;color:#a7dcd9}
    section{background:white;border:1px solid #d9e1e9;border-radius:12px;margin:18px 0;overflow:auto}
    table{width:100%;border-collapse:collapse;font-size:13px}td,th{padding:12px;text-align:left;border-bottom:1px solid #e4ebf0}
    th{background:#e7edf3}td:first-child{font-family:monospace;overflow-wrap:anywhere;max-width:220px}
    td:last-child{min-width:205px}.FAIL,.ERROR{color:#a11c37}.PASS{color:#00644c}.REVIEW_REQUIRED,.NOT_VERIFIED{color:#875100}
    strong{font-weight:700}footer{color:#486076}p{overflow-wrap:anywhere}@media print{main{padding:0}tr{break-inside:avoid}section{overflow:visible}}"""
    out=[f'<!doctype html><html lang="{lang}"><meta charset="utf-8">',
         """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">""",
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         f"<title>ShieldSafe · {title}</title><style>{css}</style><body><main><header>",
         f"<small>SHIELDSAFE / {VERSION} · {doc['date']} UTC</small><h1>{title} · {doc['decision']}</h1>",
         f"<p>{note}</p>{escape(modules)}</header><p><strong>{escape(totals)}</strong></p><p>{escape(changes)}</p>",
         "<section><table><thead><tr>","".join(f"<th>{escape(h)}</th>" for h in headings),"</tr></thead><tbody>"]
    for row in rows:
        out.append("<tr>"+"".join(f'<td><strong class="{escape(v)}">{escape(v)}</strong></td>' if i==1
                                  else f"<td>{escape(v)}</td>" for i,v in enumerate(row))+"</tr>")
    out.append("</tbody></table></section>")
    if footer:
        out.append(f"<h2>{label}</h2>"+"".join(f"<p>{escape(line)}</p>" for line in footer))
    return "".join(out)+f"<footer>{caption}</footer></main></body></html>"


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("root",type=Path)
    parser.add_argument("--project",type=int)
    for name in ("inputs","policy","previous","skill","manifest","skill-key","signed-ledger","ledger-key"):
        parser.add_argument("--"+name,type=Path)
    parser.add_argument("--baseline", action="store_true",
                        help="Also require secret, dependency and production evidence. No live scans.")
    parser.add_argument("--source")
    parser.add_argument("--lang",choices=["ko","en"],default="en")
    parser.add_argument("--format",choices=["md","json","html"],default="md")
    args=parser.parse_args(argv)
    try:
        doc=run(args)
        output=render(doc,args.lang,args.format)
    except ERRORS:
        print("Invalid scope, policy or comparison / 범위·정책·비교 자료 오류",file=sys.stderr)
        return 2
    print(output)
    if doc["counts"].get("ERROR"):
        return 2
    return {"HOLD":1,"INCOMPLETE":3,"REVIEW_COMPLETE":0,"ACCEPTED_RISK":4}[doc["decision"]]


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    sys.exit(main())
