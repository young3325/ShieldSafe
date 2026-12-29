"""Score a reviewed, local JSON set without loading external code or printing samples."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/shield-safe/scripts"))
from findings import read_local, unique, require
import infra


def evaluate(path):
    raw = read_local(path, 1024*1024)
    cases = json.loads(raw, object_pairs_hook=unique)
    require(type(cases) is list and 0 < len(cases) <= 1000)
    counts, seen = Counter(), set()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp).resolve()/"snapshot.json"
        for row in cases:
            require(type(row) is list and len(row) == 4)
            kind, rule, expected, data = row
            require(kind in ("aws","azure","gcs") and expected in (infra.P,infra.F,infra.R,infra.U))
            item = json.dumps([kind, rule, data], sort_keys=True, allow_nan=False)
            require(item not in seen)
            seen.add(item)
            p.write_text(json.dumps(data),encoding="ascii")
            checks = infra.review(kind,p,"en")["checks"]
            status = next(x["status"] for x in checks if x["rule"] == rule)
            counts[expected+" -> "+status] += 1
    return dict(version=infra.VERSION, sha256=hashlib.sha256(raw).hexdigest(),
                cases=len(cases), matrix=dict(counts))


if __name__ == "__main__":
    try:
        result = evaluate(Path(sys.argv[1]))
    except (OSError,ValueError,IndexError,KeyError,TypeError,StopIteration,RecursionError,OverflowError):
        sys.exit("Invalid evaluation set")
    print(json.dumps(result,indent=2))
    sys.exit(int(any(a!=b for a,b in (r.split(" -> ") for r in result["matrix"]))))
