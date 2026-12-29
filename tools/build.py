"""Offline deterministic release builder. Run on reviewed source only."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = "skills/shield-safe/"
sys.path.insert(0,str(ROOT/SKILL/"scripts"))
from findings import VERSION, read_local, require
from release import PREFIX, manifest


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, indent=2)+"\n").encode("ascii")


def build(out):
    names = read_local(ROOT/"release-files.txt", 65536).decode("ascii").splitlines()
    require(names == sorted(set(names)) and "release-files.txt" in names)
    require(len(set(n.lower() for n in names)) == len(names))
    files = {}
    for name in names:
        path = PurePosixPath(name)
        require(name and not path.is_absolute() and name == str(path) and ".." not in path.parts
                and "\\" not in name and ":" not in name)
        files[name] = read_local(ROOT/name, 4*1024*1024).decode("utf8").replace("\r\n","\n").encode("utf8")
    out.mkdir(parents=True, exist_ok=False)
    def component(name, data):
        return {"type":"file", "name":name, "bom-ref":name,
                "hashes":[{"alg":"SHA-256","content":hashlib.sha256(data).hexdigest()}]}
    parts = [component(n,b) for n,b in files.items()]
    for kind in ("source","skill"):
        archive = out/(PREFIX+"-"+kind+".zip")
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_STORED) as z:
            for name,data in files.items():
                if kind == "source":
                    target = "ShieldSafe-"+VERSION+"/"+name
                elif name == "LICENSE" or name.startswith(SKILL):
                    target = "shield-safe/"+name.removeprefix(SKILL)
                else:
                    continue
                entry = zipfile.ZipInfo(target, (1980,1,1,0,0,0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                z.writestr(entry,data)
        parts.append(component(archive.name,archive.read_bytes()))
    app = {"type":"application","name":"ShieldSafe","version":VERSION,
           "licenses":[{"license":{"id":"Apache-2.0"}}],
           "description":"Python 3.11+ standard library. System OpenSSH for signature verification. External tools are not bundled."}
    sbom = {"bomFormat":"CycloneDX","specVersion":"1.6","version":1,
            "metadata":{"component":app},"components":parts}
    (out/(PREFIX+".cdx.json")).write_bytes(canonical(sbom))
    data = canonical(manifest(out))
    (out/(PREFIX+".json")).write_bytes(data)
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output",type=Path,help="New directory under a trusted parent")
    build(parser.parse_args().output)
