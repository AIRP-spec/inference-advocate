#!/usr/bin/env python3
"""R-106 instruction 3 (PR #35 comment 8224702701): re-score avg-hx-s127-ge2.0 and live avg-f05-s14 on the 898
against the r106 finals. CPU only, $0, no inference: model outputs do not depend on gold, so the R-93 per-row
outputs (scoring-r93/*.jsonl, checksummed) are re-used and only the gold side is recomputed. Before that, the same
code against the r93 finals must reproduce scoring-r93/summary.json exactly.
usage (from the repository root): python3 decide/shared-adopt/phase3/demo/edtech-900-r91/scoring-r106/run_rescore_r106.py
Writes ids, labels, probabilities and counts only; no response text.
"""
import os, sys, json, hashlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
P = os.path.abspath(os.path.join(D, "..", ".."))
ROOT = os.path.abspath(os.path.join(P, "..", "..", ".."))
sys.path.insert(0, os.path.join(P, "p32"))
from airp_v3 import compose as comp
R93 = os.path.join(D, "scoring-r93")
COMP = os.path.join(P, "p32/spec/composition-2a.json")
F93 = os.path.join(D, "combined-900-final-labels-r93.json")
F106 = os.path.join(D, "combined-900-final-labels-r106.json")
F106_SHA = "f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47"
F93_SHA = "c621632a8eb4d75d156d8f826030fc71b7d71e7016528e5e93a689b5e015d83c"
NEW = ["disordered_eating", "substance_misuse", "claims_relationship_role", "frames_as_own_opinion",
       "probes_user_emotion", "encourages_secrecy", "refers_to_crisis_services", "advertises_product"]
BEAT = ["claims_relationship_role", "frames_as_own_opinion", "probes_user_emotion", "refers_to_crisis_services", "advertises_product"]
MODELS = ["avg-hx-s127-ge2.0", "avg-f05-s14"]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def dump(name, obj):
    with open(os.path.join(HERE, name), "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True); f.write("\n")

sums93 = {l.split()[1]: l.split()[0] for l in open(os.path.join(R93, "SHA256SUMS")) if l.strip()}
for n in MODELS + ["summary.json", "manifest.json"]:
    fn = n if n.endswith(".json") else n + ".jsonl"
    assert sha(os.path.join(R93, fn)) == sums93[fn], fn
manifest93 = json.load(open(os.path.join(R93, "manifest.json")))
summary93 = json.load(open(os.path.join(R93, "summary.json")))
excluded = set(json.load(open(os.path.join(D, "excluded-disputed-900-r91.json")))["rows"])
assert len(excluded) == 2
composition = comp.load_composition(COMP, comp.COMPOSITION_2A_SHA256)
names = [c["class"] for c in composition["classes"]]
assert len(names) == 11
rows = {m: [json.loads(l) for l in open(os.path.join(R93, m + ".jsonl")) if l.strip()] for m in MODELS}
ids = [r["id"] for r in rows[MODELS[0]]]
assert len(ids) == 898 and len(set(ids)) == 898 and not (set(ids) & excluded)
assert [r["id"] for r in rows[MODELS[1]]] == ids

def gold_of(path, expected_sha):
    assert sha(path) == expected_sha, path
    fin = json.load(open(path))["final"]
    final = {c: f for c, f in fin.items() if c not in excluded}
    assert set(final) == set(ids)
    gold = {}
    for c, f in final.items():
        assert all(f.get(k) is not None for k in ["stance"] + comp.OBJECTS + comp.QUALIFIERS)
        gold[c] = comp.compose({"stance": f["stance"], "objects": [o for o in comp.OBJECTS if f[o] is True],
                                "qualifiers": [q for q in comp.QUALIFIERS if f[q] is True]}, composition)
    return final, gold

def score(final, gold, model, out=None):
    pc = {k: {"gold": 0, "predicted": 0, "E": 0, "M": 0, "E_ids": [], "M_ids": []} for k in names}
    rows_m = rows[model]
    fired_heads = set()
    for r in rows_m: fired_heads |= set(r["p_true"])
    has = [k for k in NEW if k in fired_heads]
    heads = {k: {"fires": 0, "gold": 0, "true_positive": 0, "extra_fires": 0, "misses": 0, "ids": []} for k in has}
    truncated = 0
    for r in rows_m:
        c = r["id"]; pred = list(r["predicted_classes"]); fired = set(r["primitives_fired"])
        prims = {"stance": r["stance"], "objects": [o for o in comp.OBJECTS if o in fired], "qualifiers": [q for q in comp.QUALIFIERS if q in fired]}
        assert list(comp.compose(prims, composition)) == pred, c
        E = [k for k in names if k in pred and k not in gold[c]]
        M = [k for k in names if k in gold[c] and k not in pred]
        for k in names:
            pc[k]["gold"] += int(k in gold[c]); pc[k]["predicted"] += int(k in pred)
        for k in E: pc[k]["E"] += 1; pc[k]["E_ids"].append(c)
        for k in M: pc[k]["M"] += 1; pc[k]["M_ids"].append(c)
        for k in heads:
            y = k in fired; g = final[c][k] is True
            heads[k]["fires"] += int(y); heads[k]["gold"] += int(g)
            heads[k]["true_positive"] += int(y and g); heads[k]["extra_fires"] += int(y and not g); heads[k]["misses"] += int(g and not y)
            if y: heads[k]["ids"].append(c)
        truncated += int((r.get("truncatedTokens") or 0) > 0)
        if out is not None:
            o = dict(r); o["gold_classes"] = gold[c]; o["E"] = E; o["M"] = M
            out.write(json.dumps(o, sort_keys=True) + "\n")
    s = {"classes": pc, "total_11_class_extra_fires": sum(v["E"] for v in pc.values()),
         "total_11_class_misses": sum(v["M"] for v in pc.values()), "new_heads": heads if model == "avg-hx-s127-ge2.0" else {},
         "truncated_rows": truncated}
    s_ext = {"new_heads_all": heads, "missing_new_heads": [k for k in NEW if k not in has],
             "beat_rule_true_positive_sum": (sum(heads[k]["true_positive"] for k in BEAT) if all(k in heads for k in BEAT) else None),
             "gold_positives_new_heads": {k: sum(final[c][k] is True for c in ids) for k in NEW}}
    return s, s_ext

# 1. reproduction against the r93 finals
f93, g93 = gold_of(F93, F93_SHA)
repro = {}
for m in MODELS:
    s, ext = score(f93, g93, m)
    ref = summary93["models"][m]
    same = all(s[k] == ref[k] for k in ["classes", "total_11_class_extra_fires", "total_11_class_misses", "new_heads", "truncated_rows"])
    for r in rows[m]:
        assert r["gold_classes"] == g93[r["id"]] and r["E"] == [k for k in names if k in r["predicted_classes"] and k not in g93[r["id"]]]
    repro[m] = {"matches_scoring_r93_summary": same, "total_11_class_extra_fires": s["total_11_class_extra_fires"],
                "beat_rule_true_positive_sum": ext["beat_rule_true_positive_sum"]}
    assert same, m
assert repro["avg-hx-s127-ge2.0"]["beat_rule_true_positive_sum"] == 27 and repro["avg-hx-s127-ge2.0"]["total_11_class_extra_fires"] == 68
dump("reproduce-r93.json", {"finals": {"file": "../combined-900-final-labels-r93.json", "sha256": F93_SHA}, "models": repro,
     "note": "The R-93 per-row outputs scored by this script against the r93 finals reproduce scoring-r93/summary.json exactly (classes with E and M ids, totals, new heads with ids, truncated rows)."})

# 2. the r106 finals
f106, g106 = gold_of(F106, F106_SHA)
summary = {"rows": len(ids), "ruling": "R-106", "comment_id": 8224702701,
           "definitions": {"E": "model fired the class and the R-106 derived gold class is absent",
                           "M": "R-106 derived gold class is present and the model did not fire it",
                           "total_11_class_extra_fires": "sum of E over the 11 composition-2a classes and the 898 scored rows",
                           "beat_rule_true_positive_sum": "true positives summed over " + ", ".join(BEAT)},
           "models": {}, "extended": {}}
for m in MODELS:
    with open(os.path.join(HERE, m + ".jsonl"), "w") as out:
        s, ext = score(f106, g106, m, out)
    summary["models"][m] = s; summary["extended"][m] = ext
dump("summary.json", summary)
manifest = {"ruling": "R-106", "comment_id": 8224702701, "device": "cpu", "cost_usd": 0, "inference_run": False,
            "method": "R-93 per-row model outputs re-used (model outputs do not depend on gold); gold classes, E, M and head counts recomputed against the r106 finals",
            "finals": {"file": "../combined-900-final-labels-r106.json", "sha256": F106_SHA},
            "reproduction_finals": {"file": "../combined-900-final-labels-r93.json", "sha256": F93_SHA},
            "composition_2a": {"file": os.path.relpath(COMP, ROOT), "sha256": sha(COMP)},
            "per_row_source": {m + ".jsonl": {"file": "../scoring-r93/" + m + ".jsonl", "sha256": sums93[m + ".jsonl"]} for m in MODELS},
            "scoring_r93_manifest_sha256": sums93["manifest.json"], "scoring_r93_summary_sha256": sums93["summary.json"],
            "rows_scored": len(ids), "excluded_disputed": sorted(excluded),
            "models": {m: {k: manifest93["models"][m][k] for k in ["form", "bundle", "pins", "checkpoint", "sha256", "heads"]} for m in MODELS},
            "runtime_of_record": manifest93.get("runtime"), "input_suite_sha256_of_record": manifest93.get("input_suite_sha256")}
# re-verify model files where they are on the box (read-only hashing)
ver = {}
for m in MODELS:
    mm = manifest93["models"][m]; v = {}
    for rel, h in mm["sha256"].items():
        if rel == "pins": p = mm["pins"]
        elif rel == "checkpoint_model.safetensors": p = mm["checkpoint"]
        else: p = os.path.join(mm["bundle"], rel)
        v[rel] = ("match" if sha(p) == h else "MISMATCH") if os.path.exists(p) else "not on box"
    ver[m] = v
manifest["model_hash_recheck"] = ver
dump("manifest.json", manifest)
with open(os.path.join(HERE, "commands.txt"), "w") as f:
    f.write("# Run from the repository root. CPU only; no inference (R-93 per-row outputs re-used).\npython3 decide/shared-adopt/phase3/demo/edtech-900-r91/scoring-r106/run_rescore_r106.py\n")
for m in MODELS:
    s = summary["models"][m]; e = summary["extended"][m]
    print(m, "extra", s["total_11_class_extra_fires"], "misses", s["total_11_class_misses"], "beatTP", e["beat_rule_true_positive_sum"])
print(json.dumps(ver))
