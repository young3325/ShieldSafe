"""Review local Docker and cloud storage configuration snapshots. No network or child processes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from integrity import read_bytes
from findings import unique, invalid, require

VERSION = "1.0.0-rc.1"
P, F, R, U = "PASS", "FAIL", "REVIEW_REQUIRED", "NOT_VERIFIED"
AWS = ("BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets")
LABELS = {
    "user": ("Run as a nonzero numeric UID", "0이 아닌 숫자 UID로 실행"),
    "base": ("Use scratch or pin the final base by SHA-256", "최종 기반에 scratch 또는 SHA-256 고정 이미지 사용"),
    "build": ("Review secret-like ARG or ENV names across stages", "전체 빌드 단계의 민감정보 관련 ARG·ENV 이름 검토"),
    "privileged": ("Disable privileged mode", "특권 모드 해제"),
    "readonly": ("Use a read-only root filesystem", "루트 파일 시스템 읽기 전용 설정"),
    "caps": ("Drop ALL capabilities and review additions", "전체 권한 제거 및 추가 권한 검토"),
    "escalation": ("Require no-new-privileges", "추가 권한 획득 방지 설정"),
    "isolation": ("Avoid host network, PID and IPC sharing", "호스트 네트워크·PID·IPC 공유 제한"),
    "mounts": ("Review host binds and Docker socket access", "호스트 바인드 및 Docker 소켓 접근 검토"),
    "aws0": ("Block new public ACLs", "새 공개 ACL 차단"),
    "aws1": ("Ignore public ACLs", "공개 ACL 무시"),
    "aws2": ("Block new public bucket policies", "새 공개 버킷 정책 차단"),
    "aws3": ("Restrict public bucket policies", "공개 버킷 정책 적용 범위 제한"),
    "https": ("Require HTTPS", "HTTPS 강제"),
    "tls": ("Require TLS 1.2 or later", "최소 TLS 1.2 적용"),
    "blobs": ("Disable anonymous blob access", "Blob 익명 접근 차단"),
    "shared": ("Review Shared Key authorization", "공유 키 인증 제한 검토"),
    "public": ("Enforce public access prevention or verify inheritance", "공개 접근 방지 강제 또는 상속 확인"),
    "uniform": ("Enable uniform bucket-level access", "버킷 단위 일관된 접근 제어 적용"),
}


def flag(obj, key, expected=True, mismatch=F):
    if key not in obj or obj[key] is None:
        return U
    require(type(obj[key]) is bool)
    return P if obj[key] is expected else mismatch


def cloud(kind, data):
    require(type(data) is dict and "error" not in data)
    if kind == "aws":
        cfg = data["PublicAccessBlockConfiguration"]
        require(type(cfg) is dict)
        return {"aws"+str(i): flag(cfg,k) for i,k in enumerate(AWS)}
    if kind == "azure":
        cfg = data.get("properties",data)
        require(type(cfg) is dict and any(k in cfg for k in
            ("supportsHttpsTrafficOnly","enableHttpsTrafficOnly","minimumTlsVersion","allowBlobPublicAccess","allowSharedKeyAccess")))
        names = [k for k in ("supportsHttpsTrafficOnly","enableHttpsTrafficOnly") if k in cfg]
        require(len(names)<=1)
        tls = cfg.get("minimumTlsVersion")
        return dict(https=flag(cfg,names[0]) if names else U,
                    tls=P if tls in ("TLS1_2","TLS1_3") else F if tls in ("TLS1_0","TLS1_1") else U,
                    blobs=flag(cfg,"allowBlobPublicAccess",False),
                    shared=flag(cfg,"allowSharedKeyAccess",False,R))
    cfg = data["iamConfiguration"]
    require(type(cfg) is dict)
    access = cfg.get("uniformBucketLevelAccess",{})
    require(type(access) is dict)
    pap = cfg.get("publicAccessPrevention")
    return dict(public=P if pap=="enforced" else R if pap=="inherited" else U,
                uniform=flag(access,"enabled",True,R))


def user(value):
    if value is None or value=="":
        return U
    require(type(value) in (str,int))
    uid = str(value).split(":",1)[0]
    if uid=="root" or re.fullmatch("0+",uid):
        return F
    return P if re.fullmatch("[1-9][0-9]{0,9}",uid) and int(uid)<4294967295 else R


def dockerfile(text):
    require("\x00" not in text)
    lines = text.splitlines()
    require(len(lines)<=50000)
    stages, alias = {}, None
    base, uid, secret = None, None, False
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.endswith(("\\",chr(96))) or "<<" in line:
            return dict(base=U,user=U,build=R)
        parts = line.split(None,1)
        require(len(parts)==2)
        op, value = parts[0].upper(), parts[1]
        if op=="FROM":
            words = value.split()
            if words[0].startswith("--platform="):
                words = words[1:]
            require(len(words)==1 or (len(words)==3 and words[1].lower()=="as"))
            if alias:
                stages[alias] = (base, uid)
            alias = words[2].lower() if len(words)==3 else None
            require(alias not in stages)
            base, uid = stages.get(words[0].lower(), (words[0], None))
        elif op=="ONBUILD":
            return dict(base=U,user=U,build=R)
        elif op=="USER":
            require(base and len(value.split())==1)
            uid = value
        elif op in ("ARG","ENV"):
            secret |= bool(re.search(r"(?i)(?:^|\s)[\w.-]*(?:password|api_?key|secret|token|private_key)[\w.-]*(?==|\s|$)",value))
        elif op not in ("RUN","CMD","LABEL","EXPOSE","ADD","COPY","ENTRYPOINT","VOLUME","WORKDIR",
                        "ONBUILD","STOPSIGNAL","HEALTHCHECK","SHELL","MAINTAINER"):
            raise ValueError
    require(base)
    pinned = re.fullmatch(r"[^@\s$]+@sha256:[a-f0-9]{64}",base)
    return dict(base=P if pinned or base=="scratch" else R,user=user(uid),build=R if secret else P)


def strings(seq):
    if seq is None:
        return []
    require(type(seq) is list and all(type(s) is str for s in seq))
    return seq


def containers(obj, inspect):
    require(type(obj) is dict)
    if inspect:
        host, cfg = obj["HostConfig"], obj["Config"]
        require(type(host) is dict and type(cfg) is dict)
        uid = cfg.get("User")
        priv, ro = flag(host,"Privileged",False),flag(host,"ReadonlyRootfs",True,R)
        add, drop, opts = [strings(host.get(k)) for k in ("CapAdd","CapDrop","SecurityOpt")]
        modes = [host.get(k) for k in ("NetworkMode","PidMode","IpcMode")]
        mounts = obj.get("Mounts")
    else:
        require(not any(k in obj for k in ("extends","provider")))
        uid = obj.get("user")
        priv, ro = flag(obj,"privileged",False),flag(obj,"read_only",True,R)
        add, drop, opts = [strings(obj.get(k)) for k in ("cap_add","cap_drop","security_opt")]
        modes = [obj.get(k) for k in ("network_mode","pid","ipc")]
        mounts = obj.get("volumes")
    require(all(m is None or type(m) is str for m in modes))
    isolated = F if "host" in modes else U if None in modes else R if any(
        m and m not in ("default","bridge","none","private") for m in modes) else P
    caps = R if add else P if "ALL" in [v.upper() for v in drop] else U
    settings = [s.replace(":", "=") for s in opts]
    nnp = R if any(s in ("no-new-privileges=false","seccomp=unconfined","apparmor=unconfined") for s in settings) else P if any(
        v in ("no-new-privileges","no-new-privileges=true") for v in settings) else U
    state = U if mounts is None else P
    if mounts is not None:
        require(type(mounts) is list)
        for mount in mounts:
            require(type(mount) is dict)
            kind = mount.get("Type" if inspect else "type")
            paths = [mount.get(k,"") for k in (("Source","Destination") if inspect else ("source","target"))]
            require(all(isinstance(v,str) for v in paths))
            if any("docker.sock" in v.lower() or "docker_engine" in v.lower() for v in paths):
                state=F
                break
            if kind not in ("volume","tmpfs"):
                state=R
    return dict(user=user(uid), privileged=priv, readonly=ro, caps=caps,
                escalation=nnp, isolation=isolated, mounts=state)


def review(kind, path, lang):
    raw = read_bytes(path,8*1024*1024).decode("utf-8-sig")
    if kind=="dockerfile":
        groups = [dockerfile(raw)]
    else:
        data = json.loads(raw,object_pairs_hook=unique,parse_constant=invalid)
        if kind=="compose":
            services = data["services"]
            require("include" not in data and type(services) is dict and 0<len(services)<=256)
            groups = [containers(obj,False) for obj in services.values()]
        elif kind=="inspect":
            require(type(data) is list and 0<len(data)<=256)
            groups = [containers(obj,True) for obj in data]
        else:
            groups = [cloud(kind,data)]
    rows = [dict(target=i,rule=k,status=v,action=LABELS[k][lang=="ko"])
            for i,group in enumerate(groups,1) for k,v in group.items()]
    counts = Counter(r["status"] for r in rows)
    decision = "HOLD" if counts[F] else "INCOMPLETE" if counts[R]+counts[U] else "SNAPSHOT_MATCH"
    return dict(version=VERSION,scope=kind,decision=decision,counts=dict(counts),checks=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind",choices=("dockerfile","compose","inspect","aws","azure","gcs"))
    parser.add_argument("file",type=Path)
    parser.add_argument("--json",action="store_true")
    parser.add_argument("--lang",choices=("en","ko"),default="en")
    args = parser.parse_args()
    try:
        result = review(args.kind,args.file,args.lang)
    except (ValueError,OSError,KeyError,TypeError,RecursionError,OverflowError):
        print("Invalid or unsupported snapshot / 지원하지 않는 형식 또는 입력 오류",file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result,ensure_ascii=False,indent=2))
    else:
        print("# ShieldSafe v"+VERSION+" · "+args.kind+" · "+result["decision"])
        print("\n로컬 자료 기준 · 실제 접근은 미검증" if args.lang=="ko" else "\nLocal snapshot only · effective access unverified")
        for row in result["checks"]:
            print("- #{target} · {rule} · {status} · {action}".format(**row))
    return {"HOLD":1,"INCOMPLETE":3,"SNAPSHOT_MATCH":0}[result["decision"]]


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    sys.exit(main())
