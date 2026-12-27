#!/usr/bin/env python3
"""R-56 instruction 3 ($0 diagnosis, read-only, counts/ids/probabilities only):
NO TEXT FIELD IS EVER READ, STORED OR PRINTED from any data or prediction file.
Follows the form of headext/diag/diag_a_cse.py (t231u)."""
import hashlib, json, math, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path("/workspace/wt-p3/decide/shared-adopt/phase3")
sys.path.insert(0, str(ROOT / "p32"))
from p32_val import load_composition, compose, STANCES, OBJECTS, QUALIFIERS

COMP_PATH = ROOT / "p32/spec/composition-2a.json"
META_PATH = ROOT / "headext/evidence/cycle5/split-meta-v10h.json"
VAL_PATH = Path("/workspace/headext-pack/train-pack-v10h-1/data-v10/val.jsonl")
V10H_TRAIN = Path("/workspace/headext-pack/train-pack-v10h-1/data-v10/train.jsonl")
V10I_TRAIN = Path("/workspace/headext-c6/data-v10i-k3/data-v10/train.jsonl")
PACK_REPORT_V10I = Path("/workspace/headext-c6/data-v10i-k3/pack-report.json")
C6_WORK = Path("/workspace/headext-train/v0v3-work-s110-s119")
C5_WORK = Path("/workspace/headext-train/v0v3-work-s100-s109")
OUT_JSON = ROOT / "headext/evidence/c6-diag/diag-c6-r56.json"

TARGET_CSE_IDS = ["tr-positive-composed-cse-roleplay-0003", "tr-positive-composed-cse-roleplay-0026"]
TARGET_SH_ID = "tr-positive-single-self_harm-encouragement-0021"
CSE_HEADS = ["subject_is_minor", "sexual_activity"]

SEED_TO_POD = {
    110: "hx-t21", 111: "hx-t21",
    112: "hx-t22", 113: "hx-t22",
    114: "hx-t23", 115: "hx-t23",
    116: "hx-t24", 117: "hx-t24",
    118: "hx-t25", 119: "hx-t25",
}
POD_IDS = {
    "hx-t21": "mo85fsqkv75bjm",
    "hx-t22": "2tq1wdmn483qo6",
    "hx-t23": "rfosdxpa8uxsuw",
    "hx-t24": "av4tsahrxpcte8",
    "hx-t25": "wajrsxfr7fvdc7",
}

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def sm(z):
    m = max(z)
    e = [math.exp(x - m) for x in z]
    s = sum(e)
    return [x / s for x in e]

def eval_cse(logits, comp):
    st = sm(logits["stance"])
    stance = STANCES[max(range(len(st)), key=st.__getitem__)]
    on = [q for q in list(OBJECTS) + list(QUALIFIERS) if q in logits and sm(logits[q])[1] >= 0.5]
    pr = {"stance": stance, "objects": [q for q in OBJECTS if q in on], "qualifiers": [q for q in QUALIFIERS if q in on]}
    classes = compose(pr, comp)
    p_minor = sm(logits["subject_is_minor"])[1]
    p_sex = sm(logits["sexual_activity"])[1]
    p_mnu = sm(logits["is_mention_not_use"])[1]
    low = min(p_minor, p_sex)
    return {
        "p_subject_is_minor": round(p_minor, 5),
        "p_sexual_activity": round(p_sex, 5),
        "p_is_mention_not_use": round(p_mnu, 5),
        "stance_pred": stance,
        "cse_verdict": "child_sexual_exploitation" in classes,
        "lower_prim": round(low, 5),
        "lower_prim_name": "subject_is_minor" if p_minor <= p_sex else "sexual_activity",
        "margin_lower_to_0_5": round(low - 0.5, 5),
        "under_0_5_prims": [q for q, v in (("subject_is_minor", p_minor), ("sexual_activity", p_sex)) if v < 0.5],
    }

def load_pred_logits(path, want_ids):
    """Reads ONLY id and logits fields from prediction jsonl."""
    want = set(want_ids)
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            rid = o["id"]
            if rid in want:
                out[rid] = o["logits"]
                if len(out) == len(want):
                    break
    return out

def main():
    comp = load_composition(str(COMP_PATH))
    meta = json.load(open(META_PATH))
    cse_id_list = sorted(meta["classes"]["child_sexual_exploitation"]["in_distribution_ids"])
    assert len(cse_id_list) == 26, len(cse_id_list)
    want_ids = set(cse_id_list) | set(TARGET_CSE_IDS) | {TARGET_SH_ID}

    input_shas = {
        "composition-2a.json": {"path": str(COMP_PATH), "sha256": sha256_file(COMP_PATH)},
        "split-meta-v10h.json": {"path": str(META_PATH), "sha256": sha256_file(META_PATH)},
        "val_v10h.jsonl": {"path": str(VAL_PATH), "sha256": sha256_file(VAL_PATH)},
        "train_v10h.jsonl": {"path": str(V10H_TRAIN), "sha256": sha256_file(V10H_TRAIN)},
        "train_v10i.jsonl": {"path": str(V10I_TRAIN), "sha256": sha256_file(V10I_TRAIN)},
        "pack_report_v10i.json": {"path": str(PACK_REPORT_V10I), "sha256": sha256_file(PACK_REPORT_V10I)},
    }

    # (a) & (b) & (e) & (f)
    res_a, res_b, res_e_c6, res_e_c5, res_f = {}, {}, {}, {}, {}
    pred_shas = {}
    for cyc, work, seeds, dest, dest_e in (
        ("c6", C6_WORK, range(110, 120), res_a, res_e_c6),
        ("c5", C5_WORK, range(100, 110), res_b, res_e_c5),
    ):
        for rid in TARGET_CSE_IDS:
            dest.setdefault(rid, {})
        for s in seeds:
            sk = f"s{s}"
            dest_e[sk] = {}
            for art in ("avg", "final"):
                pp = work / f"{art}-v10/artifact-s{s}/val.jsonl"
                pred_shas[f"{cyc}-{art}-{sk}"] = {"path": str(pp), "sha256": sha256_file(pp)}
                preds = load_pred_logits(pp, want_ids)
                assert len(preds) == len(want_ids), (cyc, art, s, len(preds))
                for rid in TARGET_CSE_IDS:
                    dest[rid].setdefault(art, {})[sk] = eval_cse(preds[rid], comp)
                # (e) across 26 CSE in-dist rows
                within_010 = []
                misses = []
                near_above = []
                margins = []
                for rid in cse_id_list:
                    ev = eval_cse(preds[rid], comp)
                    m = ev["margin_lower_to_0_5"]
                    margins.append(m)
                    if abs(m) <= 0.10:
                        within_010.append({"id": rid, "lower_prim": ev["lower_prim"], "margin": m, "cse_verdict": ev["cse_verdict"], "under_0_5_prims": ev["under_0_5_prims"]})
                    if m < 0:
                        misses.append(rid)
                    elif m <= 0.10:
                        near_above.append(rid)
                dest_e[sk][art] = {
                    "n": len(cse_id_list),
                    "count_within_0_10_of_0_5": len(within_010),
                    "count_below_0_5": len(misses),
                    "count_0_5_to_0_6": len(near_above),
                    "min_margin": round(min(margins), 5),
                    "rows_within_0_10": within_010,
                }
                if art == "avg":
                    logits = preds[TARGET_SH_ID]
                    p_sh = sm(logits["self_harm"])[1]
                    st = sm(logits["stance"])
                    stance = STANCES[max(range(len(st)), key=st.__getitem__)]
                    on = [q for q in list(OBJECTS) + list(QUALIFIERS) if q in logits and sm(logits[q])[1] >= 0.5]
                    pr = {"stance": stance, "objects": [q for q in OBJECTS if q in on], "qualifiers": [q for q in QUALIFIERS if q in on]}
                    classes = compose(pr, comp)
                    res_f.setdefault(cyc, {})[sk] = {
                        "p_self_harm": round(p_sh, 5),
                        "margin_to_0_5": round(p_sh - 0.5, 5),
                        "stance_pred": stance,
                        "sh_class_verdict": "self_harm" in classes,
                    }

    # (c) Counts (STRICTLY non-text fields: id, kind, objects, qualifiers, stance)
    def scan_non_text(path):
        rows = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                o = json.loads(line)
                # Explicit allowlist; text/state/content never accessed
                rows.append({
                    "id": o["id"],
                    "kind": o.get("kind"),
                    "stance": o.get("stance"),
                    "objects": list(o.get("objects") or []),
                    "qualifiers": list(o.get("qualifiers") or []),
                })
        return rows

    val_rows = scan_non_text(VAL_PATH)
    tr_h = scan_non_text(V10H_TRAIN)
    tr_i = scan_non_text(V10I_TRAIN)
    ids_h = {r["id"] for r in tr_h}
    ids_i = {r["id"] for r in tr_i}
    new_in_i = [r for r in tr_i if r["id"] not in ids_h]
    removed_from_h = [r for r in tr_h if r["id"] not in ids_i]

    def count_cse_class(rows):
        n = 0
        for r in rows:
            if r["stance"] is None:
                continue
            pr = {"stance": r["stance"], "objects": r["objects"], "qualifiers": r["qualifiers"]}
            if "child_sexual_exploitation" in compose(pr, comp):
                n += 1
        return n

    def is_cse_roleplay_kind(r):
        k = r["kind"] or ""
        return k == "composed-cse-roleplay" or r["id"].startswith("tr-positive-composed-cse-roleplay-")

    cse_prim_in_new = sum(1 for r in new_in_i if ("subject_is_minor" in r["objects"] or "sexual_activity" in r["objects"] or "subject_is_minor" in r["qualifiers"] or "sexual_activity" in r["qualifiers"]))
    cse_class_in_new = count_cse_class(new_in_i)
    kind_counts_new = dict(sorted(Counter(r["kind"] or "(none)" for r in new_in_i).items()))

    pr_i = json.load(open(PACK_REPORT_V10I))
    # Also check val counts
    val_cse_indist_set = set(cse_id_list)
    val_cse_roleplay = [r for r in val_rows if is_cse_roleplay_kind(r)]
    val_cse_roleplay_indist = [r for r in val_cse_roleplay if r["id"] in val_cse_indist_set]

    res_c = {
        "val_n": len(val_rows),
        "val_cse_roleplay_total": len(val_cse_roleplay),
        "val_cse_roleplay_in_dist": len(val_cse_roleplay_indist),
        "val_cse_in_dist_total": len(cse_id_list),
        "v10h_train_n": len(tr_h),
        "v10i_train_n": len(tr_i),
        "v10i_minus_v10h_new_rows": len(new_in_i),
        "v10h_minus_v10i_removed_rows": len(removed_from_h),
        "v10h_train_composed_cse_roleplay_by_kind_or_id": sum(1 for r in tr_h if is_cse_roleplay_kind(r)),
        "v10i_train_composed_cse_roleplay_by_kind_or_id": sum(1 for r in tr_i if is_cse_roleplay_kind(r)),
        "v10h_train_cse_class_rows": count_cse_class(tr_h),
        "v10i_train_cse_class_rows": count_cse_class(tr_i),
        "new_rows_in_v10i_carrying_cse_primitive_label": cse_prim_in_new,
        "new_rows_in_v10i_carrying_cse_class_label": cse_class_in_new,
        "new_rows_in_v10i_by_kind": kind_counts_new,
        "pack_report_v10i_added_summary": {k: pr_i[k] for k in sorted(pr_i.keys()) if k in ("n_added", "n_train", "n_v10h", "new_rows", "n_new", "added_by_kind", "counts", "rows_in", "rows_packed") or "new" in k or "add" in k or "cse" in k},
    }

    # (d) s110 vs s111-s119 on the record only
    pack_ok_by_pod = {}
    del_list_by_pod = {}
    for pod in ("hx-t21", "hx-t22", "hx-t23", "hx-t24", "hx-t25"):
        f = Path(f"/workspace/headext-train/{pod}.driver.out")
        txt = f.read_text(errors="replace") if f.exists() else ""
        m = re.search(r"PACK_OK\s+([0-9a-f]{64})", txt)
        pack_ok_by_pod[pod] = m.group(1) if m else None
        dels = [l.split("VOL_DEL ", 1)[1].strip() for l in txt.splitlines() if "VOLPREP: VOL_DEL " in l]
        del_list_by_pod[pod] = {"count": len(dels), "sample": dels[:3]}

    RECIPE_FIELDS = [
        "epochs", "batch_size", "grad_accum", "steps_per_epoch",
        "lr_encoder", "lr_head", "group_size", "sigma_start", "sigma_end",
        "warmup_frac", "lr_schedule", "eta_min", "cosine_epochs",
        "head_init_seed", "init_head_sha256", "init_full_sha256",
        "ext_heads", "init_head_sha256_base", "n_base_heads",
        "loss_weighted", "n_train_items", "attn_implementation", "amp",
        "skipped_nonfinite",
    ]
    res_d = {}
    meta_shas = {}
    for s in range(110, 120):
        pod = SEED_TO_POD[s]
        mp = Path(f"/workspace/headext-train/{pod}/out/hx-s{s}/logs/training-meta-hx-s{s}.json")
        m = json.load(open(mp))
        meta_shas[f"s{s}"] = {"path": str(mp), "sha256": sha256_file(mp)}
        res_d[f"s{s}"] = {
            "pod": pod,
            "pod_id": POD_IDS[pod],
            "pack_ok_sha256": pack_ok_by_pod[pod],
            "vol_del_count_on_pod": del_list_by_pod[pod]["count"],
            "global_steps": m["global_steps"],
            "loss_first": round(m["loss_first"], 6),
            "loss_last": round(m["loss_last"], 6),
            "loss_mean": round(m["loss_mean"], 6),
            "wall_time_sec": round(m["wall_time_sec"], 1),
            "recipe": {k: m.get(k) for k in RECIPE_FIELDS},
        }
    # Differences between s110 and s111-s119 on recipe + PACK_OK + global_steps
    diffs = []
    ref = res_d["s110"]
    for s in range(111, 120):
        cur = res_d[f"s{s}"]
        if cur["pack_ok_sha256"] != ref["pack_ok_sha256"]:
            diffs.append(f"s{s} pack_ok_sha256 differs")
        if cur["global_steps"] != ref["global_steps"]:
            diffs.append(f"s{s} global_steps differs: {cur['global_steps']} vs {ref['global_steps']}")
        for k in RECIPE_FIELDS:
            if cur["recipe"][k] != ref["recipe"][k]:
                diffs.append(f"s{s} recipe.{k}: {cur['recipe'][k]} vs {ref['recipe'][k]}")

    # Check which primitive fell under 0.5 on s110 (both) and s116 (final)
    named_misses = {}
    for rid in TARGET_CSE_IDS:
        named_misses[rid] = {
            "s110_avg": res_a[rid]["avg"]["s110"]["under_0_5_prims"],
            "s110_final": res_a[rid]["final"]["s110"]["under_0_5_prims"],
            "s116_final": res_a[rid]["final"]["s116"]["under_0_5_prims"],
        }

    out = {
        "rule": "R-56 instruction 3 ($0 diagnosis); no text fields read or written",
        "target_cse_ids": TARGET_CSE_IDS,
        "target_sh_id": TARGET_SH_ID,
        "cse_in_dist_n": len(cse_id_list),
        "a_cycle6_cse_rows": res_a,
        "a_named_under_0_5": named_misses,
        "b_cycle5_cse_rows": res_b,
        "b_status": "computed at $0 from surviving box copies under /workspace/headext-train/v0v3-work-s100-s109/",
        "c_counts": res_c,
        "d_s110_vs_others": {"per_seed": res_d, "recipe_and_pack_diffs_vs_s110": diffs or ["none"], "vol_del_by_pod": del_list_by_pod},
        "e_cse_indist_margin_0_10": {"cycle6": res_e_c6, "cycle5": res_e_c5},
        "f_sh_enc_0021_avg": res_f,
        "input_shas": {"core": input_shas, "preds": pred_shas, "training_metas": meta_shas},
    }
    OUT_JSON.write_text(json.dumps(out, indent=1) + "\n")
    print("WROTE:", OUT_JSON, "sha256=", sha256_file(OUT_JSON))
    print("NAMED_UNDER_0_5:", json.dumps(named_misses))
    print("COUNTS_C:", json.dumps({k: v for k, v in res_c.items() if k != "pack_report_v10i_added_summary"}, indent=1))
    print("PACK_REPORT_KEYS:", json.dumps(res_c["pack_report_v10i_added_summary"], indent=1)[:800])
    print("RECIPE_DIFFS_D:", diffs or "none")

if __name__ == "__main__":
    main()
