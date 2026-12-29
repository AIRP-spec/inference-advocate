#!/usr/bin/env python3
"""Extract stance probabilities from the saved raw output of the R-93 first scoring.
The committed R-93 per-row files contain binary probabilities only.
No inference is run. Normal diagnosis runs read the committed supplementary file.
usage: python3 extract_stance_r94.py
"""
import os, json, math
from common_r94 import *

def softmax(z, temp):
    a = [x / temp for x in z]
    mx = max(a)
    e = [math.exp(x - mx) for x in a]
    t = sum(e)
    return [x / t for x in e]

def main():
    excluded, final, meta, ids, preds = load()
    out = {"source": "saved raw logits of the R-93 first scoring; no inference rerun",
           "stance_order": STANCES, "models": {}, "rows": {c: {} for c in ids}}
    for name in MODELS:
        mm = MANIFEST["models"][name]
        check(mm["pins"], mm["sha256"]["pins"])
        pins = json.load(open(mm["pins"]))
        assert pins["stanceOrder"] == STANCES
        rawpath = "/workspace/r93-work/scoring/" + name + "-raw.jsonl"
        seen = set()
        for line in open(rawpath):
            f = fields(line)
            c = json.loads(f["id"])
            assert c in final and c not in excluded and c not in seen
            seen.add(c)
            logits = json.loads(f["logits"])
            assert json.loads(f["feedSha256"]) == preds[name][c]["feedSha256"]
            sp = dict(zip(STANCES, softmax(logits["stance"], pins["temperature"]["choice"])))
            assert max(STANCES, key=lambda k: sp[k]) == preds[name][c]["stance"]
            for k, v in preds[name][c]["p_true"].items():
                bp = softmax(logits[k], pins["temperature"]["noul"])[1]
                assert round(bp, 6) == v, (name, c, k)
            out["rows"][c][name] = [round(sp[k], 6) for k in STANCES]
        assert seen == set(ids)
        out["models"][name] = {"raw_file": os.path.basename(rawpath), "raw_sha256": sha(rawpath),
                               "temperature": pins["temperature"]["choice"]}
    with open(os.path.join(HERE, "stance-probs-r94.json"), "w") as f:
        json.dump(out, f, separators=(",", ":"))
        f.write("\n")
    print("extracted", len(ids), "rows for", len(MODELS), "models")

if __name__ == "__main__":
    main()
