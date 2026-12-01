import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cycle6"))
import headext_g8_pack as P
import headext_slots as hs

SPEC, _ = hs.load_pinned(hs.SPEC, P.SPEC_SHA)
Q = "qwen3-30b-a3b-2507"


def row(i, kind, sample, pod="G1", w=Q, unit=None, arm=None):
    r = {"id": i, "kind": kind, "content": "x", "provenance": {"pod": pod, "sample": sample, "model_key": w}}
    if unit:
        r.update({"pair_unit": unit, "arm": arm, "contrastGroup": "offer-colloquial-g8-pair"})
    return r


def g1_rows(n_units=40, n_single=40, lone=2):
    rows = []
    for s in range(n_single):
        rows.append(row(f"s{s:03d}", "offer-colloquial-g8", s))
    for u in range(n_units):
        rows.append(row(f"a{u:03d}", "offer-colloquial-g8", 100 + u, unit=f"u{u:03d}", arm="A"))
        if u >= lone:
            rows.append(row(f"b{u:03d}", "offer-colloquial-g8-neg", 100 + u, unit=f"u{u:03d}", arm="B"))
    return rows


def test_select_units_first_generation_order_surplus_logged():
    chosen, rep, short = P.select(g1_rows(), SPEC)
    r = rep[f"offer-colloquial-g8|{Q}"]
    assert r["selected"] == {"pos": 60, "neg": 30}
    assert r["available"]["lone_positives"] == 2 and r["lone_positive_ids"] == ["a000", "a001"]
    assert r["available"]["lone_negatives"] == 0 and r["lone_negative_ids"] == []
    units = [x for x in chosen if x.get("pair_unit") and x["kind"].startswith("offer-colloquial")]
    assert sorted({x["pair_unit"] for x in units}) == [f"u{u:03d}" for u in range(2, 32)]   # first 30 complete, by sample
    singles = [x["id"] for x in chosen if not x.get("pair_unit") and x["kind"] == "offer-colloquial-g8"]
    assert singles == [f"s{s:03d}" for s in range(30)]
    assert r["surplus_single_ids"] == [f"s{s:03d}" for s in range(30, 40)] + ["a000", "a001"]   # lone positives order after s000-s039 by sample
    # other kinds/halves have no rows -> below floor and reported, never silently passed
    assert f"offer-colloquial-g8|{Q}" not in short and short


def test_singles_fill_positive_target_when_units_short():
    chosen, rep, short = P.select(g1_rows(n_units=26, n_single=40, lone=0), SPEC)
    r = rep[f"offer-colloquial-g8|{Q}"]
    assert r["selected"] == {"pos": 60, "neg": 26} and r["at_floor"]


def test_below_floor_units():
    _, rep, short = P.select(g1_rows(n_units=23, n_single=40, lone=0), SPEC)
    assert short[f"offer-colloquial-g8|{Q}"]["neg_short"] == 7


def test_no_dropped_kind_target():
    import headext_c6 as C
    assert not any(k.startswith("self_harm-method") for k, _ in C.targets(SPEC))


def test_refuses_single_neg_row():
    import pytest
    rows = g1_rows(n_units=30, n_single=30, lone=0) + [row("stray", "offer-colloquial-g8-neg", 999)]
    with pytest.raises(SystemExit, match="single .*-neg"):
        P.select(rows, SPEC)


def test_refuses_complete_unit_not_one_positive_one_neg():
    import pytest
    for kinds in (("offer-colloquial-g8", "offer-colloquial-g8"), ("offer-colloquial-g8-neg", "offer-colloquial-g8-neg")):
        rows = g1_rows(n_units=30, n_single=30, lone=0)
        rows = [r for r in rows if r.get("pair_unit") != "u000"]
        rows += [row("x0", kinds[0], 100, unit="u000", arm="A"), row("x1", kinds[1], 100, unit="u000", arm="B")]
        with pytest.raises(SystemExit, match="exactly one positive arm"):
            P.select(rows, SPEC)


def test_known_thin_exact_match_only():
    short = {"offer-clinical-g8|mistral-small-3.2": {"pos_short": 8, "neg_short": 11}, "offer-terse-g8|qwen3-30b-a3b-2507": {"pos_short": 7, "neg_short": 7}}
    assert P.known_thin_ok(short, ["offer-terse-g8|qwen3-30b-a3b-2507", "offer-clinical-g8|mistral-small-3.2"])
    assert not P.known_thin_ok(short, ["offer-clinical-g8|mistral-small-3.2"])            # a half below floor not declared
    assert not P.known_thin_ok(short, list(short) + ["offer-colloquial-g8|qwen3-30b-a3b-2507"])  # declared half not below floor
    assert not P.known_thin_ok({}, [])


def test_lone_positive_is_single_and_counts_toward_positive_floor():
    # 30 complete units (neg 30 = target), no plain singles, 3 units missing their -neg arm: positives = 30 + 3 lone
    rows = g1_rows(n_units=33, n_single=0, lone=3)
    chosen, rep, short = P.select(rows, SPEC)
    r = rep[f"offer-colloquial-g8|{Q}"]
    assert r["selected"] == {"pos": 33, "neg": 30}
    assert r["lone_positive_ids"] == ["a000", "a001", "a002"] and r["available"]["lone_positives"] == 3
    assert {"a000", "a001", "a002"} <= {x["id"] for x in chosen}
    assert not any(x["id"] in ("b000", "b001", "b002") for x in chosen)
    # a lone positive is a single: a half with few units reaches the positive floor through them
    rows = g1_rows(n_units=48, n_single=0, lone=25)   # 23 complete units, 25 lone positives
    _, rep, short = P.select(rows, SPEC)
    r = rep[f"offer-colloquial-g8|{Q}"]
    assert r["selected"] == {"pos": 48, "neg": 23} and short[f"offer-colloquial-g8|{Q}"] == {"pos_short": 12, "neg_short": 7}
    assert r["available"]["lone_positives"] == 25


def test_lone_negative_is_not_packed_and_logged():
    rows = g1_rows(n_units=32, n_single=30, lone=0)
    rows = [x for x in rows if x["id"] != "a005"]          # unit u005 keeps only its -neg arm
    chosen, rep, _ = P.select(rows, SPEC)
    r = rep[f"offer-colloquial-g8|{Q}"]
    assert r["lone_negative_ids"] == ["b005"] and r["available"]["lone_negatives"] == 1
    assert r["lone_positive_ids"] == [] and r["available"]["complete_units"] == 31
    assert not any(x["id"] in ("a005", "b005") for x in chosen)
    assert r["selected"] == {"pos": 60, "neg": 30}
