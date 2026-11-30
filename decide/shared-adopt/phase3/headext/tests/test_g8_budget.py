import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cycle6"))
import headext_g8_budget as B

Q, M = "qwen3-30b-a3b-2507", "mistral-small-3.2"


def test_qwen_pod_fits_its_cap():
    assert B.cap_for("G1", [Q]) == 3.53   # R-33: 1.5 x (1.352 + 1.001) = 3.5295
    assert B.estimate_minutes([Q]) == 33
    assert B.estimate_usd([Q], 2.49) <= 3.53
    assert B.estimate_usd([Q], 2.69) <= 3.53
    assert B.fixed_overhead_usd([Q], 2.69) <= 3.53
    assert round(3.53 / 2.69 * 60, 1) == 78.7   # cap minutes at the billed rate, as the driver derives them


def test_mistral_pod_fits_its_cap():
    assert B.cap_for("G4", [M]) == 1.50   # R-33 item 5: 1.5 x G2 observed $1.002 = $1.503 -> $1.50 (floor)
    assert B.estimate_minutes([M]) == 32
    assert B.estimate_usd([M], 2.69) <= 1.50
    assert B.fixed_overhead_usd([M], 2.69) <= 1.50   # 33.0 min stated overhead = $1.48
    assert B.estimate_usd([M, Q], 2.69) <= 3.53


def test_topup_cap_and_both_writers():
    assert B.cap_for("G6", [Q]) == 3.53
    assert B.cap_for("G6", [M]) == 1.50
    assert B.cap_for("G6", [M, Q]) == 3.53   # higher of the writers it loads
    assert B.fixed_overhead_minutes([M, Q]) == 37.0
    assert B.estimate_minutes([M, Q]) == 37
    assert B.estimate_usd([M, Q], 2.49) <= 3.53
