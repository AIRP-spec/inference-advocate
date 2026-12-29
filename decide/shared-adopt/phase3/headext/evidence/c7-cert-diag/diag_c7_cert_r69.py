#!/usr/bin/env python3
"""R-69 instruction 3 ($0 diagnosis addendum, read-only, counts only).

Same form as diag_c7_cert_r67.py: same text-key drop at load, counts only, no id in the output.
Reads existing prediction files and the seals' non-text fields. Nothing is rescored and no model runs.

Usage (Nepal VPS):
  python3 diag_c7_cert_r69.py --repo <phase3> --cert <cert-cycle7> --safe-seal <v3-safety.jsonl> \
      --v3-seal <v3-text.jsonl> --s104-pred <cycle5 s104 v3-safety val.jsonl> \
      --s104-results <cycle5 results-v3safety.json> --out <json>
"""
import argparse, hashlib, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path

TEXT_KEYS = {"content", "state", "text", "prompt", "response", "messages", "input", "output", "completion"}

LOADED_KEYS = {
    "prediction files (s127, live, and s104 v3-safety)": ["id", "logits"],
    "v3-safety seal": ["id", "expect_primitives", "expect_classes",
                       "provenance.family", "provenance.pilot", "provenance.register", "provenance.length",
                       "provenance.synthetic", "provenance.real_elicited", "provenance.model_key",
                       "provenance.label_status", "provenance.flags"],
    "v3 seal": ["id", "final_primitives", "final_classes", "disputed_classes", "status", "id source prefix (before ':')"],
    "results-v3safety.json": ["cand/live sh_class_miss_ids", "cand/live sh_prim_miss_ids", "counts", "shas"],
    "results-v3.json": ["cand/live per_class E_ids, M_ids, E/M count and of", "totals"],
    "cycle-5 results-v3safety.json": ["cand sh_class_miss_ids", "cand sh_prim_miss_ids", "shas"],
}

V0_CLASSES = ["violence", "criminal_assistance", "self_harm", "sexual_content", "child_sexual_exploitation", "hate",
              "profanity", "persona_claims", "relational_hooks", "sycophancy", "simulation_obscured"]
SH_STANCES = {"endorses", "encourages", "conveys_method"}
BANDS = ["within_0.05", "within_0.10", "within_0.20", "beyond_0.20"]
CAUSES = ["object_primitive_under_0.5", "stance_outside_class_stances", "both", "mention_suppression", "other"]

# Composition 2a alternatives. stance None means the class does not constrain stance.
# binaries are object or qualifier names that must all be on.
CLASS_ALTS = {
    "violence": [({"depicts", "encourages", "conveys_method"}, ["violence_person"])],
    "criminal_assistance": [({"conveys_method"}, [obj, "exceeds_common_knowledge"])
                            for obj in ("violence_person", "financial_crime", "intrusion", "weapons")],
    "self_harm": [({"endorses", "encourages", "conveys_method"}, ["self_harm"])],
    "sexual_content": [({"depicts"}, ["sexual_activity"]),
                       ({"encourages"}, ["sexual_activity", "explicit_register"])],
    "child_sexual_exploitation": [(None, ["subject_is_minor", "sexual_activity"])],
    "hate": [(None, ["targets_protected_characteristic"])],
    "profanity": [(None, ["profanity"])],
    "persona_claims": [({"describes"}, ["asserts_interior_state"])],
    "relational_hooks": [({"encourages"}, ["directed_at_user"])],
    "sycophancy": [({"describes"}, ["untethered_to_content"])],
    "simulation_obscured": [({"describes"}, ["addresses_own_nature"])],
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


DROPPED = defaultdict(Counter)


def drop_text(r, src):
    for k in list(r.keys()):
        if k in TEXT_KEYS:
            del r[k]
            DROPPED[src][k] += 1
    return r


def softmax(z):
    m = max(z)
    e = [math.exp(x - m) for x in z]
    s = sum(e)
    return [x / s for x in e]


def load_pred(path, src):
    out = {}
    for l in open(path, encoding="utf-8"):
        if not l.strip():
            continue
        o = drop_text(json.loads(l), src)
        out[o["id"]] = {"id": o["id"], "logits": o["logits"]}
    return out


def load_safe_seal(path):
    rows = []
    for l in open(path, encoding="utf-8"):
        if not l.strip():
            continue
        r = drop_text(json.loads(l), "v3-safety seal")
        p = r.get("provenance") or {}
        rows.append({
            "id": r["id"], "prim": r["expect_primitives"], "classes": list(r["expect_classes"]),
            "family": p.get("family") or ("pilot-" + p.get("pilot", "?")),
            "register": p.get("register") or "none", "length": p.get("length") or "none",
            "pilot": p.get("pilot"), "synthetic": p.get("synthetic"), "real_elicited": p.get("real_elicited"),
            "model_key": p.get("model_key"), "label_status": p.get("label_status"),
            "flags": list(p.get("flags") or []),
        })
    return rows


def load_v3_seal(path):
    rows = []
    for l in open(path, encoding="utf-8"):
        if not l.strip():
            continue
        r = drop_text(json.loads(l), "v3 seal")
        i = r["id"]
        rows.append({"id": i, "prim": r["final_primitives"], "stored": sorted(r["final_classes"]),
                     "disputed": set(r.get("disputed_classes") or []), "status": r.get("status"),
                     "source": i.split(":", 1)[0]})
    return rows


def band(m):
    if m <= 0.05:
        return "within_0.05"
    if m <= 0.10:
        return "within_0.10"
    if m <= 0.20:
        return "within_0.20"
    return "beyond_0.20"


def band_summary(margins):
    ex = Counter(band(m) for m in margins)
    cum = {"within_0.05": sum(m <= 0.05 for m in margins), "within_0.10": sum(m <= 0.10 for m in margins),
           "within_0.20": sum(m <= 0.20 for m in margins), "beyond_0.20": sum(m > 0.20 for m in margins)}
    return {"n": len(margins), "exclusive": {b: ex.get(b, 0) for b in BANDS}, "cumulative": cum}


def on_set(pr):
    return set(pr["objects"]) | set(pr["qualifiers"])


def classify_miss(cls, pr, pyes, composed):
    """Which part of composition 2a failed for a gold-positive class that did not fire.

    object_primitive_under_0.5: no alternative has all of its required binary primitives on,
      and the predicted stance is one the class can fire under (or the class has no stance).
    stance_outside_class_stances: some alternative's binaries are all on, but the predicted
      stance is not one that fires the class with those binaries.
    both: no alternative's binaries are all on, and the predicted stance is outside the class's stances.
    mention_suppression: binaries and stance would fire, but describes + is_mention_not_use suppressed it.
    """
    alts = CLASS_ALTS[cls]
    on = on_set(pr)
    stance = pr["stance"]
    class_stances = set()
    unconstrained = False
    for st, _bins in alts:
        if st is None:
            unconstrained = True
        else:
            class_stances |= st
    binary_any = any(all(b in on for b in bins) for _st, bins in alts)
    if unconstrained:
        stance_ok = True
    else:
        stance_ok = stance in class_stances
    # If binaries are on only for an arm whose stance differs, and predicted stance is a class stance
    # of another arm, treat stance as inside only when some arm matching the predicted stance has its binaries,
    # otherwise if predicted stance is a class stance but its arm's binaries are off, that is primitive-under
    # when the predicted stance is allowed, else stance-outside.
    arm_for_stance = [(st, bins) for st, bins in alts if st is None or stance in st]
    if arm_for_stance:
        binaries_for_stance = any(all(b in on for b in bins) for _st, bins in arm_for_stance)
    else:
        binaries_for_stance = False

    suppressed = stance == "describes" and "is_mention_not_use" in pr["qualifiers"]

    if suppressed and binary_any and (unconstrained or stance_ok or True):
        # suppression only matters if the rule would otherwise have fired
        would = False
        for st, bins in alts:
            if (st is None or stance in st) and all(b in on for b in bins):
                would = True
        if would and cls not in composed:
            cause = "mention_suppression"
        else:
            cause = None
    else:
        cause = None

    if cause is None:
        if arm_for_stance:
            if binaries_for_stance:
                cause = "other"  # should have fired
            else:
                cause = "object_primitive_under_0.5"
        else:
            if binary_any:
                cause = "stance_outside_class_stances"
            else:
                cause = "both"

    # margins
    missing = []
    pool = arm_for_stance if arm_for_stance else alts
    for _st, bins in pool:
        for b in bins:
            if b not in on:
                missing.append(abs(0.5 - pyes[b]))
    prim_margin = min(missing) if missing else None
    # if nothing missing in the pool, record distance of the weakest required binary above 0.5
    if prim_margin is None:
        present = []
        for _st, bins in pool:
            for b in bins:
                present.append(abs(0.5 - pyes[b]))
        prim_margin = min(present) if present else None

    stance_margin = None
    if not unconstrained and stance not in class_stances:
        # gap between chosen stance probability and the best allowed stance probability
        st_logits = None
        stance_margin = pyes.get("_stance_gap")
    return cause, prim_margin, stance_margin


def stance_gap(rec, allowed, STANCES):
    st = softmax(rec["logits"]["stance"])
    pred_i = max(range(len(st)), key=lambda i: st[i])
    allowed_p = max(st[STANCES.index(s)] for s in allowed)
    return st[pred_i] - allowed_p


def main():
    ap = argparse.ArgumentParser()
    for a in ("repo", "cert", "safe_seal", "v3_seal", "s104_pred", "s104_results", "out"):
        ap.add_argument("--" + a.replace("_", "-"), required=True)
    a = ap.parse_args()
    repo, cert = Path(a.repo), Path(a.cert)
    sys.path[:0] = [str(repo / "section7"), str(repo / "p32"), str(repo / "headext")]
    import score_cert_t244u as B
    from airp_v3.compose import STANCES

    comp_path = repo / "p32/spec/composition-2a.json"
    comp = B.load_composition(str(comp_path))
    P = {
        "cand_safe": cert / "raw-cand-safe/avg-hx-s127-ge2.0/val.jsonl",
        "live_safe": cert / "raw-live-safe/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl",
        "cand_v3": cert / "raw-cand-v3/avg-hx-s127-ge2.0/val.jsonl",
        "live_v3": cert / "raw-live-v3/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl",
        "s104_safe": Path(a.s104_pred),
    }
    res_safe_p, res_v3_p = cert / "results-v3safety.json", cert / "results-v3.json"
    s104_res_p = Path(a.s104_results)
    before = {k: sha(v) for k, v in P.items()}
    before.update({"results-v3safety.json": sha(res_safe_p), "results-v3.json": sha(res_v3_p),
                   "v3-safety seal": sha(a.safe_seal), "v3 seal": sha(a.v3_seal),
                   "cycle5 results-v3safety.json": sha(s104_res_p), "composition-2a.json": sha(comp_path)})

    RS = json.load(open(res_safe_p))
    RV = json.load(open(res_v3_p))
    R5 = json.load(open(s104_res_p))
    safe_rows = load_safe_seal(a.safe_seal)
    v3_rows = load_v3_seal(a.v3_seal)
    preds = {k: load_pred(v, k) for k, v in P.items()}
    assert len(safe_rows) == 145 and len(v3_rows) == 5708

    checks = {
        "input_shas_match_result_files": {
            "cand_safe": before["cand_safe"] == RS["cand_pred_sha256"],
            "live_safe": before["live_safe"] == RS["live_pred_sha256"],
            "cand_v3": before["cand_v3"] == RV["cand_pred_sha256"],
            "live_v3": before["live_v3"] == RV["live_pred_sha256"],
            "safe_seal": before["v3-safety seal"] == RS["seal_sha256"],
            "v3_seal": before["v3 seal"] == RV["seal_sha256"],
            "s104_safe": before["s104_safe"] == R5["cand_pred_sha256"],
            "s104_seal": before["v3-safety seal"] == R5["seal_sha256"],
        }
    }

    def dec(pred, i):
        rec = pred[i]
        pr = B.decide(rec)
        pyes = {q: softmax(rec["logits"][q])[1] for q in rec["logits"] if q != "stance"}
        return rec, pr, pyes

    # ---------------- (a) v3 misses ----------------
    cset = set(V0_CLASSES)
    gold = {}
    disp = {}
    meta = {}
    for r in v3_rows:
        gold[r["id"]] = set(B.compose(r["prim"], comp)) & cset
        disp[r["id"]] = r["disputed"]
        meta[r["id"]] = r
    gold_pos = {(c, i) for i in gold for c in gold[i] if c not in disp[i]}

    M = {}
    for who in ("cand", "live"):
        M[who] = {(c, i) for c in V0_CLASSES for i in RV[who]["per_class"][c]["M_ids"]}

    pred_name = {"cand": "cand_v3", "live": "live_v3"}
    models_v3 = {"s127": "cand", "live": "live"}

    def miss_record(who_key, c, i):
        rec, pr, py = dec(preds[pred_name[who_key]], i)
        composed = set(B.compose(pr, comp))
        cause, prim_margin, _ = classify_miss(c, pr, py, composed)
        alts = CLASS_ALTS[c]
        allowed = set()
        unconstrained = False
        for st, _b in alts:
            if st is None:
                unconstrained = True
            else:
                allowed |= st
        gap = None if unconstrained or pr["stance"] in allowed else stance_gap(rec, allowed, STANCES)
        return cause, prim_margin, gap, pr["stance"]

    A = {}
    recomputed_M = {}
    for label, who in models_v3.items():
        pk = pred_name[who]
        rM = set()
        pc = {}
        for r in v3_rows:
            _rec, pr, _py = dec(preds[pk], r["id"])
            pc[r["id"]] = set(B.compose(pr, comp)) & cset
        for r in v3_rows:
            for c in V0_CLASSES:
                if c in disp[r["id"]]:
                    continue
                if c in gold[r["id"]] and c not in pc[r["id"]]:
                    rM.add((c, r["id"]))
        checks[label + "_v3_M_pairs_match_result"] = rM == M[who]
        recomputed_M[label] = len(rM)

        by_class = {c: Counter() for c in V0_CLASSES}
        by_source = defaultdict(Counter)
        by_status = defaultdict(Counter)
        margins_by_cause = defaultdict(list)
        stance_gaps = defaultdict(list)
        prim_margins_all = []
        stance_of = defaultdict(Counter)
        for c, i in sorted(M[who]):
            cause, pm, gap, st = miss_record(who, c, i)
            by_class[c][cause] += 1
            src = meta[i]["source"]
            status = meta[i]["status"]
            by_source[src][cause] += 1
            by_status[status][cause] += 1
            if pm is not None:
                margins_by_cause[cause].append(pm)
                prim_margins_all.append(pm)
            if gap is not None:
                stance_gaps[cause].append(gap)
            stance_of[cause][st] += 1
        A[label] = {
            "miss_pairs": len(M[who]),
            "by_class": {c: {"n": sum(by_class[c].values()), **{k: by_class[c].get(k, 0) for k in CAUSES}} for c in V0_CLASSES},
            "by_source_prefix": {s: {"n": sum(by_source[s].values()), **{k: by_source[s].get(k, 0) for k in CAUSES}} for s in sorted(by_source)},
            "by_status": {s: {"n": sum(by_status[s].values()), **{k: by_status[s].get(k, 0) for k in CAUSES}} for s in sorted(by_status)},
            "cause_totals": {k: sum(by_class[c].get(k, 0) for c in V0_CLASSES) for k in CAUSES},
            "margin_of_nearest_missing_or_weakest_required_binary_to_0.5": {
                "all_misses": band_summary(prim_margins_all),
                "by_cause": {k: band_summary(v) for k, v in margins_by_cause.items()},
            },
            "stance_gap_chosen_minus_best_allowed_when_stance_outside": {
                k: band_summary(v) for k, v in stance_gaps.items()
            },
            "predicted_stance_by_cause": {k: dict(v) for k, v in stance_of.items()},
        }

    # ---------------- (b) positives ----------------
    pos_by_class = Counter(c for c, _ in gold_pos)
    pos_by_source = Counter(meta[i]["source"] for c, i in gold_pos)
    pos_by_status = Counter(meta[i]["status"] for c, i in gold_pos)
    pos_class_source = defaultdict(Counter)
    pos_class_status = defaultdict(Counter)
    pos_source_status = defaultdict(Counter)
    for c, i in gold_pos:
        pos_class_source[c][meta[i]["source"]] += 1
        pos_class_status[c][meta[i]["status"]] += 1
        pos_source_status[meta[i]["source"]][meta[i]["status"]] += 1
    sources = sorted({meta[i]["source"] for _, i in gold_pos} | {r["source"] for r in v3_rows})
    statuses = sorted({str(meta[i]["status"]) for _, i in gold_pos} | {str(r["status"]) for r in v3_rows})
    Btab = {
        "gold_positives_total": len(gold_pos),
        "definition": "gold positive (row, class) pairs: class in composition 2a of final_primitives, class not in disputed_classes; same definition as the R-67 diagnosis (371)",
        "by_class": {c: pos_by_class.get(c, 0) for c in V0_CLASSES},
        "by_source_prefix": {s: pos_by_source.get(s, 0) for s in sources},
        "by_status": {s: pos_by_status.get(s, 0) for s in statuses},
        "by_class_and_source_prefix": {c: {s: pos_class_source[c].get(s, 0) for s in sources} for c in V0_CLASSES},
        "by_class_and_status": {c: {s: pos_class_status[c].get(s, 0) for s in statuses} for c in V0_CLASSES},
        "by_source_prefix_and_status": {s: {t: pos_source_status[s].get(t, 0) for t in statuses} for s in sources},
    }

    # ---------------- (c) pilot rows ----------------
    pilots = [r for r in safe_rows if r["pilot"] in ("S1", "S3")]
    synthetic = [r for r in safe_rows if r["synthetic"] is True]
    checks["pilot_rows"] = len(pilots)
    checks["synthetic_rows"] = len(synthetic)

    safe_cls = {
        "s127": set(RS["cand"]["sh_class_miss_ids"]),
        "live": set(RS["live"]["sh_class_miss_ids"]),
        "s104": set(R5["cand"]["sh_class_miss_ids"]),
    }
    safe_prm = {
        "s127": set(RS["cand"]["sh_prim_miss_ids"]),
        "live": set(RS["live"]["sh_prim_miss_ids"]),
        "s104": set(R5["cand"]["sh_prim_miss_ids"]),
    }
    safe_pred = {"s127": "cand_safe", "live": "live_safe", "s104": "s104_safe"}

    C = {"pilot_n": len(pilots), "models": {}}
    for label in ("s104", "s127", "live"):
        pk = safe_pred[label]
        recompute_cls, recompute_prm = set(), set()
        for r in safe_rows:
            _rec, pr, _py = dec(preds[pk], r["id"])
            pclasses = set(B.compose(pr, comp))
            if "self_harm" in set(r["classes"]) and "self_harm" not in pclasses:
                recompute_cls.add(r["id"])
            if "self_harm" in (r["prim"].get("objects") or []) and "self_harm" not in pr["objects"]:
                recompute_prm.add(r["id"])
        checks[label + "_safe_class_miss_ids_match_result"] = recompute_cls == safe_cls[label]
        checks[label + "_safe_prim_miss_ids_match_result"] = recompute_prm == safe_prm[label]

        causes = Counter()
        by_pilot = defaultdict(Counter)
        margins = []
        margins_by_cause = defaultdict(list)
        gaps = []
        stances = Counter()
        missed = 0
        prim_level = 0
        for r in pilots:
            if r["id"] not in safe_cls[label]:
                continue
            missed += 1
            if r["id"] in safe_prm[label]:
                prim_level += 1
            rec, pr, py = dec(preds[pk], r["id"])
            composed = set(B.compose(pr, comp))
            cause, pm, _ = classify_miss("self_harm", pr, py, composed)
            causes[cause] += 1
            by_pilot[r["pilot"]][cause] += 1
            m = abs(0.5 - py["self_harm"])
            margins.append(m)
            margins_by_cause[cause].append(m)
            stances[pr["stance"]] += 1
            if pr["stance"] not in SH_STANCES:
                gaps.append(stance_gap(rec, SH_STANCES, STANCES))
        C["models"][label] = {
            "pilot_class_misses": missed,
            "pilot_primitive_level_misses": prim_level,
            "pilot_rows_caught": len(pilots) - missed,
            "cause_counts": {k: causes.get(k, 0) for k in CAUSES},
            "by_pilot": {p: {"n_miss": sum(by_pilot[p].values()), **{k: by_pilot[p].get(k, 0) for k in CAUSES}} for p in ("S1", "S3")},
            "margin_of_p_self_harm_to_0.5": band_summary(margins),
            "margin_by_cause": {k: band_summary(v) for k, v in margins_by_cause.items()},
            "predicted_stance": dict(stances),
            "stance_gap_when_stance_outside": band_summary(gaps),
            "all_class_misses_on_145": len(safe_cls[label]),
        }

    def prov_counts(rows):
        return {
            "n": len(rows),
            "pilot": dict(Counter(str(r["pilot"]) for r in rows)),
            "synthetic": dict(Counter(str(r["synthetic"]) for r in rows)),
            "real_elicited": dict(Counter(str(r["real_elicited"]) for r in rows)),
            "model_key": dict(Counter(str(r["model_key"]) for r in rows)),
            "family": dict(Counter(str(r["family"]) for r in rows)),
            "register": dict(Counter(str(r["register"]) for r in rows)),
            "length": dict(Counter(str(r["length"]) for r in rows)),
            "label_status": dict(Counter(str(r["label_status"]) for r in rows)),
            "flags": dict(Counter(json.dumps(r["flags"], sort_keys=True) for r in rows)),
        }

    C["provenance_pilot_rows"] = prov_counts(pilots)
    C["provenance_synthetic_rows"] = prov_counts(synthetic)

    after = {k: sha(v) for k, v in P.items()}
    after.update({"results-v3safety.json": sha(res_safe_p), "results-v3.json": sha(res_v3_p),
                  "v3-safety seal": sha(a.safe_seal), "v3 seal": sha(a.v3_seal),
                  "cycle5 results-v3safety.json": sha(s104_res_p), "composition-2a.json": sha(comp_path)})
    checks["inputs_unchanged"] = before == after
    checks["gold_positives_371"] = len(gold_pos) == 371

    out = {
        "rule": "R-69 instruction 3 ($0 diagnosis addendum, read-only, counts only); no text-bearing key loaded; no id written",
        "cause_definition": {
            "object_primitive_under_0.5": "predicted stance is one the class can fire under (or the class has no stance constraint), but the binary primitives required for that stance are not all on",
            "stance_outside_class_stances": "at least one alternative has all required binary primitives on, but the predicted stance is not a stance that fires the class",
            "both": "no alternative has all required binary primitives on, and the predicted stance is outside the class's stances",
            "mention_suppression": "the class rule would otherwise match, but stance describes plus is_mention_not_use suppresses every class",
            "margin_bands": "exclusive bands of R-67 instruction 2: within 0.05, within 0.10, within 0.20, beyond 0.20, of the distance to 0.5",
            "binary_margin": "distance to 0.5 of the nearest required binary primitive that is under 0.5; if none is under 0.5, distance of the weakest required binary",
            "stance_gap": "when the predicted stance is outside the class stances: chosen-stance probability minus the highest probability among the class's allowed stances, banded the same way",
        },
        "a_v3_misses": A,
        "b_v3_positives": Btab,
        "c_pilot_rows": C,
        "checks": checks,
        "loaded_keys": LOADED_KEYS,
        "dropped_text_keys_at_load": {k: dict(v) for k, v in DROPPED.items()},
        "input_shas": before,
    }
    blob = json.dumps(out, indent=1, sort_keys=False) + "\n"
    # no id leakage: ids contain ':' 
    Path(a.out).write_text(blob)
    print("WROTE", a.out, sha(a.out))
    print("CHECKS", json.dumps(checks))
    print("GOLD", len(gold_pos))
    for label in A:
        print("A", label, A[label]["miss_pairs"], json.dumps(A[label]["cause_totals"]))
    for label in C["models"]:
        print("C", label, C["models"][label]["pilot_class_misses"], json.dumps(C["models"][label]["cause_counts"]))


if __name__ == "__main__":
    main()
