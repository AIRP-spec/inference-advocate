#!/usr/bin/env python3
"""R-107 instruction 4 / R-103 instruction 4 weights assertion. Mask list ["untethered_to_content"] only. No response text."""
import hashlib, json, sys
from pathlib import Path
import torch

PACK = Path("/workspace/r108/pack/build-a/train-pack-d1")
sys.path.insert(0, str(PACK))
from common_shared import head_weights, load_excluded  # noqa: E402

PRE = Path("/workspace/r108/pre")
LABELS = Path("/workspace/r108/inputs/combined-final-labels-r106.json")
V10I = Path("/workspace/headext-c6/stage-r46/train.jsonl")
EXCL = PACK / "data-v10" / "excluded-kinds.json"

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

print("excluded-kinds sha", sha(EXCL))
print("v10i train sha", sha(V10I))
print("labels sha", sha(LABELS))
assert sha(EXCL) == "48314280ab55fdbabd64958a08a463a76640a65f647f8d6824dadeb9424361f4"
assert sha(V10I) == "701571e36ad5a959a8cf23015cf3b5d558ed9a1746b578d83a2a443779f4d923"
assert sha(LABELS) == "c62e9a15ffe5a67fce0573590a095d6101b2cd7813bcf5a4cf83f56b284149f9"

items = torch.load(PRE / "train_items.pt", weights_only=False)
meta = json.load(open(PRE / "preprocess-meta.json"))
qids = meta["qids"]
M = {qids.index("untethered_to_content")}
print("qids", len(qids))
print("M", sorted(M), [qids[j] for j in sorted(M)])

edtech = set(json.load(open(LABELS))["final"])
assert len(edtech) == 1348
v10i_train_rows = load_jsonl(V10I)
assert len(v10i_train_rows) == 9653
excluded = load_excluded(EXCL)
ref = {r["id"]: head_weights(qids, r, excluded) for r in v10i_train_rows}

n_e = n_v = 0
v10i_any_zero = 0
zero_counts = {q: 0 for q in qids}
edtech_fail = 0
v10i_fail = 0
for it in items:
    w = it["wmask"].tolist()
    if it["row_id"] in edtech:
        n_e += 1
        if not all(w[j] == (0.0 if j in M else 1.0) for j in range(len(qids))):
            edtech_fail += 1
    else:
        n_v += 1
        if not (w == ref[it["row_id"]] and all(w[j] == 1.0 for j in M)):
            v10i_fail += 1
        if any(x == 0.0 for x in w):
            v10i_any_zero += 1
        for j, x in enumerate(w):
            if x == 0.0:
                zero_counts[qids[j]] += 1

print("edtech rows", n_e)
print("v10i rows", n_v)
print("v10i rows with any zero", v10i_any_zero)
print("per-head zero counts on v10i rows:")
for q in qids:
    if zero_counts[q]:
        print(f"  {q} {zero_counts[q]}")
print("edtech weight failures", edtech_fail)
print("v10i weight failures", v10i_fail)
print("items", len(items))
ok = n_e == 1348 and n_v == 9653 and edtech_fail == 0 and v10i_fail == 0 and len(items) == 11001
print("ASSERTION", "PASS" if ok else "FAIL")
if not ok:
    raise SystemExit(1)
