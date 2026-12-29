import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cycle6"))
import headext_g8_budget as B

Q, M = "qwen3-30b-a3b-2507", "mistral-small-3.2"


def test_qwen_pod_fits_its_cap():
    assert B.cap_for("G1", [Q]) == 1.50   # R-37 item 2: 1.5 x G5 observed $0.959 = $1.44, the $1.50 floor binds (was 2.33 under R-35)
    assert B.estimate_minutes([Q]) == 33
    assert B.estimate_usd([Q], 2.49) <= 1.50
    assert B.estimate_usd([Q], 2.69) <= 1.50
    assert B.fixed_overhead_usd([Q], 2.69) <= 1.50   # 26.9 min stated overhead = $1.21
    assert round(1.50 / 2.69 * 60, 1) == 33.5   # cap minutes at the billed rate, as the driver derives them


def test_mistral_pod_fits_its_cap():
    assert B.cap_for("G4", [M]) == 1.77   # R-36 item 5: 1.5 x G4 attempt 2 observed $1.183 = $1.7745 (was 1.50 under R-33)
    assert B.estimate_minutes([M]) == 32
    assert B.estimate_usd([M], 2.69) <= 1.77
    assert B.fixed_overhead_usd([M], 2.69) <= 1.77   # 33.0 min stated overhead = $1.48
    assert B.estimate_usd([M, Q], 2.69) <= 1.77


def test_topup_cap_and_both_writers():
    assert B.cap_for("G6", [Q]) == 1.50
    assert B.cap_for("G6", [M]) == 1.77
    assert B.cap_for("G6", [M, Q]) == 1.77   # higher of the writers it loads (R-37 item 6: $1.77 against $1.50)
    assert B.fixed_overhead_minutes([M, Q]) == 37.0
    assert B.estimate_minutes([M, Q]) == 37
    assert B.estimate_usd([M, Q], 2.49) <= 1.77
