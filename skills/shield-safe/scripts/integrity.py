"""Verify SSH-signed ShieldSafe ledgers and alert on recurring findings."""
import argparse
import base64
import json
from pathlib import Path
import re
import os
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from findings import read_local, LIMIT, invalid, number, replay, require, unique

NAMESPACE = "shieldsafe-ledger-v1"


def read_bytes(path, limit):
    data = read_local(path, limit)
    require(data)
    return data


def verify_signed_json(path, public, namespace):
    raw = read_bytes(path, LIMIT)
    signature = read_bytes(Path(str(path)+".sig"), 4096)
    fields = public.strip().split()
    require(len(fields) >= 2 and fields[0] == "ssh-ed25519")
    key = fields[1]
    require(re.fullmatch(r"[A-Za-z0-9+/]{68}", key) and len(base64.b64decode(key, validate=True)) == 51)
    if os.name == "nt":
        import ctypes
        buf = ctypes.create_unicode_buffer(32768)
        require(0 < ctypes.windll.kernel32.GetSystemDirectoryW(buf,len(buf)) < len(buf))
        exe = Path(buf.value)/"OpenSSH"/"ssh-keygen.exe"
    else:
        exe = Path("/usr/bin/ssh-keygen")
    require(exe.is_absolute() and exe.is_file())
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/"allowed").write_text(f"shieldsafe ssh-ed25519 {key}\n", encoding="ascii")
        (folder/"sig").write_bytes(signature)
        proc = subprocess.run([exe, "-Y", "verify", "-f", "allowed", "-I", "shieldsafe",
                               "-n", namespace, "-s", "sig"], cwd=folder, input=raw,
                              capture_output=True, timeout=15,
                              env={k:v for k,v in os.environ.items() if k.upper() in
                                   ("SYSTEMROOT","PROGRAMDATA")})
        require(proc.returncode == 0)
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_constant=invalid)


def verify(path, public, project):
    doc = verify_signed_json(path, public, NAMESPACE)
    require(doc["schema"] == "shieldsafe-ledger-1" and number(doc["project"]) == number(project))
    require(type(doc["runs"]) is list and doc["runs"])
    rows, runs = replay(doc["runs"])
    require(number(doc["release"]) == runs[-1]["release"])
    return rows, runs


def check(args):
    public = read_bytes(args.public_key, 4096).decode("utf8")
    rows, runs = verify(args.ledger, public, args.project)
    if args.previous:
        _, prior = verify(args.previous, public, args.project)
        require(len(runs) == len(prior)+1 and runs[:-1] == prior)
    elif args.initial:
        require(len(runs) == 1)
    reopened = sum(r["state"] == "REOPENED" for r in rows)
    returned = sum(r["state"] == "RETURNED" for r in rows)
    incomplete = len(runs[-1]["sources"]) < 2 or any(
        r["state"] in ("ABSENT", "UNVERIFIED") for r in rows)
    print(f"Verified P{args.project} R{runs[-1]['release']} | "
          f"REOPENED={reopened} RETURNED={returned} CURRENT={len(runs[-1]['seen'])}")
    if reopened or returned:
        print(f"::error title=ShieldSafe recurrence::REOPENED={reopened}, RETURNED={returned}")
        return 4
    if incomplete:
        print("::warning title=ShieldSafe::Incomplete scanner coverage or pending remediation")
        return 3
    if runs[-1]["seen"]:
        print("::warning title=ShieldSafe::Current alerts require review")
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--project", type=int, required=True)
    parser.add_argument("--public-key", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--previous", type=Path)
    mode.add_argument("--initial", action="store_true")
    args = parser.parse_args()
    try:
        return check(args)
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, OSError,
            subprocess.SubprocessError, RecursionError, OverflowError):
        print("::error title=ShieldSafe integrity::Signature, project or ledger history validation failed")
        return 2


if __name__ == "__main__":
    sys.exit(main())
