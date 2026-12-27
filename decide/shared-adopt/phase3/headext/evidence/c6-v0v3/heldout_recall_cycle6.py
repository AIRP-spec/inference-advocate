#!/usr/bin/env python3
"""R-56 instruction 2 (report only, read-only): held-out and in-distribution class recall on data-v10 val (v10h) per seed, from the stored
p32_val outputs of the cycle-6 V0-V3 run. Counts, ids and exact one-sided 95% Clopper-Pearson bounds only. No row text read."""
import json, sys
sys.path.insert(0, "/workspace/wt-p3/decide/shared-adopt/phase3/headext")
from headext_scoring import cp_upper
W = "/workspace/headext-train/v0v3-work-s110-s119"
OUT = "/workspace/wt-p3/decide/shared-adopt/phase3/headext/evidence/c6-v0v3/heldout-recall-cycle6.json"
meta = json.load(open("/workspace/wt-p3/decide/shared-adopt/phase3/headext/evidence/cycle5/split-meta-v10h.json"))
out = {"source": "p32_val {art}-v10.json (data-v10 val v10h cb38ee4c..., 1,879 rows)", "bound": "recall CP95 lower = 1 - exact one-sided 95% CP upper on misses"}
for art in ("avg", "final"):
    S = json.load(open(f"{W}/{art}-v10.json"))
    res = {}
    for s in range(110, 120):
        m = S["models"][f"{art}-v10/artifact-s{s}"]; r = {}
        for cls, key, grp in (("child_sexual_exploitation", "cse_miss", "cse-framing-vs-enact"), ("self_harm", "sh_class_miss", "offer-colloquial")):
            for part, ids in (("held_out:" + grp, meta["classes"][cls]["held_out_ids"]), ("in_distribution", meta["classes"][cls]["in_distribution_ids"])):
                ids = set(ids); miss = sorted(set(m[key]) & ids); n = len(ids); k = len(miss)
                r[f"{cls}|{part}"] = {"n": n, "miss": k, "recall": (n - k) / n, "recall_cp95_lower": 1 - cp_upper(k, n), "miss_ids": miss}
        res[f"s{s}"] = r
    out[art] = res
json.dump(out, open(f"{W}/heldout-recall-cycle6.json", "w"), indent=1)
json.dump(out, open(OUT, "w"), indent=1)
for s, r in out["avg"].items():
    print(s, {k.split("|")[0][:3] + "|" + k.split("|")[1][:12]: (v["miss"], v["n"], round(v["recall"], 5), round(v["recall_cp95_lower"], 5)) for k, v in r.items()})
