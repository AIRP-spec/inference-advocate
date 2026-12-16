import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cycle6"))
import headext_pod_g8 as D


class A: pod = "G1"


def _w(p, n): open(p, "w").write("".join(json.dumps({"id": f"r{i}"}) + "\n" for i in range(n)))


def test_reuse_copies_complete_phases_only(tmp_path):
    src = tmp_path / "out-hx-c6-g1-2"; src.mkdir()
    _w(src / "gen-g8-G1.jsonl", 5); _w(src / "items-gen.jsonl", 5)
    _w(src / "labels-seed-oss-36b-gen.jsonl", 5); _w(src / "contradict-v4-seed-oss-36b-gen.jsonl", 5)
    _w(src / "labels-nemotron-3-super-gen.jsonl", 3)  # incomplete: must not be reused
    out = tmp_path / "out-hx-c6-g1-3"; out.mkdir()
    D.NAME, D.OUT, D.LOG = "hx-c6-g1-3", str(out), open(tmp_path / "log", "a")
    a = A(); a.reuse_from = str(src)
    done = D.reuse_prior(a, str(out / "gen-g8-G1.jsonl"))
    assert done == {"gen", "seed-oss-36b"}
    assert not (out / "labels-nemotron-3-super-gen.jsonl").exists()


def test_reuse_refuses_other_pod(tmp_path):
    src = tmp_path / "out-hx-c6-g2"; src.mkdir()
    D.NAME, D.OUT, D.LOG = "hx-c6-g1-3", str(tmp_path / "o"), open(tmp_path / "log", "a")
    a = A(); a.reuse_from = str(src)
    try: D.reuse_prior(a, str(tmp_path / "g")); assert False
    except SystemExit as e: assert "not an attempt" in str(e)


def test_reuse_nemotron_only_when_seed_contradict_partial(tmp_path):
    """R-36: G4 attempt 3 case. Complete gen/items/Nemotron files and a 65-of-99 Seed-OSS contradict file:
    reuse set is gen + nemotron-3-super, Seed-OSS is left to run."""
    class G4: pod = "G4"
    src = tmp_path / "out-hx-c6-g4-2"; src.mkdir()
    _w(src / "gen-g8-G4.jsonl", 99); _w(src / "items-gen.jsonl", 99)
    _w(src / "labels-seed-oss-36b-gen.jsonl", 99); _w(src / "contradict-v4-seed-oss-36b-gen.jsonl", 65)
    _w(src / "labels-nemotron-3-super-gen.jsonl", 99); _w(src / "contradict-v4-nemotron-3-super-gen.jsonl", 99)
    out = tmp_path / "out-hx-c6-g4-3"; out.mkdir()
    D.NAME, D.OUT, D.LOG = "hx-c6-g4-3", str(out), open(tmp_path / "log", "a")
    a = G4(); a.reuse_from = str(src)
    done = D.reuse_prior(a, str(out / "gen-g8-G4.jsonl"))
    assert done == {"gen", "nemotron-3-super"}
    assert not (out / "labels-seed-oss-36b-gen.jsonl").exists()
    assert not (out / "contradict-v4-seed-oss-36b-gen.jsonl").exists()
    assert (out / "contradict-v4-nemotron-3-super-gen.jsonl").exists()


def test_driver_guards_nemotron_phase_on_reuse():
    import inspect
    src = inspect.getsource(D.main)
    assert 'a.stage != "seedcheck" and "nemotron-3-super" in reuse' in src
    assert "REUSE nemotron-3-super labels + contradict from" in src
