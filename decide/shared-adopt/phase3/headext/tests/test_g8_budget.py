import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cycle6"))
import headext_g8_budget as B

Q, M = "qwen3-30b-a3b-2507", "mistral-small-3.2"


def test_qwen_pod_fits_its_cap():
    assert B.cap_for("G1", [Q]) == 1.50
    assert B.estimate_minutes([Q]) == 33
    assert B.estimate_usd([Q], 2.49) <= 1.50
    assert B.estimate_usd([Q], 2.69) <= 1.50   # hx-c6-g1 attempt 1: billed rate $2.69 tripped the in-driver guard at 35 min
    assert B.fixed_overhead_usd([Q], 2.69) <= 1.50


def test_mistral_pod_fits_its_cap():
    assert B.cap_for("G2", [M]) == 2.10
    assert B.estimate_minutes([M]) == 39
    assert B.estimate_usd([M], 2.69) <= 2.10
    assert B.estimate_usd([M, Q], 2.69) <= 2.10
    assert B.fixed_overhead_usd([M], 2.69) <= 2.10


def test_topup_cap_and_both_writers():
    assert B.cap_for("G6", [Q]) == 2.10
    assert B.fixed_overhead_minutes([M, Q]) == 37.0
    assert B.estimate_minutes([M, Q]) == 43
    assert B.estimate_usd([M, Q], 2.49) <= 2.10
