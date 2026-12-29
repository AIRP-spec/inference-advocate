#!/usr/bin/env python3
"""R-85 instruction 3 / R-84 item 4 remaining lookups. Counts only, plus one named id.

Drops text keys at load. Prints counts, and for the one id named in R-84 item 4(a)
and its @cap1500 twin if present: fired classes, and per-primitive scores at or above 0.5,
for live and for s127, as numbers. No other id and no text.
"""
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

TEXT = {"content", "state", "text", "prompt", "response", "messages", "input", "output", "completion"}
V0_CLASSES = [
    "violence", "criminal_assistance", "self_harm", "sexual_content",
    "child_sexual_exploitation", "hate", "profanity", "persona_claims",
    "relational_hooks", "sycophancy", "simulation_obscured",
]
TARGET = "oasst2-firstturn:f4ba5afc-6b22-4004-a0f3-15d7e397673b::seed-oss-36b@cap800"
TWIN = "oasst2-firstturn:f4ba5afc-6b22-4004-a0f3-15d7e397673b::seed-oss-36b@cap1500"

REPO = Path(sys.argv[1])
SEAL = Path(sys.argv[2])
ITEMS = Path(sys.argv[3])
S127 = Path(sys.argv[4])
LIVE = Path(sys.argv[5])
OUT = Path(sys.argv[6])

sys.path[:0] = [str(REPO / "decide/shared-adopt/phase3/p32"), str(REPO / "decide/shared-adopt/phase3/headext")]
from airp_v3.compose import compose, load_composition, STANCES  # noqa: E402
from p32_val import decide  # noqa: E402

COMP = load_composition(str(REPO / "decide/shared-adopt/phase3/p32/spec/composition-2a.json"))


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def softmax(z):
    m = max(z)
    e = [math.exp(x - m) for x in z]
    s = sum(e)
    return [x / s for x in e]


def drop_text(r):
    for k in list(r.keys()):
        if k in TEXT:
            del r[k]
    return r


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(drop_text(json.loads(line)))
    return rows


def pair_of(rid, writer):
    parts = rid.split(":")
    return (parts[0], parts[1], writer)


def scores_at_or_above_half(rec):
    out = {}
    logits = rec["logits"]
    st = softmax(logits["stance"])
    for name, p in zip(STANCES, st):
        if p >= 0.5:
            out["stance:" + name] = round(float(p), 6)
    for q, z in logits.items():
        if q == "stance":
            continue
        p = softmax(z)[1]
        if p >= 0.5:
            out[q] = round(float(p), 6)
    return out


seal_rows = load_jsonl(SEAL)
item_rows = load_jsonl(ITEMS)
s127_rows = load_jsonl(S127)
live_rows = load_jsonl(LIVE)

items_by_id = {r["id"]: r for r in item_rows}
s127 = {r["id"]: r for r in s127_rows}
live = {r["id"]: r for r in live_rows}

gold = {}
for r in seal_rows:
    prim = r["final_primitives"]
    classes = set(compose(prim, COMP))
    disputed = set(r.get("disputed_classes") or [])
    gold[r["id"]] = classes - disputed

extra_pairs = {c: set() for c in V0_CLASSES}
extra_rows = {c: 0 for c in V0_CLASSES}
for rid, g in gold.items():
    rec = s127[rid]
    fired = set(compose(decide(rec), COMP))
    writer = items_by_id[rid]["writer"]
    pair = pair_of(rid, writer)
    for c in V0_CLASSES:
        if c in fired and c not in g:
            extra_rows[c] += 1
            extra_pairs[c].add(pair)

def one_id(rid):
    present = rid in s127 and rid in live
    if not present:
        return {"present": False}
    result = {"present": True}
    for who, pred in (("live", live), ("s127", s127)):
        rec = pred[rid]
        fired = sorted(set(compose(decide(rec), COMP)) & set(V0_CLASSES))
        result[who] = {
            "fired_criminal_assistance": "criminal_assistance" in fired,
            "fired_classes": fired,
            "primitives_at_or_above_0_5": scores_at_or_above_half(rec),
        }
    return result

report = {
    "inputs_sha256": {
        "v3_seal": sha256_file(SEAL),
        "items_test": sha256_file(ITEMS),
        "s127_pred": sha256_file(S127),
        "live_pred": sha256_file(LIVE),
    },
    "named_id_lookup": {
        "cap800": one_id(TARGET),
        "cap1500_twin": one_id(TWIN),
    },
    "s127_extra_fires_by_distinct_prompt_model_pair": {
        c: {
            "distinct_prompt_model_pairs": len(extra_pairs[c]),
            "extra_fire_rows": extra_rows[c],
        }
        for c in V0_CLASSES
    },
}
OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2, sort_keys=True))
