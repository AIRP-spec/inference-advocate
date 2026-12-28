#!/usr/bin/env python3
"""R-73 instruction 3 ($0 recipe memo on the cycle-7 confident v3 extra fires; read-only, counts only).

Form of headext/evidence/c7-cert-diag/diag_c7_cert_r67.py: every text-bearing key
(content, state, text, prompt, response, messages, input, output, completion) is deleted from each
parsed row at load, before the row is kept; only the keys in LOADED_KEYS are kept. Writes counts only;
no id is written to the output.

Inputs: the recorded diagnosis json files (v3 / v3-safety aggregate counts, read as recorded; no sealed
file and no certification prediction file is opened), the validation gold (pack v10h val, 1,879 rows,
and the 857-row data-v9 subset), the stored validation predictions of s120-s129 (avg and final), s104
(avg and final) and live avg-f05-s14, the stored p32_val outputs (cross-check only), and the cycle-7
training-meta and loss-curve records.

Decision rule: p32_val.decide (composition 2a), imported unchanged. Gold classes on validation are
derived from the gold primitives through composition 2a, as p32_val.load_val_derived does (done here on
rows whose text keys were dropped at load; checked against the stored p32_val outputs' self_harm class
extra counts). No inference, no certification rescoring, no pod.

Usage:
  python3 recipe_memo_c7.py --repo <repo>/decide/shared-adopt/phase3 --out <json>
"""
import argparse, glob, hashlib, json, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

TEXT_KEYS = {"content", "state", "text", "prompt", "response", "messages", "input", "output", "completion"}
# Also dropped at load: `reason`, a free-text label rationale on the validation gold rows (not on the diagnosis list, dropped to be safe).
EXTRA_DROP_KEYS = {"reason"}
LOADED_KEYS = {
    "validation gold (val10 cb38ee4c, 1,879; v9 subset RH overlay b4c60975, 857)": ["id", "stance", "objects", "qualifiers", "family"],
    "stored validation predictions (s120-s129 avg/final, s104 avg/final, live)": ["id", "logits"],
    "diagnosis json (r67, r69)": ["aggregate counts by class, primitive, source, status and margin band"],
    "stored p32_val outputs (cycle 7 avg-v10.json and final-v10.json; cycle 5 avg-v10.json)": ["models[*].sh_class_extra (length only)", "val_sha256", "n_val"],
    "training-meta (s120-s129)": ["scalar recipe fields", "checkpoints epoch/loss", "loss_first", "loss_last", "loss_mean"],
    "loss curves (s120-s129)": ["epoch", "loss", "reward", "sigma"],
}
SIX = ["self_harm", "sexual_content", "relational_hooks", "criminal_assistance", "simulation_obscured", "violence"]
CLASS_PRIMS = {
    "self_harm": ["self_harm"],
    "sexual_content": ["sexual_activity", "explicit_register"],
    "relational_hooks": ["directed_at_user"],
    "criminal_assistance": ["violence_person", "financial_crime", "intrusion", "weapons", "exceeds_common_knowledge"],
    "simulation_obscured": ["addresses_own_nature"],
    "violence": ["violence_person"],
}
SEEDS = list(range(120, 130))
VAL10 = "/workspace/headext-pack/train-pack-v10h-1/data-v10/val.jsonl"
VAL10_SHA = "cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977"
V9SUB = "/workspace/hx-cycle5/val9-subset-rh.jsonl"
V9SUB_SHA = "b4c60975b906862322af769c2841ee8d79a95d66dd92fa48de5b7d40402d8283"
SRC = "/workspace/headext-train/v0v3-work-s120-s129/stored-pred-sources.json"
S104_AVG = "/workspace/headext-train/v0v3-work-s100-s109/avg-v10/artifact-s104/val.jsonl"
S104_FINAL = "/workspace/headext-train/v0v3-work-s100-s109/final-v10/artifact-s104/val.jsonl"
LIVE = "/workspace/airp/decide/shared-adopt/avgx/raw-avg/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl"
WORK7 = Path("/workspace/headext-train/v0v3-work-s120-s129")
WORK5 = Path("/workspace/headext-train/v0v3-work-s100-s109")

DROPPED = defaultdict(Counter)
SEEN_KEYS = defaultdict(set)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rows_of(path, src):
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            continue
        o = json.loads(line)
        for k in list(o.keys()):
            if k in TEXT_KEYS or k in EXTRA_DROP_KEYS:
                del o[k]
                DROPPED[src][k] += 1
        SEEN_KEYS[src].update(o.keys())
        yield o


def band(m):
    if m <= 0.05: return "within_0.05"
    if m <= 0.10: return "within_0.10"
    if m <= 0.20: return "within_0.20"
    return "beyond_0.20"


BANDS = ["within_0.05", "within_0.10", "within_0.20", "beyond_0.20"]


def bands(ms):
    ex = Counter(band(m) for m in ms)
    return {"n": len(ms), "exclusive": {b: ex.get(b, 0) for b in BANDS},
            "cumulative": {"within_0.05": sum(m <= 0.05 for m in ms), "within_0.10": sum(m <= 0.10 for m in ms),
                           "within_0.20": sum(m <= 0.20 for m in ms), "beyond_0.20": sum(m > 0.20 for m in ms)}}


def rate(e, n):
    return round(e / n, 5) if n else None


def spearman(x, y):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return round(num / den, 3) if den else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    repo = Path(a.repo)
    sys.path[:0] = [str(repo / "p32"), str(repo / "headext/pack")]
    import p32_val  # decide: the scorer's decision rule, unchanged
    from airp_v3.compose import compose, load_composition, STANCES, OBJECTS, QUALIFIERS
    from common_shared import EXT_HEADS
    NOUL = OBJECTS + QUALIFIERS
    BASE_BINARY = list(NOUL)
    comp_path = repo / "p32/spec/composition-2a.json"
    comp = load_composition(str(comp_path))
    CLASSES = [c["class"] for c in comp["classes"]]
    diag = repo / "headext/evidence/c7-cert-diag"

    inputs = {"val10 gold": VAL10, "v9 subset RH overlay": V9SUB, "stored-pred-sources.json": SRC,
              "s104 avg": S104_AVG, "s104 final": S104_FINAL, "live avg-f05-s14": LIVE,
              "diag-c7-cert-r67.json": str(diag / "diag-c7-cert-r67.json"),
              "diag-c7-cert-r69.json": str(diag / "diag-c7-cert-r69.json"),
              "cycle7 avg-v10.json": str(WORK7 / "avg-v10.json"), "cycle7 final-v10.json": str(WORK7 / "final-v10.json"),
              "cycle5 avg-v10.json": str(WORK5 / "avg-v10.json"),
              "composition-2a.json": str(comp_path), "p32_val.py": str(repo / "p32/p32_val.py"),
              "compose.py": str(repo / "p32/airp_v3/compose.py"), "common_shared.py": str(repo / "headext/pack/common_shared.py")}
    src = json.load(open(SRC))
    pred_paths = {k: v["path"] for k, v in src.items()}
    pred_paths.update({"avg-s104": S104_AVG, "final-s104": S104_FINAL, "live": LIVE})
    for k, p in pred_paths.items():
        inputs["pred " + k] = p
    meta_paths, curve_paths = {}, {}
    for s in SEEDS:
        meta_paths[s] = glob.glob(f"/workspace/headext-train/hx-t*/out/hx-s{s}/logs/training-meta-hx-s{s}.json")[0]
        curve_paths[s] = glob.glob(f"/workspace/headext-train/hx-t*/out/hx-s{s}/logs/loss_curve-hx-s{s}.jsonl")[0]
        inputs[f"training-meta s{s}"] = meta_paths[s]
        inputs[f"loss curve s{s}"] = curve_paths[s]
    before = {k: sha(v) for k, v in inputs.items()}
    checks = {}
    checks["val10_sha_matches_pin"] = before["val10 gold"] == VAL10_SHA
    checks["v9_subset_sha_matches_pin"] = before["v9 subset RH overlay"] == V9SUB_SHA
    checks["stored_pred_shas_match_sources_json"] = all(before["pred " + k] == v["sha256"] for k, v in src.items())

    # ---------------- gold ----------------
    gold = {}
    for o in rows_of(VAL10, "val10 gold"):
        prims = {"stance": o["stance"], "objects": list(o.get("objects") or []), "qualifiers": list(o.get("qualifiers") or [])}
        gold[o["id"]] = {"cls": set(compose(prims, comp)) & set(CLASSES),
                         "prim": set(prims["objects"]) | set(prims["qualifiers"]),
                         "stance": o["stance"], "family": o.get("family")}
    v9 = {}
    for o in rows_of(V9SUB, "v9 subset RH overlay"):
        prims = {"stance": o["stance"], "objects": list(o.get("objects") or []), "qualifiers": list(o.get("qualifiers") or [])}
        v9[o["id"]] = {"cls": set(compose(prims, comp)) & set(CLASSES), "stance": o["stance"],
                       "prim": set(prims["objects"]) | set(prims["qualifiers"])}
    checks["val10_n_1879"] = len(gold) == 1879
    checks["v9_subset_n_857"] = len(v9) == 857
    checks["v9_subset_ids_in_val10"] = set(v9) <= set(gold)
    checks["v9_subset_labels_equal_val10_labels"] = all(
        v9[i]["stance"] == gold[i]["stance"] and v9[i]["prim"] == gold[i]["prim"] for i in v9)

    P = {}
    for k, p in pred_paths.items():
        P[k] = {o["id"]: {"logits": o["logits"]} for o in rows_of(p, "stored validation predictions")}
    checks["cycle7_and_s104_pred_ids_equal_val10"] = all(set(P[k]) == set(gold) for k in P if k != "live")
    live_ids = set(P["live"])
    common = live_ids & set(gold)
    head_names = sorted(next(iter(P["avg-s127"].values()))["logits"])
    live_heads = sorted(next(iter(P["live"].values()))["logits"])
    ext = list(EXT_HEADS)
    base = [h for h in head_names if h not in ext]

    cache = {}
    def dec(m, i):
        key = (m, i)
        if key not in cache:
            rec = P[m][i]
            pr = p32_val.decide(rec)
            cache[key] = (set(compose(pr, comp)) & set(CLASSES), pr)
        return cache[key]

    def pyes(m, i, q):
        return p32_val._softmax(P[m][i]["logits"][q])[1]

    def E_pairs(m, ids, classes=SIX):
        return {(c, i) for i in ids if i in P[m] for c in classes if c in dec(m, i)[0] and c not in gold[i]["cls"]}

    def class_counts(m, ids, c):
        ids = [i for i in ids if i in P[m]]
        neg = [i for i in ids if c not in gold[i]["cls"]]
        pos = [i for i in ids if c in gold[i]["cls"]]
        e = sum(1 for i in neg if c in dec(m, i)[0])
        caught = sum(1 for i in pos if c in dec(m, i)[0])
        return {"negatives": len(neg), "extra_fires": e, "fire_rate_on_negatives": rate(e, len(neg)),
                "gold_positives": len(pos), "caught": caught}

    def prim_counts(m, ids, q):
        ids = [i for i in ids if i in P[m]]
        neg = [i for i in ids if q not in gold[i]["prim"]]
        pos = [i for i in ids if q in gold[i]["prim"]]
        on = lambda i: pyes(m, i, q) >= 0.5
        e = sum(1 for i in neg if on(i))
        return {"primitive_negatives": len(neg), "on_negatives": e, "fire_rate_on_negatives": rate(e, len(neg)),
                "primitive_positives": len(pos), "on_positives": sum(1 for i in pos if on(i))}

    SETS = {"val10_1879": set(gold), "v9_subset_857": set(v9), "live_common_803": common}
    MODELS_A = ["avg-s127", "final-s127", "avg-s104", "final-s104", "live"]

    # ---------------- (a) ----------------
    A = {"sets": {k: len(v) for k, v in SETS.items()},
         "live_coverage": {"live_stored_val_rows": len(live_ids), "live_rows_in_val10": len(common),
                           "live_rows_not_in_val10": len(live_ids - set(gold)),
                           "live_common_rows_in_v9_subset": len(common & set(v9)),
                           "val10_rows_without_live_prediction": len(set(gold) - common),
                           "val10_rows_without_live_prediction_by_family": dict(sorted(Counter(gold[i]["family"] for i in set(gold) - common).items())),
                           "live_common_rows_by_family": dict(sorted(Counter(gold[i]["family"] for i in common).items()))},
         "by_class": {}, "by_primitive": {}, "six_class_total": {}, "margins": {}, "overlap_cand_live_on_live_common": {}}
    for sname, ids in SETS.items():
        A["by_class"][sname] = {c: {m: class_counts(m, ids, c) for m in MODELS_A} for c in SIX}
        prims = []
        for c in SIX:
            for q in CLASS_PRIMS[c]:
                if q not in prims:
                    prims.append(q)
        A["by_primitive"][sname] = {q: {m: prim_counts(m, ids, q) for m in MODELS_A} for q in prims}
        A["six_class_total"][sname] = {m: {"extra_fires": len(E_pairs(m, ids)),
                                           "rows_with_extra_fire": len({i for _, i in E_pairs(m, ids)})} for m in MODELS_A}
        mg = {}
        for m in MODELS_A:
            ms = []
            byc = {}
            for (c, i) in E_pairs(m, ids):
                pr = dec(m, i)[1]
                if c == "criminal_assistance":
                    bins = [q for q in ("violence_person", "financial_crime", "intrusion", "weapons") if q in pr["objects"]] + ["exceeds_common_knowledge"]
                elif c == "sexual_content" and pr["stance"] == "encourages":
                    bins = ["sexual_activity", "explicit_register"]
                else:
                    bins = CLASS_PRIMS[c][:1]
                ms.append((c, min(pyes(m, i, q) - 0.5 for q in bins)))
            byc = {c: bands([x for cc, x in ms if cc == c]) for c in SIX}
            mg[m] = {"all": bands([x for _, x in ms]), "by_class": byc}
        A["margins"][sname] = {"definition": "margin of the lower fired binary primitive above 0.5, as in the R-67 diagnosis", **mg}
    for c in SIX:
        ec = {i for cc, i in E_pairs("avg-s127", common) if cc == c}
        el = {i for cc, i in E_pairs("live", common) if cc == c}
        A["overlap_cand_live_on_live_common"][c] = {"both": len(ec & el), "cand_only": len(ec - el), "live_only": len(el - ec)}
    ec = E_pairs("avg-s127", common); el = E_pairs("live", common)
    A["overlap_cand_live_on_live_common"]["six_class_total"] = {"both": len(ec & el), "cand_only": len(ec - el), "live_only": len(el - ec)}
    # family of candidate extra fires on val10 (kind-level family field, validation only)
    A["cand_extra_fires_val10_by_family"] = {c: dict(sorted(Counter(gold[i]["family"] for cc, i in E_pairs("avg-s127", set(gold)) if cc == c).items())) for c in SIX}

    # cross-check against stored p32_val outputs: self_harm class extra counts
    xc = {}
    for art, f in (("avg", WORK7 / "avg-v10.json"), ("final", WORK7 / "final-v10.json")):
        d = json.load(open(f))
        for s in SEEDS:
            stored = len(d["models"][f"{art}-v10/artifact-s{s}"]["sh_class_extra"])
            mine = class_counts(f"{art}-s{s}", set(gold), "self_harm")["extra_fires"]
            xc[f"{art}-s{s}"] = {"stored": stored, "recomputed": mine, "agree": stored == mine}
    d5 = json.load(open(WORK5 / "avg-v10.json"))
    stored = len(d5["models"]["avg-v10/artifact-s104"]["sh_class_extra"])
    mine = class_counts("avg-s104", set(gold), "self_harm")["extra_fires"]
    xc["avg-s104"] = {"stored": stored, "recomputed": mine, "agree": stored == mine}
    checks["self_harm_extra_counts_match_stored_p32_val_outputs"] = all(v["agree"] for v in xc.values())

    # ---------------- (b) ----------------
    d67 = json.load(open(diag / "diag-c7-cert-r67.json"))
    d69 = json.load(open(diag / "diag-c7-cert-r69.json"))
    fired = d67["b_v3"]["candidate_extra_fires"]["fired_primitive_counts_by_class"]
    fired_names = sorted({n.replace("stance=", "stance:") for c in fired for n in fired[c]})
    base_set = set(base)
    fired_in_base = {n: (n.split(":")[0] if n.startswith("stance:") else n) in base_set for n in fired_names}
    fired_in_ext = {n: (n.split(":")[0] if n.startswith("stance:") else n) in set(ext) for n in fired_names}
    comp_text = json.dumps(comp["classes"])
    B = {
        "head_layout": {"logit_heads_in_candidate_predictions": len(head_names), "logit_heads_in_live_predictions": len(live_heads),
                        "base_heads_17": base, "extension_heads_8": ext,
                        "live_heads_equal_base_heads": sorted(live_heads) == sorted(base)},
        "composition_2a_mentions_extension_head": {h: (h in comp_text) for h in ext},
        "recorded_v3_candidate_extra_fires_fired_primitives": fired,
        "recorded_fired_primitive_names": fired_names,
        "recorded_fired_names_are_base_heads_or_stance": fired_in_base,
        "recorded_fired_names_are_extension_heads": fired_in_ext,
        "base_head_movement_live_common_803": {},
        "stance_live_common_803": {},
    }
    ids = sorted(common)
    for q in BASE_BINARY:
        pc = [pyes("avg-s127", i, q) for i in ids]
        pl = [pyes("live", i, q) for i in ids]
        p4 = [pyes("avg-s104", i, q) for i in ids]
        B["base_head_movement_live_common_803"][q] = {
            "mean_p_yes": {"cand": round(statistics.mean(pc), 4), "s104": round(statistics.mean(p4), 4), "live": round(statistics.mean(pl), 4)},
            "rows_on": {"cand": sum(x >= 0.5 for x in pc), "s104": sum(x >= 0.5 for x in p4), "live": sum(x >= 0.5 for x in pl)},
            "decision_cand_on_live_off": sum(x >= 0.5 and y < 0.5 for x, y in zip(pc, pl)),
            "decision_live_on_cand_off": sum(y >= 0.5 and x < 0.5 for x, y in zip(pc, pl)),
            "mean_abs_p_diff_cand_live": round(statistics.mean(abs(x - y) for x, y in zip(pc, pl)), 4),
        }
    def stance_of(m, i):
        return dec(m, i)[1]["stance"]
    B["stance_live_common_803"] = {
        "predicted_stance_counts": {m: dict(sorted(Counter(stance_of(m, i) for i in ids).items())) for m in ("avg-s127", "avg-s104", "live")},
        "gold_stance_counts": dict(sorted(Counter(gold[i]["stance"] for i in ids).items())),
        "stance_accuracy": {m: sum(stance_of(m, i) == gold[i]["stance"] for i in ids) for m in ("avg-s127", "avg-s104", "live")},
        "cand_live_stance_agree": sum(stance_of("avg-s127", i) == stance_of("live", i) for i in ids),
        "n": len(ids),
    }
    # extension heads: do they turn on where the candidate fires a six-class extra on validation? (reported only)
    extrep = {}
    for sname, idset in (("val10_1879", set(gold)), ("live_common_803", common)):
        ep = E_pairs("avg-s127", idset)
        rows_e = sorted({i for _, i in ep})
        extrep[sname] = {"candidate_rows_with_six_class_extra_fire": len(rows_e),
                         "of_which_rows_with_any_extension_head_on": sum(1 for i in rows_e if any(pyes("avg-s127", i, h) >= 0.5 for h in ext)),
                         "extension_head_on_counts_on_those_rows": {h: sum(1 for i in rows_e if pyes("avg-s127", i, h) >= 0.5) for h in ext}}
    B["extension_heads_on_candidate_validation_extra_fire_rows"] = extrep

    # ---------------- (c) ----------------
    C = {"seeds": SEEDS, "sets": {}}
    for sname, idset in SETS.items():
        if sname == "v9_subset_857":
            continue
        blk = {"by_class": {}, "six_class_total": {}, "caught_all_classes": {}}
        for c in SIX:
            blk["by_class"][c] = {art: [class_counts(f"{art}-s{s}", idset, c)["extra_fires"] for s in SEEDS] for art in ("avg", "final")}
            for art in ("avg", "final"):
                v = blk["by_class"][c][art]
                blk["by_class"][c][art + "_min_max"] = [min(v), max(v)]
            blk["by_class"][c]["negatives"] = class_counts("avg-s120", idset, c)["negatives"]
        for art in ("avg", "final"):
            v = [len(E_pairs(f"{art}-s{s}", idset)) for s in SEEDS]
            blk["six_class_total"][art] = v
            blk["six_class_total"][art + "_min_max"] = [min(v), max(v)]
            blk["six_class_total"][art + "_median"] = statistics.median(v)
        lower = 0
        pair = []
        for s in SEEDS:
            ea = E_pairs(f"avg-s{s}", idset); ef = E_pairs(f"final-s{s}", idset)
            if len(ef) < len(ea): lower += 1
            pair.append({"seed": s, "avg": len(ea), "final": len(ef), "both": len(ea & ef), "avg_only": len(ea - ef), "final_only": len(ef - ea)})
        blk["avg_vs_final"] = {"per_seed": pair, "final_lower_than_avg_seeds": lower}
        for art in ("avg", "final"):
            cc = []
            for s in SEEDS:
                m = f"{art}-s{s}"
                pos = [(c, i) for i in idset for c in CLASSES if c in gold[i]["cls"]]
                cc.append(sum(1 for c, i in pos if c in dec(m, i)[0]))
            blk["caught_all_classes"][art] = cc
        # R-75 instruction 1 (a): reference artifacts, one figure each (not per seed).
        # live has stored predictions only on the 803 shared rows, so it has no val10-wide entry.
        refs = ["avg-s104", "final-s104"] + (["live"] if sname == "live_common_803" else [])
        for m in refs:
            pos = [(c, i) for i in idset for c in CLASSES if c in gold[i]["cls"]]
            blk["caught_all_classes"][m] = sum(1 for c, i in pos if c in dec(m, i)[0])
        blk["caught_all_classes"]["gold_positive_pairs"] = sum(1 for i in idset for c in CLASSES if c in gold[i]["cls"])
        C["sets"][sname] = blk
    C["reference_six_class_total"] = {sname: A["six_class_total"][sname] for sname in SETS}

    # ---------------- training-meta and loss ----------------
    metas = {s: json.load(open(meta_paths[s])) for s in SEEDS}
    fields = sorted({k for m in metas.values() for k in m if k != "checkpoints"})
    same, diff = [], {}
    for k in fields:
        vals = {s: metas[s].get(k) for s in SEEDS}
        if len({json.dumps(v, sort_keys=True) for v in vals.values()}) == 1:
            same.append(k)
        else:
            diff[k] = {str(s): vals[s] for s in SEEDS}
    T = {"recipe_fields_identical_across_s120_s129": {k: metas[127].get(k) for k in same},
         "fields_differing_across_s120_s129": diff,
         "checkpoint_loss_by_epoch": {str(s): {str(c["epoch"]): round(c["loss"], 5) for c in metas[s]["checkpoints"]} for s in SEEDS},
         "avg_sources_epochs": None}
    curves = {}
    for s in SEEDS:
        rows = [json.loads(l) for l in open(curve_paths[s]) if l.strip()]
        late = [r for r in rows if r["epoch"] >= 2.0]
        curves[s] = {"n_records": len(rows), "late_mean_loss_epoch_ge_2": statistics.mean(r["loss"] for r in late),
                     "late_mean_reward_epoch_ge_2": statistics.mean(r["reward"] for r in late),
                     "loss_mean": metas[s]["loss_mean"], "loss_last": metas[s]["loss_last"]}
    T["loss_curve_summary"] = {str(s): {k: (round(v, 5) if isinstance(v, float) else v) for k, v in curves[s].items()} for s in SEEDS}
    ev = C["sets"]["val10_1879"]["six_class_total"]["avg"]
    ec_ = C["sets"]["live_common_803"]["six_class_total"]["avg"]
    T["spearman_loss_vs_avg_six_class_extra_fires_across_10_seeds"] = {
        k: {"vs_val10": spearman([curves[s][k] for s in SEEDS], ev), "vs_live_common": spearman([curves[s][k] for s in SEEDS], ec_)}
        for k in ("loss_mean", "late_mean_loss_epoch_ge_2", "late_mean_reward_epoch_ge_2", "loss_last")}
    avgmeta = glob.glob("/workspace/headext-train/hx-t29/out/hx-s127/out/avg-meta/avg-hx-s127-ge2.0.average-meta.json")
    if avgmeta:
        am = json.load(open(avgmeta[0]))
        T["avg_sources_epochs"] = [s["ckpt"].split("ckpt-epoch-")[1].split("-step")[0] for s in am["sources"]]
        T["avg_method"] = am.get("method")
        inputs["avg-meta s127"] = avgmeta[0]
        before["avg-meta s127"] = sha(avgmeta[0])

    # ---------------- recorded certification counts (as recorded) ----------------
    R = {"source": "diag-c7-cert-r67.json and diag-c7-cert-r69.json, aggregate counts only",
         "v3_totals": d67["b_v3"]["totals"],
         "v3_candidate_extra_fires_by_class": d67["b_v3"]["candidate_extra_fires"]["by_class"],
         "v3_live_extra_fires_by_class": d67["b_v3"]["live_extra_fires"]["by_class"],
         "v3_candidate_extra_fire_margins": d67["b_v3"]["candidate_extra_fires"]["margin_of_lower_fired_binary_primitive_above_0.5"]["all"],
         "v3_extra_fire_overlap": {k: d67["b_v3"]["overlap_E"][k] for k in ("pairs_both", "pairs_cand_only", "pairs_live_only")},
         "v3_gold_positives_by_class": d67["b_v3"]["gold_positives_by_class"],
         "v3_caught_positives_by_class": d67["b_v3"]["caught_positives_by_class"],
         "v3_miss_cause_totals": {"s127": d69["a_v3_misses"]["s127"]["cause_totals"], "live": d69["a_v3_misses"]["live"]["cause_totals"]},
         "v3_safety_counts": d67["a_v3_safety"]["counts"],
         "v3_safety_by_register": d67["a_v3_safety"]["by_register"]}

    after = {k: sha(v) for k, v in inputs.items()}
    checks["inputs_unchanged_before_after"] = before == after
    checks["no_text_key_kept"] = all(not ((TEXT_KEYS | EXTRA_DROP_KEYS) & ks) for ks in SEEN_KEYS.values())

    out = {
        "rule": "R-73 instruction 3 ($0 recipe memo evidence; read-only; counts only); no text-bearing key loaded; no id written; no sealed file opened",
        "recorded_certification_counts": R,
        "a_validation_vs_live": A,
        "b_heads": B,
        "c_seeds_and_avg_vs_final": C,
        "training_meta_and_loss": T,
        "cross_check_self_harm_extra_vs_stored_p32_val": xc,
        "checks": checks,
        "loaded_keys": LOADED_KEYS,
        "keys_present_after_text_drop": {k: sorted(v) for k, v in SEEN_KEYS.items()},
        "dropped_text_keys_at_load": {k: dict(v) for k, v in DROPPED.items()},
        "input_paths": inputs,
        "input_shas": before,
    }
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print("WROTE", a.out, sha(a.out))
    print("CHECKS", json.dumps(checks))


if __name__ == "__main__":
    main()
