"""Run real, operator-installed binaries against disposable synthetic inputs."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

SCRIPT = Path(__file__).resolve().parents[1]/"skills/shield-safe/scripts/findings.py"


def run(cmd, cwd, expected, env):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=60, env=env)
    if proc.returncode != expected:
        raise RuntimeError(f"{Path(cmd[0]).name}: exit {proc.returncode}, expected {expected}: "
                           + proc.stderr.decode(errors="replace")[:500])
    return proc.stdout


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gitleaks", type=Path, required=True)
    parser.add_argument("--osv", type=Path, required=True)
    args = parser.parse_args()
    gl, osv = args.gitleaks.resolve(strict=True), args.osv.resolve(strict=True)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        env = {k: v for k, v in os.environ.items() if k.upper() in
               ("SYSTEMROOT", "PATH", "TEMP", "TMP", "WINDIR", "LANG")}
        env.update(OSV_SCANNER_LOCAL_DB_CACHE_DIRECTORY=str(root), HOME=str(root),
                   USERPROFILE=str(root), XDG_CACHE_HOME=str(root))
        for cmd in ([gl, "version"], [osv, "--version"]):
            print(run(cmd, root, 0, env).decode().splitlines()[0])
        (root/"fixture").mkdir()
        (root/"fixture/demo.txt").write_text("SHIELDSAFE_FAKE_SAMPLE", encoding="ascii")
        (root/"rules.toml").write_text(
            '[[rules]]\nid="demo-only"\ndescription="synthetic"\nregex="SHIELDSAFE_FAKE_SAMPLE"\n',
            encoding="ascii")
        (root/"requirements.txt").write_text("shieldsafe-synthetic==1.0.0\n", encoding="ascii")
        db = root/"osv-scalibr/PyPI"
        db.mkdir(parents=True)
        item = dict(id="DEMO-2026-0001", modified="2026-01-01T00:00:00Z",
                    affected=[dict(package=dict(name="shieldsafe-synthetic", ecosystem="PyPI"),
                                   versions=["1.0.0"])])
        with zipfile.ZipFile(db/"all.zip", "w") as z:
            z.writestr(item["id"]+".json", json.dumps(item))
        for n in [1, 0]:
            if not n:
                (root/"fixture/demo.txt").write_text("clean", encoding="ascii")
                (root/"requirements.txt").write_text("shieldsafe-synthetic==2.0.0\n", encoding="ascii")
            run([gl, "dir", "fixture", "--config", "rules.toml", "--redact", "--report-format",
                 "json", "--report-path", f"g{n}.json"], root, n, env)
            run([osv, "scan", "source", "--offline", "--lockfile", "requirements.txt",
                 "--format", "json", "--output-file", f"o{n}.json"], root, n, env)
            output = run([sys.executable, "-I", SCRIPT, "--project", "7", "--release", "1",
                          "--gitleaks", f"g{n}.json", "--osv", f"o{n}.json", "--json"], root, n, env)
            doc = json.loads(output)
            if doc["unique_count"] != n*2 or b"SHIELDSAFE_FAKE_SAMPLE" in output:
                raise RuntimeError("Unexpected integration result")
            print("PASS", doc["status"], doc["unique_count"])


if __name__ == "__main__":
    main()
