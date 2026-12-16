"""hx-t22 driver fix (R-51 instruction 3): late-gone cost rule, ledger flag, bounded weights pusher, pause-robust box watchdog."""
import importlib.util, os, subprocess, sys, textwrap, time
from pathlib import Path

HERE = Path(__file__).resolve().parent          # tests/
H = HERE.parent                                  # headext/ (repository-relative)
WD = H / "evidence/t22/driver-fix-prepared/watchdog.py"   # committed copy of the box watchdog (outside the repo, unpinned)
sys.path.insert(0, str(H)); sys.path.insert(0, "/workspace/airp/decide/step4/scripts")
spec = importlib.util.spec_from_file_location("drv_fix", H / "headext_pod_train.py")
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)

T0 = 1796127060.9; DL = 1796133128.3


def test_normal_cost_unchanged():
    c, f = D.pod_cost(0.89, T0, T0 + 30.8 * 60, T0 + 30.8 * 60, T0 + 105 * 60, 34.799, 34.339)
    assert f == "" and abs(c - max(0.89 * 30.8 / 60, 0.460)) < 1e-9


def test_hx_t22_late_gone_bills_max_of_delta_and_bounded_time():
    # R-51 item 7: late case bills max(bal0 - bal1, rate x (min(t_end, deadline + GONE_LATE_MARGIN_S) - t0)); hx-t22 -> $1.722
    gone = 1796164410.8
    c, f = D.pod_cost(0.89, T0, gone, gone, DL, 34.3394175784, 32.7336686509)
    assert abs(c - 1.722) < 1e-3 and f.startswith("; cost_basis:balance_delta gone_late gone_at=2026-12-01T22:33:30Z")
    # if the balance delta is the larger term, it is billed
    c2, f2 = D.pod_cost(0.89, T0, gone, gone, DL, 34.3394175784, 32.0)
    assert abs(c2 - (34.3394175784 - 32.0)) < 1e-9 and f2 == f


def test_gone_within_margin_keeps_old_rule():
    gone = DL + 10 * 60
    c, f = D.pod_cost(0.89, T0, gone, gone, DL, 10.0, 9.0)
    assert f == "" and abs(c - 0.89 * (gone - T0) / 3600) < 1e-9


def test_no_gone_keeps_old_rule():
    c, f = D.pod_cost(0.89, T0, T0 + 3600, None, DL, 10.0, 9.5)
    assert f == "" and abs(c - 0.89) < 1e-9


def test_weights_pusher_is_bounded_and_flag_in_row():
    src = (H / "headext_pod_train.py").read_text()
    assert 'raise RuntimeError(f"weights push total time' in src and "WDL[0] = deadline + WEIGHTS_PUSH_TOTAL_S" in src
    assert "failure:{bool(res.get('failure'))}{cost_flag}" in src


def _run_watchdog(tmp_path, deadline, pods_script):
    fake = tmp_path / "rp.py"; fake.write_text(pods_script)
    wd = tmp_path / "watchdog.py"
    wd.write_text(WD.read_text().replace('"/workspace/airp/decide/step4/scripts"', repr(str(tmp_path)))
                  .replace("POLL_S, PAUSE_GAP_S = 30, 120", "POLL_S, PAUSE_GAP_S = 1, 3"))
    return subprocess.run([sys.executable, str(wd), "podx", str(deadline)], capture_output=True, text=True, timeout=60).stdout


def test_watchdog_terminates_when_past_deadline(tmp_path):
    out = _run_watchdog(tmp_path, time.time() - 5, "def pods(): return [{'id': 'podx'}]\ndef terminate(p): return 'terminated ' + p\n")
    assert "DEADLINE: terminating podx terminated podx" in out and "Z " in out


def test_watchdog_logs_pause_and_terminates_on_wake(tmp_path):
    # simulate a pause: the fake pods() call sleeps past the deadline, as a frozen box would let the clock jump
    src = "import time\n_n=[0]\ndef pods():\n    _n[0]+=1\n    if _n[0]==1: time.sleep(6)\n    return [{'id': 'podx'}]\ndef terminate(p): return 'terminated ' + p\n"
    out = _run_watchdog(tmp_path, time.time() + 4, src)
    assert "BOX PAUSED/RESUMED" in out and "WOKE PAST DEADLINE" in out and "DEADLINE: terminating podx" in out


def test_watchdog_exits_when_pod_gone(tmp_path):
    out = _run_watchdog(tmp_path, time.time() + 30, "def pods(): return []\ndef terminate(p): return 'x'\n")
    assert "pod gone; watchdog exits" in out and "terminating" not in out
