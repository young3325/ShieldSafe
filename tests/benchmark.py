"""Offline comparison with the nine public Hadolint DL3002 test scenarios.
See VALIDATION.md. Scenarios are reconstructed from the behavior of the rule.
No Docker build, downloaded code, or model is run.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("--scripts",type=Path,default=Path(__file__).resolve().parents[1]/"skills/shield-safe/scripts",
                    help="Trusted ShieldSafe source directory only")
args = parser.parse_args()
sys.path.insert(0,str(args.scripts.resolve()))
import infra

# Upstream test labels, in their published order. No 'unknown' is treated as a hit.
CASES = [
    ("root",True, "USER root"),
    ("name",False, "USER worker"),
    ("zero",True, "USER 0"),
    ("root-group",True,"USER root:root"),
    ("zero-group",True,"USER 0:0"),
    ("switch",False,"USER root\nRUN true\nUSER worker"),
    ("inherits",True,"USER root\nRUN true\nFROM build\nRUN true"),
    ("earlier-root",True,"USER root\nRUN true\nFROM scratch\nUSER worker\nRUN true"),
    ("earlier-switch",False,"USER root\nRUN true\nUSER worker\nFROM scratch\nRUN true"),
]
counts = Counter()
results = {}
with tempfile.TemporaryDirectory() as tmp:
    paths = []
    for name, label, commands in CASES:
        file = Path(tmp).resolve()/name
        file.write_text("FROM example.invalid/demo:1 AS build\n"+commands+"\n", encoding="ascii")
        paths.append(file)
        rows = infra.review("dockerfile",file,"en")["checks"]
        status = next(r["status"] for r in rows if r["rule"]=="user")
        outcome = (("TP" if label else "FP") if status=="FAIL" else
                   ("FN" if label else "TN") if status=="PASS" else
                   ("deferred_positive" if label else "deferred_negative"))
        counts[outcome]+=1
        results[name]=status
    times=[]
    for _ in range(25):
        start=time.perf_counter()
        for file in paths:
            infra.review("dockerfile",file,"en")
        times.append((time.perf_counter()-start)*1000)
print(json.dumps(dict(version=infra.VERSION,results=results,counts=counts,
                      median_batch_ms=round(statistics.median(times),3)),indent=2))
