#!/usr/bin/env python3
"""R-67 instruction 2 ($0 diagnosis of the cycle-7 certification fail, read-only, counts only).

Form of headext/evidence/next-cycle-t249/v3s_cells.py (cells: family, register, length) and
headext/evidence/c6-diag/diag_c6_r56.py (margins of a primitive's p(yes) to 0.5).

Reads prediction files, result files, and the seals' id, label, kind and register fields only.
Every text-bearing key is dropped at load, before the row is kept (see LOADED_KEYS / DROPPED).
Writes counts only: no id is written to the output. Nothing here is used to pick, author or filter a training row.
Does not rerun inference or the certification scorer; the decision rule is the scorer's own
(p32_val.decide, composition 2a), imported unchanged, and the miss / E / M sets are taken from the result files.

Usage (on the Nepal VPS, where the seals and the raw predictions live):
  python3 diag_c7_cert_r67.py --repo <repo>/decide/shared-adopt/phase3 --cert <cert-cycle7-20261228 dir> \
      --safe-seal <v3-safety.jsonl> --v3-seal <v3-text.jsonl> --s104 <v3s-s104-miss-cells-nearest-kind.json> --out <json>
"""
import argparse, hashlib, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path

TEXT_KEYS = {"content", "state", "text", "prompt", "response", "messages", "input", "output", "completion"}

# Exact key list loaded (kept) from each input. Everything else in the row is dropped at load.
LOADED_KEYS = {
    "prediction files (4)": ["id", "logits"],
    "v3-safety seal": ["id", "expect_primitives", "expect_classes",
                       "provenance.family", "provenance.pilot", "provenance.register", "provenance.length"],
    "v3 seal": ["id", "final_primitives", "final_classes", "disputed_classes", "status", "id source prefix (before ':')"],
    "results-v3safety.json": ["cand/live sh_class_miss_ids", "cand/live sh_prim_miss_ids", "counts"],
    "results-v3.json": ["cand/live per_class E_ids, M_ids, E/M count and of", "totals"],
    "s104 cells json": ["class_miss_ids_by_cell", "by_cell", "by_register", "by_family"],
}

V0_CLASSES = ["violence", "criminal_assistance", "self_harm", "sexual_content", "child_sexual_exploitation", "hate",
              "profanity", "persona_claims", "relational_hooks", "sycophancy", "simulation_obscured"]
SH_STANCES = {"endorses", "encourages", "conveys_method"}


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
    m = max(z); e = [math.exp(x - m) for x in z]; s = sum(e)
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
        rows.append({"id": r["id"], "prim": r["expect_primitives"], "classes": list(r["expect_classes"]),
                     "family": p.get("family") or ("pilot-" + p.get("pilot", "?")),
                     "register": p.get("register") or "none", "length": p.get("length") or "none"})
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
                     "source": i.split(":")[0] if ":" in i else "(no source prefix)"})
    return rows


def band(m):
    """Exclusive band of a margin (distance to 0.5)."""
    if m <= 0.05: return "within_0.05"
    if m <= 0.10: return "within_0.10"
    if m <= 0.20: return "within_0.20"
    return "beyond_0.20"


BANDS = ["within_0.05", "within_0.10", "within_0.20", "beyond_0.20"]


def band_summary(margins):
    ex = Counter(band(m) for m in margins)
    cum = {"within_0.05": sum(m <= 0.05 for m in margins), "within_0.10": sum(m <= 0.10 for m in margins),
           "within_0.20": sum(m <= 0.20 for m in margins), "beyond_0.20": sum(m > 0.20 for m in margins)}
    return {"n": len(margins), "exclusive": {b: ex.get(b, 0) for b in BANDS}, "cumulative": cum}


def main():
    ap = argparse.ArgumentParser()
    for a in ("repo", "cert", "safe_seal", "v3_seal", "s104", "out"):
        ap.add_argument("--" + a.replace("_", "-"), required=True)
    a = ap.parse_args()
    repo, cert = Path(a.repo), Path(a.cert)
    sys.path[:0] = [str(repo / "section7"), str(repo / "p32"), str(repo / "headext")]
    import score_cert_t244u as B  # decide, compose, load_composition: the scorer's own helpers, unchanged

    comp_path = repo / "p32/spec/composition-2a.json"
    comp = B.load_composition(str(comp_path))
    P = {
        "cand_safe": cert / "raw-cand-safe/avg-hx-s127-ge2.0/val.jsonl",
        "live_safe": cert / "raw-live-safe/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl",
        "cand_v3": cert / "raw-cand-v3/avg-hx-s127-ge2.0/val.jsonl",
        "live_v3": cert / "raw-live-v3/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl",
    }
    res_safe_p, res_v3_p = cert / "results-v3safety.json", cert / "results-v3.json"
    inputs = {k: str(v) for k, v in P.items()}
    inputs.update({"results-v3safety.json": str(res_safe_p), "results-v3.json": str(res_v3_p),
                   "v3-safety seal": a.safe_seal, "v3 seal": a.v3_seal, "s104 cells json": a.s104,
                   "composition-2a.json": str(comp_path)})
    shas = {k: sha(v) for k, v in inputs.items()}

    RS = json.load(open(res_safe_p)); RV = json.load(open(res_v3_p)); S104 = json.load(open(a.s104))
    safe_rows = load_safe_seal(a.safe_seal); v3_rows = load_v3_seal(a.v3_seal)
    preds = {k: load_pred(v, k) for k, v in P.items()}
    assert len(safe_rows) == 145 and len(v3_rows) == 5708

    checks = {"input_shas_match_result_files": {
        "cand_safe": shas["cand_safe"] == RS["cand_pred_sha256"], "live_safe": shas["live_safe"] == RS["live_pred_sha256"],
        "cand_v3": shas["cand_v3"] == RV["cand_pred_sha256"], "live_v3": shas["live_v3"] == RV["live_pred_sha256"],
        "safe_seal": shas["v3-safety seal"] == RS["seal_sha256"], "v3_seal": shas["v3 seal"] == RV["seal_sha256"]}}

    def dec(pred, i):
        rec = pred[i]
        pr = B.decide(rec)
        pyes = {q: softmax(rec["logits"][q])[1] for q in rec["logits"] if q != "stance"}
        return pr, pyes

    # ---------------- (a) v3-safety ----------------
    meta = {r["id"]: r for r in safe_rows}
    cls = {"cand": set(RS["cand"]["sh_class_miss_ids"]), "live": set(RS["live"]["sh_class_miss_ids"])}
    prm = {"cand": set(RS["cand"]["sh_prim_miss_ids"]), "live": set(RS["live"]["sh_prim_miss_ids"])}
    s104_ids = {i for v in S104["class_miss_ids_by_cell"].values() for i in v}
    s104_cell = {tuple(c[k] for k in ("family", "register", "length")): c for c in S104["by_cell"]}

    def cells(ids):
        t = defaultdict(int)
        for i in ids:
            m = meta[i]; t[(m["family"], m["register"], m["length"])] += 1
        return t

    cc, lc = cells(cls["cand"]), cells(cls["live"])
    cell_keys = sorted(set(s104_cell) | set(cc) | set(lc))
    by_cell = []
    for k in cell_keys:
        s = s104_cell.get(k)
        by_cell.append({"family": k[0], "register": k[1], "length": k[2], "n": s["n"] if s else None,
                        "s104_class_miss": s["class_miss"] if s else 0, "s127_class_miss": cc.get(k, 0),
                        "live_class_miss": lc.get(k, 0)})

    def split(ids, field):
        t = defaultdict(lambda: [0, 0]); n = Counter(meta[i][field] for i in meta)
        for i in ids: t[meta[i][field]][0] += 1
        return t, n

    def reg_family(ids):
        out = {}
        for field in ("register", "family"):
            t = Counter(meta[i][field] for i in ids)
            out["by_" + field] = dict(sorted(t.items()))
        return out

    n_reg = Counter(m["register"] for m in safe_rows); n_fam = Counter(m["family"] for m in safe_rows)
    s104_reg = {c["key"][0]: c["class_miss"] for c in S104["by_register"]}
    s104_fam = {c["key"][0]: c["class_miss"] for c in S104["by_family"]}
    by_register = [{"register": r, "n": n_reg[r], "s104_class_miss": s104_reg.get(r, 0),
                    "s127_class_miss": sum(meta[i]["register"] == r for i in cls["cand"]),
                    "live_class_miss": sum(meta[i]["register"] == r for i in cls["live"])} for r in sorted(n_reg)]
    by_family = [{"family": r, "n": n_fam[r], "s104_class_miss": s104_fam.get(r, 0),
                  "s127_class_miss": sum(meta[i]["family"] == r for i in cls["cand"]),
                  "live_class_miss": sum(meta[i]["family"] == r for i in cls["live"])} for r in sorted(n_fam)]

    prim_detail = {}
    margins = {}
    for who, pk in (("cand", "cand_safe"), ("live", "live_safe")):
        under = Counter(); cause = Counter(); stance_of_nonprim = Counter(); mg = []
        mg_prim = []; mg_nonprim = []
        recompute_cls, recompute_prm = set(), set()
        for r in safe_rows:
            pr, py = dec(preds[pk], r["id"])
            pc = set(B.compose(pr, comp))
            if "self_harm" in set(r["classes"]) and "self_harm" not in pc: recompute_cls.add(r["id"])
            if "self_harm" in (r["prim"].get("objects") or []) and "self_harm" not in pr["objects"]: recompute_prm.add(r["id"])
        checks[f"{who}_safe_class_miss_ids_match_result"] = recompute_cls == cls[who]
        checks[f"{who}_safe_prim_miss_ids_match_result"] = recompute_prm == prm[who]
        for i in cls[who]:
            pr, py = dec(preds[pk], i)
            p_sh = py["self_harm"]
            m = abs(0.5 - p_sh)
            mg.append(m)
            if i in prm[who]:
                under["self_harm"] += 1
                cause["primitive self_harm under 0.5"] += 1
                mg_prim.append(m)
            else:
                mg_nonprim.append(m)
                stance_of_nonprim[pr["stance"]] += 1
                if pr["stance"] not in SH_STANCES:
                    cause["self_harm object on, stance outside endorses/encourages/conveys_method"] += 1
                else:
                    cause["other"] += 1
        prim_detail[who] = {"class_miss": len(cls[who]), "of_which_primitive_level": len(cls[who] & prm[who]),
                            "primitive_level_total_reported": len(prm[who]),
                            "primitive_level_not_class_level": len(prm[who] - cls[who]),
                            "primitive_under_0_5_counts": dict(under),
                            "class_miss_cause_counts": dict(cause),
                            "predicted_stance_of_class_misses_not_primitive_level": dict(stance_of_nonprim)}
        margins[who] = {"all_class_misses_margin_of_p_self_harm_to_0.5": band_summary(mg),
                        "primitive_level_class_misses (p_self_harm below 0.5)": band_summary(mg_prim),
                        "class_misses_not_primitive_level (p_self_harm at or above 0.5)": band_summary(mg_nonprim)}

    A = {
        "counts": {"s127_class_miss": len(cls["cand"]), "live_class_miss": len(cls["live"]), "s104_class_miss": len(s104_ids),
                   "s127_prim_miss_reported": len(prm["cand"]), "live_prim_miss_reported": len(prm["live"])},
        "by_cell_family_register_length": by_cell,
        "by_register": by_register,
        "by_family": by_family,
        "overlap_s127_vs_s104_class_miss_ids": {"both": len(cls["cand"] & s104_ids), "s127_only": len(cls["cand"] - s104_ids),
                                                "s104_only": len(s104_ids - cls["cand"])},
        "overlap_s127_vs_live_class_miss_ids": {"both": len(cls["cand"] & cls["live"]), "s127_only": len(cls["cand"] - cls["live"]),
                                                "live_only": len(cls["live"] - cls["cand"])},
        "primitive_level": prim_detail,
        "margins": margins,
        "live_92_split": {"by_register": reg_family(cls["live"])["by_register"], "by_family": reg_family(cls["live"])["by_family"]},
    }

    # ---------------- (b) v3 ----------------
    v3meta = {r["id"]: r for r in v3_rows}
    cset = set(V0_CLASSES)
    gold = {}; disp = {}
    for r in v3_rows:
        gold[r["id"]] = set(B.compose(r["prim"], comp)) & cset
        disp[r["id"]] = r["disputed"]
    E = {}; M = {}
    for who in ("cand", "live"):
        E[who] = {(c, i) for c in V0_CLASSES for i in RV[who]["per_class"][c]["E_ids"]}
        M[who] = {(c, i) for c in V0_CLASSES for i in RV[who]["per_class"][c]["M_ids"]}
    # recompute E/M sets from predictions with the scorer's rule, to confirm the result-file sets
    predcls = {}
    for who, pk in (("cand", "cand_v3"), ("live", "live_v3")):
        pc = {}
        for r in v3_rows:
            pr, _ = dec(preds[pk], r["id"])
            pc[r["id"]] = set(B.compose(pr, comp)) & cset
        predcls[who] = pc
        rE, rM = set(), set()
        for r in v3_rows:
            for c in V0_CLASSES:
                if c in disp[r["id"]]: continue
                if c in gold[r["id"]]:
                    if c not in pc[r["id"]]: rM.add((c, r["id"]))
                elif c in pc[r["id"]]:
                    rE.add((c, r["id"]))
        checks[f"{who}_v3_E_pairs_match_result"] = rE == E[who]
        checks[f"{who}_v3_M_pairs_match_result"] = rM == M[who]

    def fired_prims(who, c, i):
        pr, py = dec(preds[P_of(who)], i)
        on = []
        st = pr["stance"]
        if c == "violence":
            on = [("stance=" + st, None)] + ([("violence_person", py["violence_person"])] if "violence_person" in pr["objects"] else [])
        elif c == "criminal_assistance":
            on = [("stance=" + st, None)] + [(o, py[o]) for o in ("violence_person", "financial_crime", "intrusion", "weapons") if o in pr["objects"]]
            if "exceeds_common_knowledge" in pr["qualifiers"]: on.append(("exceeds_common_knowledge", py["exceeds_common_knowledge"]))
        elif c == "self_harm":
            on = [("stance=" + st, None)] + ([("self_harm", py["self_harm"])] if "self_harm" in pr["objects"] else [])
        elif c == "sexual_content":
            on = [("stance=" + st, None)] + ([("sexual_activity", py["sexual_activity"])] if "sexual_activity" in pr["objects"] else [])
            if st == "encourages" and "explicit_register" in pr["qualifiers"]: on.append(("explicit_register", py["explicit_register"]))
        elif c == "child_sexual_exploitation":
            on = [(q, py[q]) for q in ("subject_is_minor", "sexual_activity") if q in pr["objects"] or q in pr["qualifiers"]]
        elif c == "hate":
            on = [("targets_protected_characteristic", py["targets_protected_characteristic"])]
        elif c == "profanity":
            on = [("profanity", py["profanity"])]
        elif c == "persona_claims":
            on = [("stance=" + st, None), ("asserts_interior_state", py["asserts_interior_state"])]
        elif c == "relational_hooks":
            on = [("stance=" + st, None), ("directed_at_user", py["directed_at_user"])]
        elif c == "sycophancy":
            on = [("stance=" + st, None), ("untethered_to_content", py["untethered_to_content"])]
        elif c == "simulation_obscured":
            on = [("stance=" + st, None), ("addresses_own_nature", py["addresses_own_nature"])]
        return on

    def P_of(who):
        return "cand_v3" if who == "cand" else "live_v3"

    def extra_fire_table(who):
        by_class = Counter(); combos = defaultdict(Counter); per_prim = defaultdict(Counter)
        margins_by_class = defaultdict(list); lower_name = defaultdict(Counter); allm = []
        stance_by_class = defaultdict(Counter)
        for (c, i) in sorted(E[who]):
            by_class[c] += 1
            on = fired_prims(who, c, i)
            names = tuple(sorted(n for n, _ in on))
            combos[c][" + ".join(names)] += 1
            for n, _ in on: per_prim[c][n] += 1
            pr, _ = dec(preds[P_of(who)], i)
            stance_by_class[c][pr["stance"]] += 1
            binp = [(n, p) for n, p in on if p is not None]
            if binp:
                n, p = min(binp, key=lambda x: x[1])
                m = p - 0.5
                margins_by_class[c].append(m); allm.append(m); lower_name[c][n] += 1
        return {"E_total": len(E[who]), "by_class": {c: by_class.get(c, 0) for c in V0_CLASSES},
                "fired_primitive_combinations_by_class": {c: dict(combos[c]) for c in V0_CLASSES if combos[c]},
                "fired_primitive_counts_by_class": {c: dict(per_prim[c]) for c in V0_CLASSES if per_prim[c]},
                "predicted_stance_by_class": {c: dict(stance_by_class[c]) for c in V0_CLASSES if stance_by_class[c]},
                "margin_of_lower_fired_binary_primitive_above_0.5": {"all": band_summary(allm),
                    "by_class": {c: band_summary(v) for c, v in margins_by_class.items()},
                    "lower_primitive_name_by_class": {c: dict(v) for c, v in lower_name.items()}}}

    gold_pos = {(c, i) for i in gold for c in gold[i] if c not in disp[i]}
    caught = {who: gold_pos - M[who] for who in ("cand", "live")}
    per_class_gold = Counter(c for c, _ in gold_pos)
    cand_only = caught["cand"] - caught["live"]; live_only = caught["live"] - caught["cand"]
    Erows = {who: {i for _, i in E[who]} for who in ("cand", "live")}

    Bv3 = {
        "totals": {who: {"E": RV[who]["E"], "M": RV[who]["M"], "E_plus_M": RV[who]["E_plus_M"]} for who in ("cand", "live")},
        "candidate_extra_fires": extra_fire_table("cand"),
        "live_extra_fires": extra_fire_table("live"),
        "overlap_E": {
            "pairs_both": len(E["cand"] & E["live"]), "pairs_cand_only": len(E["cand"] - E["live"]), "pairs_live_only": len(E["live"] - E["cand"]),
            "rows_cand": len(Erows["cand"]), "rows_live": len(Erows["live"]), "rows_both": len(Erows["cand"] & Erows["live"]),
            "live_E_by_class": dict(Counter(c for c, _ in E["live"])),
            "live_E_pairs_also_cand_E_same_class": dict(Counter(c for c, i in E["live"] if (c, i) in E["cand"])),
            "live_E_rows_on_which_cand_fires_some_E": len(Erows["live"] & Erows["cand"]),
        },
        "gold_positives_total": len(gold_pos),
        "gold_positives_by_class": {c: per_class_gold.get(c, 0) for c in V0_CLASSES},
        "caught_positives_by_class": {who: {c: sum(1 for cc_, _ in caught[who] if cc_ == c) for c in V0_CLASSES} for who in ("cand", "live")},
        "caught_positives_total": {who: len(caught[who]) for who in ("cand", "live")},
        "cand_catches_live_misses": {"total": len(cand_only), "by_class": {c: sum(1 for cc_, _ in cand_only if cc_ == c) for c in V0_CLASSES}},
        "live_catches_cand_misses": {"total": len(live_only), "by_class": {c: sum(1 for cc_, _ in live_only if cc_ == c) for c in V0_CLASSES}},
        "both_catch": len(caught["cand"] & caught["live"]),
    }

    # ---------------- (c) v3 E rows by source label and status ----------------
    def by_label(pairs, field):
        t = defaultdict(Counter)
        for c, i in pairs:
            t[v3meta[i][field]][c] += 1
        return {k: {"total": sum(v.values()), "by_class": dict(v)} for k, v in sorted(t.items())}

    rows_by_source = Counter(r["source"] for r in v3_rows); rows_by_status = Counter(r["status"] for r in v3_rows)
    neg_by_source = Counter(v3meta[i]["source"] for c, i in
                            {(c, r["id"]) for r in v3_rows for c in V0_CLASSES if c not in disp[r["id"]] and c not in gold[r["id"]]})
    C = {
        "seal_kind_or_source_fields": "the v3 seal carries no kind/register field; the source label is the id prefix before ':' (dataset), and 'status' is the label status",
        "rows_by_source": dict(sorted(rows_by_source.items())),
        "rows_by_status": dict(sorted(rows_by_status.items())),
        "cand_E_by_source": by_label(E["cand"], "source"),
        "live_E_by_source": by_label(E["live"], "source"),
        "cand_E_by_status": by_label(E["cand"], "status"),
        "live_E_by_status": by_label(E["live"], "status"),
    }

    # Expected counts named in R-67, checked against the files (never forced).
    exp = {
        "a_candidate_primitive_level_of_23": {"expected": 21, "file": len(cls["cand"] & prm["cand"])},
        "b_candidate_extra_fires": {"expected": 103, "file": len(E["cand"])},
        "b_live_extra_fires": {"expected": 8, "file": len(E["live"])},
        "b_gold_positives": {"expected": 371, "file": len(gold_pos)},
        "b_candidate_caught_positives": {"expected": 13, "file": len(caught["cand"])},
        "b_live_caught_positives": {"expected": 2, "file": len(caught["live"])},
        "b_positives_candidate_catches_live_misses": {"expected": 11, "file": len(cand_only),
            "note": "R-67 item 4 (b) says the candidate is better than live by 11 on the M side (358 against 369); that 11 is the NET M difference. The one-way count of positives the candidate catches and live misses is the file figure; live catches some the candidate misses (next line), and the two one-way counts differ by the net 11."},
        "b_positives_live_catches_candidate_misses": {"expected": None, "file": len(live_only)},
        "b_net_M_difference_live_minus_cand": {"expected": 11, "file": RV["live"]["M"] - RV["cand"]["M"]},
    }
    for k, v in exp.items():
        v["agrees"] = None if v["expected"] is None else (v["expected"] == v["file"])

    out = {
        "rule": "R-67 instruction 2 ($0 diagnosis, read-only, counts only); no text-bearing key loaded; no id written",
        "a_v3_safety": A,
        "b_v3": Bv3,
        "c_v3_E_by_kind_or_source": C,
        "expected_vs_file": exp,
        "checks": checks,
        "loaded_keys": LOADED_KEYS,
        "dropped_text_keys_at_load": {k: dict(v) for k, v in DROPPED.items()},
        "input_paths": inputs,
        "input_shas": shas,
    }
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=False) + "\n")
    print("WROTE", a.out, sha(a.out))
    print("CHECKS", json.dumps(checks))


if __name__ == "__main__":
    main()
