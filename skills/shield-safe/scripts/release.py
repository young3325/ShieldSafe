"""Bind both distribution ZIP files and their SBOM to a separately pinned publisher key."""
import argparse
import base64
import re
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from findings import VERSION, require, read
from integrity import read_bytes, verify_signed_json

PREFIX = "ShieldSafe-v" + VERSION
NAMESPACE = "shieldsafe-release-v1"


def manifest(folder):
    artifacts = {}
    for suffix in ("-source.zip", "-skill.zip", ".cdx.json"):
        name = PREFIX + suffix
        raw = read_bytes(folder / name, 64 * 1024 * 1024)
        artifacts[name] = dict(size=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    return dict(schema="shieldsafe-release-2", version=VERSION, artifacts=artifacts)


def fingerprint(public):
    fields = public.strip().split()
    require(len(fields) >= 2 and fields[0] == "ssh-ed25519")
    digest = hashlib.sha256(base64.b64decode(fields[1], validate=True)).digest()
    return "SHA256:" + base64.b64encode(digest).decode("ascii").rstrip("=")


def verify(folder, public_key, trust):
    public = read_bytes(public_key, 4096).decode("utf8")
    policy = read(trust)
    require(type(policy) is dict and set(policy) == {"version", "active", "revoked"})
    require(policy["version"] == VERSION and type(policy["revoked"]) is list)
    require(all(type(f) is str and re.fullmatch(r"SHA256:[A-Za-z0-9+/]{43}", f)
                for f in [policy["active"], *policy["revoked"]]))
    require(fingerprint(public) == policy["active"] and policy["active"] not in policy["revoked"])
    signed = verify_signed_json(folder / (PREFIX + ".json"), public, NAMESPACE)
    require(json.dumps(signed, sort_keys=True) == json.dumps(manifest(folder), sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["manifest", "verify"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--public-key", type=Path)
    parser.add_argument("--trust", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "manifest":
            require(args.public_key is None and args.trust is None)
            print(json.dumps(manifest(args.folder), sort_keys=True, indent=2))
        else:
            require(args.public_key is not None and args.trust is not None)
            verify(args.folder, args.public_key, args.trust)
            print("Signature, ZIPs and SBOM verified against local trust policy.")
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
        print("Release check failed. Do not install.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
