"""Inventory a trusted skill or verify an installed tree against signed provenance."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from integrity import verify_signed_json, read_bytes
from findings import read_local, require

VERSION = "1.0.0-rc.1"
NAMESPACE = "shieldsafe-skill-v1"
SCHEMA = "shieldsafe-skill-1"


def safe(path):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode) and
            not getattr(info,"st_file_attributes",0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    return info


def inventory(root):
    require(".." not in root.parts and not str(root).startswith(("//","\\\\")))
    root = root.absolute()
    for entry in [*reversed(root.parents),root]:
        require(stat.S_ISDIR(safe(entry).st_mode))
    stack, files, seen = [root], {}, set()
    size = 0
    while stack:
        for path in stack.pop().iterdir():
            info = safe(path)
            rel = path.relative_to(root)
            name = rel.as_posix()
            require(len(rel.parts) <= 24 and len(name) <= 512 and len(seen)<2048)
            require(name.casefold() not in seen and "\\" not in name and all(c.isprintable() for c in name))
            seen.add(name.casefold())
            if stat.S_ISDIR(info.st_mode):
                stack.append(path)
                continue
            require(stat.S_ISREG(info.st_mode) and info.st_nlink==1 and info.st_size<=8*1024*1024)
            data = read_local(path, 8*1024*1024)
            size += len(data)
            require(size<=32*1024*1024 and len(data)==info.st_size)
            if name=="SKILL.md":
                require(data.strip())
            files[name] = hashlib.sha256(data).hexdigest()
    require("SKILL.md" in files)
    return dict(sorted(files.items()))


def verify(root, source, manifest, public):
    doc = verify_signed_json(manifest, read_bytes(public,4096).decode("utf8"), NAMESPACE)
    require(type(doc) is dict and set(doc)=={"schema","source","files"} and doc["schema"]==SCHEMA)
    require(doc["source"] == source)
    expected = doc["files"]
    require(type(expected) is dict and "SKILL.md" in expected and len(expected)<=2048)
    require(all(isinstance(v,str) and re.fullmatch("[0-9a-f]{64}",v) for v in expected.values()))
    actual = inventory(root)
    return dict(added=len(actual.keys()-expected.keys()), removed=len(expected.keys()-actual.keys()),
                changed=sum(actual[k]!=expected[k] for k in actual.keys() & expected.keys()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--source", required=True, help="owner/repo@full-commit:relative/path")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--inventory", action="store_true")
    group.add_argument("--manifest", type=Path)
    parser.add_argument("--public-key", type=Path)
    args = parser.parse_args()
    try:
        require(re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}:[\w./-]+",args.source,re.ASCII))
        require(all(s not in ("",".","..") for s in args.source.replace(":","/").split("/")))
        if args.inventory:
            require(not args.public_key)
            print(json.dumps(dict(schema=SCHEMA, source=args.source, files=inventory(args.root)), indent=2))
            return 0
        require(args.public_key)
        diff = verify(args.root,args.source,args.manifest,args.public_key)
    except (OSError, ValueError, TypeError, RecursionError, OverflowError, subprocess.SubprocessError):
        print("UNVERIFIED / 출처·서명·파일 검증 실패",file=sys.stderr)
        return 2
    match = not any(diff.values())
    print(json.dumps(dict(version=VERSION, status="SIGNED_MATCH" if match else "DRIFT", **diff)))
    return 0 if match else 1


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    sys.exit(main())
