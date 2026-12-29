"""Offline publisher checks. Never reads a private key or uploads files."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import ROOT, SKILL, VERSION, PREFIX, build, read_local, require
from release import verify


def versions():
    scripts = ROOT / SKILL / "scripts"
    for name in ("agents", "audit", "config", "findings", "hosted", "infra", "provenance", "review"):
        source = read_local(scripts / (name + ".py"), 4 * 1024 * 1024).decode()
        require(re.findall(r'^VERSION = "([^"]+)"\r?$', source, re.M) == [VERSION])
    require(f"# ShieldSafe {VERSION}" in read_local(ROOT / SKILL / "SKILL.md", 65536).decode().splitlines())


def check(folder, *, stable=False, public=None, trust=None):
    versions()
    if stable:
        require(VERSION == "1.0.0" and public is not None and trust is not None)
    else:
        require(public is None and trust is None)
    with tempfile.TemporaryDirectory() as tmp:
        rebuilt = Path(tmp).resolve() / "rebuilt"
        build(rebuilt)
        names = {p.name for p in rebuilt.iterdir()}
        expected = names | ({PREFIX + ".json.sig"} if stable else set())
        require({p.name for p in folder.iterdir()} == expected)
        for name in names:
            require(read_local(folder / name, 64 * 1024 * 1024) == (rebuilt / name).read_bytes())
    if stable:
        verify(folder, public, trust)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["rehearse", "stable"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--public-key", type=Path)
    parser.add_argument("--trust", type=Path)
    args = parser.parse_args()
    try:
        check(args.folder, stable=args.mode == "stable", public=args.public_key, trust=args.trust)
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
        print("Release check failed. Check version, exact files, build and trust policy. Stop.", file=sys.stderr)
        return 2
    print("Rehearsal only. No signature checked." if args.mode == "rehearse"
          else "v1.0.0 rebuild and signature match the supplied policy. Human review required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
