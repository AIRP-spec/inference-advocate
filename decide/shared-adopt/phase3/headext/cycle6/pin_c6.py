#!/usr/bin/env python3
"""Re-pin files in HEADEXT-PINS.json for a cycle-6 step (adds new keys, refreshes changed ones, appends a record note).
  python3 cycle6/pin_c6.py --note "..." FILE [FILE ...]      (paths relative to headext/)"""
import argparse, hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--note", required=True); ap.add_argument("files", nargs="+")
a = ap.parse_args()
p = HERE / "HEADEXT-PINS.json"
d = json.loads(p.read_text())
ch = {}
for f in a.files:
    s = hashlib.sha256((HERE / f).read_bytes()).hexdigest()
    if d["files"].get(f) != s:
        ch[f] = (d["files"].get(f), s); d["files"][f] = s
d["record"] = d["record"] + "; " + a.note
p.write_text(json.dumps(d, indent=2) + "\n")
print(json.dumps({"changed": {k: [o[:12] if o else None, n[:12]] for k, (o, n) in ch.items()}, "n_files": len(d["files"])}))
