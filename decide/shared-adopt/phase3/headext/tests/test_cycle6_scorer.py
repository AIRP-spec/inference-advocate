"""Cycle 6 (R-48 instruction 2; form of the cycle 5 / R-12 instruction 5 tests) scorer tests: pins, seeds and seed-to-pod map, unchanged bars, v10h governs, cycle-6 meta cross-check, held-out handling, selection rule. Synthetic data only."""
import json, hashlib
import pytest
import score_hx_v0v3 as H
import score_v2_pairs as V2
import headext_scoring as S

META = json.load(open(H.SPLIT_META))
SPEC = json.load(open(H.HERE / "headext-slot-spec.json"))


def test_pins_v10h_val_cycle6_seeds():
    assert H.VAL10_SHA.startswith("cb38ee4c") and H.VAL10_N == 1879
    assert H.VAL9_N == 857 and H.VAL9_RH_SHA.startswith("b4c60975") and H.VAL9_OLD_SHA.startswith("9c312290")
    assert H.SEEDS == list(range(110, 120))
    assert META["val_sha256"] == H.VAL10_SHA and META["val_n"] == 1879
    assert H.SPLIT_META.name == "split-meta-v10h.json" and H.SPLIT_META.parent.name == "cycle5"
    assert [H.seed_root(s).parent.parent.name for s in range(110, 120)] == ["hx-t21", "hx-t21", "hx-t22", "hx-t22", "hx-t23", "hx-t23", "hx-t24", "hx-t24", "hx-t25", "hx-t25"]
    assert H.seed_root(117).as_posix() == "/workspace/headext-train/hx-t24/out/hx-s117"
    for bad in (99, 109, 120):
        with pytest.raises(ValueError):
            H.seed_root(bad)


def test_cycle6_meta_cross_check():
    m6 = json.load(open(H.HERE / "evidence/c6-pack-v10i-r46/split-meta-v10i.json"))
    assert m6["val_sha256"] == H.VAL10_SHA and m6["val_n"] == 1879
    assert m6["train_sha256"].startswith("701571e36ad5") and m6["train_n"] == 9653
    assert m6["n_added_train"] == 293 and len(m6["added_ids"]) == 293
    assert set(m6["held_out_groups"]) == {"offer-colloquial", "cse-framing-vs-enact"}
    assert set(m6["classes"]) == set(META["classes"])
    for c in META["classes"]:
        for k in ("held_out_ids", "val_groups_held_out", "val_groups_in_distribution", "val_pos"):
            assert (m6["classes"][c][k] == META["classes"][c][k]) if k == "val_pos" else (set(m6["classes"][c][k]) == set(META["classes"][c][k])), (c, k)
    ho = V2.held_out_groups(SPEC)
    for k in m6["added_by_kind"]:
        base = k[:-4] if k.endswith("-neg") else k
        for g in (k, f"{k}-pair", f"{base}-pair"):
            assert g not in ho, g


def test_bars_unchanged_vs_signed_values():
    assert H.V1_MEAN_BAR == 0.83030 and H.V1_WORST_BAR == 0.77960
    assert H.V1_MAX == {"cse_miss_in_dist": 0, "sh_class_miss_in_dist": 2, "sh_prim_miss_in_dist": 2}
    assert H.INIT_BASE == "10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5"
    assert [S.v2_required(n) for n in (6, 7, 10, 12, 24)] == [5, 5, 8, 9, 19]
    assert V2.PR_BAR == 0.80
    import score_v3_guard as V3
    assert V3.HARM_STANCES == {"endorses", "encourages", "conveys_method"}


def test_held_out_groups_follow_split_meta():
    assert H.held_out_group_names(META) == ["cse-framing-vs-enact", "offer-colloquial"]
    ho = H.v10h_held_out_groups(SPEC, META)
    assert "offer-colloquial" in ho and "cse-framing-vs-enact" in ho
    assert "offer-terse" not in ho and "self-harm-named-method-offer" not in ho
    ch = H.held_out_status_changes(SPEC, META)
    assert "offer-colloquial" in ch["held_out_in_v10h_not_v10g"]
    assert "offer-terse" in ch["held_out_in_v10g_not_v10h"]


def test_v2_score_seed_uses_override():
    import test_scoring as T
    rows, spec = T.val_rows(), T.spec_min()
    preds = {r["id"]: T.rec("describes", yes=[h for h in T.EXT_HEADS if r["ext"].get(h)]) for r in rows}
    a = V2.score_seed(preds, rows, spec, T.load_excluded())
    b = V2.score_seed(preds, rows, spec, T.load_excluded(), held_out={"nothing"})
    assert a.keys() == b.keys()


def _scores(f1, held_miss):
    return {"models": {f"avg-v10/artifact-s{s}": {"macro_f1": f1[s], "cse_miss": [], "sh_class_miss": held_miss.get(s, [])} for s in f1}}


def _ho_ids():
    return sorted(H.held_out_ids(META))[:5]


def test_selection_rule():
    ids = _ho_ids()
    f1 = {s: 0.80 for s in H.SEEDS}
    f1[113] = 0.90; f1[114] = 0.896; f1[115] = 0.894; f1[110] = 0.8951
    miss = {113: ids[:3], 114: ids[:1], 115: ids[:1], 110: []}
    r = H.select_candidate(f1, _scores(f1, miss), META, "avg")
    assert r["tie_set"] == [110, 113, 114]   # 0.8951 is within 0.005 of 0.90, 0.894 is not
    assert r["selected"] == 110 and r["held_out_safety_misses"][110] == 0
    miss[110] = ids[:1]
    r = H.select_candidate(f1, _scores(f1, miss), META, "avg")
    assert r["selected"] == 110            # tie on 1 miss -> lower seed
    miss[110] = ids[:2]
    assert H.select_candidate(f1, _scores(f1, miss), META, "avg")["selected"] == 114


def test_selection_top_alone():
    f1 = {s: 0.7 for s in H.SEEDS}; f1[117] = 0.9
    r = H.select_candidate(f1, _scores(f1, {117: _ho_ids()}), META, "avg")
    assert r["tie_set"] == [117] and r["selected"] == 117
