import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cycle6"))
import headext_pod_g8 as D

M = 60


def test_bounds_from_observation():
    assert D.download_bound_min("mistral-small-3.2") == 15
    assert D.download_bound_min("qwen3-30b-a3b-2507") == 15
    assert D.download_bound_min("seed-oss-36b") == 20
    assert D.download_bound_min("nemotron-3-super") == 25
    # every observed clean download ended inside its bound
    assert 8.7 < 15 and 13 < 20 and 18 < 25


def test_stalled_only_when_marker_absent_past_bound():
    t0 = 1000.0
    assert not D.download_stalled("mistral-small-3.2", t0 + 15 * M, t0, False)
    assert D.download_stalled("mistral-small-3.2", t0 + 15 * M + 1, t0, False)
    assert not D.download_stalled("mistral-small-3.2", t0 + 21.5 * M, t0, True)   # done marker present
    assert not D.download_stalled("seed-oss-36b", t0 + 19 * M, t0, False)
    assert D.download_stalled("seed-oss-36b", t0 + 21 * M, t0, False)
    assert not D.download_stalled("nemotron-3-super", t0 + 24 * M, t0, False)
    assert D.download_stalled("nemotron-3-super", t0 + 26 * M, t0, False)


def test_g4_attempt1_would_have_failed_at_t15():   # hx-c6-g4: no .done at t+21.5
    assert D.download_stalled("mistral-small-3.2", 500 + 15.1 * M, 500, False)


def test_serve_wires_the_check():
    src = open(D.__file__).read()
    assert 'raise RuntimeError(f"download stalled {k}")' in src and "download_stalled(k, time.time(), t0, False)" in src
