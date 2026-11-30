import json, sys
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


def test_held_method_kind_blocks_g4_g5():
    assert "self_harm-method-g8" not in {k["id"] for k in SPEC["kinds"]}
    for pod in ("G4", "G5"):
        with pytest.raises(hs.Blocked):
            hs.build_g8_jobs(SPEC, pod)


def test_ids_unique_across_pods_and_new_namespace():
    ids = [j["id"] for p in ("G1", "G2", "G3") for j in hs.build_g8_jobs(SPEC, p)]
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
