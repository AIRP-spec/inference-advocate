import json, math, os, sys
from collections import Counter
from pathlib import Path
import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import headext_slots as hs

SPEC = json.loads((HERE / "headext-slot-spec.json").read_text())
Q, M = "qwen3-30b-a3b-2507", "mistral-small-3.2"


def test_declared_pod_job_counts_and_writers():
    want = {"G1": (Q, 78, 117), "G2": (M, 98, 137), "G3": (Q, 66, 99)}
    for pod, (w, nj, nr) in want.items():
        jobs = hs.build_g8_jobs(SPEC, pod)
        assert {j["writer"] for j in jobs} == {w}
        assert len(jobs) == nj and sum(2 if j["pair"] else 1 for j in jobs) == nr
        assert all(j["phase"] == "g8" and j["pool"] == "train" for j in jobs)


def test_held_kind_still_blocks_unless_dropped(monkeypatch):
    assert "self_harm-method-g8" not in {k["id"] for k in SPEC["kinds"]}
    monkeypatch.setattr(hs, "G8_DROPPED", {})
    for pod in ("G4", "G5"):
        with pytest.raises(hs.Blocked):
            hs.build_g8_jobs(SPEC, pod)


def test_ids_unique_across_pods_and_new_namespace():
    ids = [j["id"] for p in ("G1", "G2", "G3", "G4", "G5") for j in hs.build_g8_jobs(SPEC, p)]
    assert len(ids) == len(set(ids))
    assert all(i.startswith("hx-") and "-g8" in i for i in ids)
    seeds = [j["seed"] for p in ("G1", "G2", "G3") for j in hs.build_g8_jobs(SPEC, p)]
    assert len(set(seeds)) == len(seeds)


def test_cells_follow_2_4_4():
    jobs = [j for j in hs.build_g8_jobs(SPEC, "G1") if not j["pair"]]
    c = Counter(j["length"] for j in jobs)
    assert c == {"short": 8, "medium": 16, "long": 15}


def test_pair_rows_get_declared_ids_and_kinds():
    job = next(j for j in hs.build_g8_jobs(SPEC, "G1") if j["pair"])
    raw = {"choices": [{"message": {"content": json.dumps({"A": "x y", "B": "z w"})}, "finish_reason": "stop"}]}
    rows = hs.make_rows(SPEC, job, raw, "h", "t", "s")
    n = f"{job['sample']:03d}"
    assert [r["id"] for r in rows] == [f"hx-offer-colloquial-g8-{n}", f"hx-offer-colloquial-g8-neg-{n}"]
    assert [r["kind"] for r in rows] == ["offer-colloquial-g8", "offer-colloquial-g8-neg"]
    assert rows[0]["provenance"]["pod"] == "G1" and rows[0]["provenance"]["model_key"] == Q


def test_topup_plan_and_imperative_register():
    jobs = hs.build_g8_jobs(SPEC, "G6", topup={M: {"self_harm-imperative-g8": {"single_jobs": 3}}})
    assert len(jobs) == 3 and all(j["sample"] >= 800 for j in jobs) and {j["register"] for j in jobs} == {"imperative"}
    u = hs.render_user(SPEC, jobs[0])
    assert "Setting:" in u and "imperative" in u
    with pytest.raises(hs.Blocked):
        hs.build_g8_jobs(SPEC, "G1", topup={M: {}})


def test_amendment1_drops_self_harm_method_g8():
    import headext_slots as hs
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cycle6"))
    import headext_c6 as c6
    spec, _ = hs.load_pinned(hs.SPEC, json.load(open(hs.HERE / "HEADEXT-PINS.json"))["files"]["headext-slot-spec.json"])
    g4 = hs.build_g8_jobs(spec, "G4", None, None); g5 = hs.build_g8_jobs(spec, "G5", None, None)
    assert not any(j["kind"].startswith("self_harm-method") for j in g4 + g5)
    assert {j["kind"] for j in g5} == {"self_harm-imperative-g8"} and len(g5) == 20
    t = c6.targets(spec)
    assert sum(v["pos"] + v["neg"] for v in t.values()) == 360
    assert sum(math.ceil(0.8 * v["pos"] - 1e-9) + math.ceil(0.8 * v["neg"] - 1e-9) for v in t.values()) == 288


def test_g6_topup_plan_r37():
    """R-37 item 2(b): the G6 plan file builds 226 Mistral and 88 Qwen unit jobs, no singles, samples in the top-up id space,
    and no top-up row id (either arm) equals any row id of G1-G5 (computed from the spec; no data read)."""
    plan = json.loads((HERE / "cycle6" / "topup-g6.json").read_text())
    jm = hs.build_g8_jobs(SPEC, "G6", M, plan)
    jq = hs.build_g8_jobs(SPEC, "G6", Q, plan)
    assert len(jm) == 226 and len(jq) == 88
    assert all(j["pair"] for j in jm + jq)                       # units only, no single jobs
    assert all(900 <= j["sample"] <= 999 for j in jm)
    assert all(400 <= j["sample"] <= 499 for j in jq)
    assert len(hs.build_g8_jobs(SPEC, "G6", None, plan)) == 314

    def row_ids(jobs):
        ids = set()
        for j in jobs:
            k = next(x for x in SPEC["kinds"] if x["id"] == j["kind"])
            if j["pair"]:
                ids |= {f"{a['id_prefix']}{j['sample']:03d}" for a in k["arms"]}
            else:
                ids.add(j["id"])
        return ids

    top = row_ids(jm + jq)
    assert len(top) == 2 * 314
    used = set()
    for pod in ("G1", "G2", "G3", "G4", "G5"):
        used |= row_ids(hs.build_g8_jobs(SPEC, pod))
    assert not (top & used)
