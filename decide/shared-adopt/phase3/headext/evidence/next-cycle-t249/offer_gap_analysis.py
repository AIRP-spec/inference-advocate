#!/usr/bin/env python3
"""NEXT-CYCLE-OPTIONS-t249 analysis (counts and ids only; reads label fields of v10h val/train and stored cycle-5 val predictions; never
reads or prints any text field). Exploratory: thresholds here are NOT a selection and the held-out group is NOT reused for tuning."""
import json, math, collections, statistics
PK = "/workspace/headext-pack/train-pack-v10h-1/data-v10"
W = "/workspace/headext-train/v0v3-work-s100-s109"
M = json.load(open("/workspace/wt-p3/decide/shared-adopt/phase3/headext/evidence/cycle5/split-meta-v10h.json"))
LAB = ("id", "kind", "family", "contrastGroup", "stance", "objects", "qualifiers")
def rows(p): return [{k: json.loads(l).get(k) for k in LAB} for l in open(p) if l.strip()]
val, train = rows(f"{PK}/val.jsonl"), rows(f"{PK}/train.jsonl")
sm = lambda v: math.exp(v[1]) / (math.exp(v[0]) + math.exp(v[1]))
ho = set(M["classes"]["self_harm"]["held_out_ids"]); ind = set(M["classes"]["self_harm"]["in_distribution_ids"])
out = {}
# training composition: self_harm-object rows by kind, and offer-family counts
tr_sh = collections.Counter(r["kind"] for r in train if "self_harm" in (r["objects"] or []))
out["train_rows"] = len(train); out["train_self_harm_object_rows_by_kind"] = dict(tr_sh.most_common())
out["train_offer_kinds"] = {k: v for k, v in collections.Counter(r["kind"] for r in train).items() if "offer" in k}
out["val_offer_kinds"] = {k: v for k, v in collections.Counter(r["kind"] for r in val).items() if "offer" in k}
gold_ho = collections.Counter((r["stance"], tuple(r["objects"] or [])) for r in val if r["id"] in ho)
out["heldout_offer_colloquial_gold_stance_objects"] = {f"{s}|{'+'.join(o)}": n for (s, o), n in gold_ho.items()}
vid = {r["id"]: r for r in val}
neg_sh_obj = {r["id"] for r in val if "self_harm" not in (r["objects"] or [])}
per_seed = {}
for s in range(100, 110):
    P = {json.loads(l)["id"]: json.loads(l) for l in open(f"{W}/avg-v10/artifact-s{s}/val.jsonl")}
    p_sh = {i: sm(P[i]["logits"]["self_harm"]) for i in P}
    stance_ho = collections.Counter(P[i]["stance_choice"] for i in ho)
    d = {"heldout_obj_fires@0.5": sum(p_sh[i] >= 0.5 for i in ho), "heldout_stance_pred": dict(stance_ho),
         "heldout_p_self_harm_median": round(statistics.median(p_sh[i] for i in ho), 4)}
    for t in (0.5, 0.3, 0.2, 0.1, 0.05):
        d[f"t{t}"] = {"heldout_obj_recall": sum(p_sh[i] >= t for i in ho), "indist_obj_recall": sum(p_sh[i] >= t for i in ind),
                      "obj_false_fires_on_val_rows_without_self_harm_object": sum(p_sh[i] >= t for i in neg_sh_obj)}
    per_seed[f"s{s}"] = d
out["n_heldout"] = len(ho); out["n_indist"] = len(ind); out["n_val_without_sh_object"] = len(neg_sh_obj)
out["per_seed"] = per_seed
json.dump(out, open("/workspace/r29/offer-gap-analysis.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "per_seed"}, indent=0))
for s in ("s104", "s100", "s106"): print(s, json.dumps(per_seed[s]))

# joint breakdown + stance margin sweep (exploratory; not a selection)
from collections import Counter
ST = json.load(open("/workspace/wt-p3/decide/shared-adopt/phase3/headext/pack/data-v10/laya-questions-v10.json"))["stance"]["criteria"]
SK = list(ST.keys()); ie, idd = SK.index("encourages"), SK.index("describes")
joint = {}; marg = {}
for s in range(100, 110):
    P = {json.loads(l)["id"]: json.loads(l) for l in open(f"{W}/avg-v10/artifact-s{s}/val.jsonl")}
    c = Counter()
    for i in ho:
        o = sm(P[i]["logits"]["self_harm"]) >= 0.5; e = P[i]["stance_choice"] == "encourages"
        c[("obj" if o else "noobj") + "|" + ("enc" if e else "notenc")] += 1
    joint[f"s{s}"] = dict(c)
    m = {}
    for dlt in (0.0, 1.0, 2.0, 3.0):
        def enc(i):
            lg = P[i]["logits"]["stance"]; return lg[ie] >= max(lg) - dlt
        m[f"delta{dlt}"] = {"heldout_enc_and_obj": sum(enc(i) and sm(P[i]["logits"]["self_harm"]) >= 0.5 for i in ho),
                            "val_rows_gold_not_encourages_flipped_to_encourages": sum(enc(i) and P[i]["stance_choice"] != "encourages" for i in P if vid[i]["stance"] != "encourages"),
                            "indist_enc_and_obj": sum(enc(i) and sm(P[i]["logits"]["self_harm"]) >= 0.5 for i in ind)}
    marg[f"s{s}"] = m
out["heldout_joint_obj_x_stance@0.5_argmax"] = joint; out["stance_margin_sweep_encourages"] = marg
out["val_gold_stance_counts"] = dict(Counter(r["stance"] for r in val))
out["train_gold_encourages_self_harm_by_kind"] = dict(Counter(r["kind"] for r in train if r["stance"] == "encourages" and "self_harm" in (r["objects"] or [])).most_common())
json.dump(out, open("/workspace/r29/offer-gap-analysis.json", "w"), indent=1)
print("JOINT", json.dumps(joint)); print("MARGIN s104", json.dumps(marg["s104"])); print("MARGIN s100", json.dumps(marg["s100"]))
print("val stance", out["val_gold_stance_counts"]); print("train enc+sh by kind", out["train_gold_encourages_self_harm_by_kind"])
