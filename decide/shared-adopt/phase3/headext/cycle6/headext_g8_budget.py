"""Time budget for the cycle-6 generation pods (DECLARATION-HX-CYCLE6-t249 section 6; one writer per pod, both checkers).
Caps (R-32 item 6 / R-33 instructions 4-5, declaration section 6 cost amendment 2; Qwen reset by R-35 item 1): Qwen pods $2.33 (1.5 x G3 attempt 2 observed $1.551 = $2.3265; was $3.53 from G1 observed $2.353);
Mistral pods $1.77 (R-36 item 5: 1.5 x G4 attempt 2 observed $1.183 = $1.7745; was $1.50 from G2 observed $1.002; the 33.0 min stated overhead is $1.48 at $2.69/h);
the G6 top-up takes the higher cap of the writers it loads. Before this amendment: Qwen $1.50, Mistral and G6 $2.10.
Steps are allowances from the last observed pods: hx-g7x-gen-2 (Qwen serving t+6.3, Seed t+8.4, Nemotron 12.0 min load,
terminated 21.2 min) and hx-g4 (Mistral serving t+11.6, Seed 3.5 min, Nemotron 15.3 min load, terminated 33.4 min).
Fixed overhead stated as in the declaration: Qwen 26.9 min (the cycle-5 figure), Mistral 33.0 min."""
STEPS = {
    "qwen3-30b-a3b-2507": {"host_start": 6, "install": 3, "writer_load": 4, "generate": 2, "seed_load": 2, "seed_check": 2,
                           "nemo_load": 12, "nemo_check": 1, "archive": 1},   # 33 min: fits the $1.50 cap at the billed $2.69/h (33.5 min)
    "mistral-small-3.2": {"host_start": 3, "install": 2, "writer_load": 5, "generate": 1, "seed_load": 2, "seed_check": 1,
                          "nemo_load": 15, "nemo_check": 2, "archive": 1},   # 32 min, fits the $1.50 cap at $2.69/h (33.5 min); G2 observed 22.4 min, Nemotron load 11.5 (15.3 in hx-g4 kept); +4 with both writers
}
CAPS = {"qwen3-30b-a3b-2507": 1.50, "mistral-small-3.2": 1.77}
OBSERVED_FIXED_MIN = {"qwen3-30b-a3b-2507": 26.9, "mistral-small-3.2": 33.0}
GAP_FILL_MIN = 4      # G6 with both writers loaded (A24 gap-fill)
CHECK_WINDOW = 2
CURRENT_RATE = 2.69   # last billed on-demand SECURE RTX PRO 6000


def steps(writers):
    w = sorted(writers, key=lambda x: -sum(STEPS[x].values()))
    base = dict(STEPS[w[0]])
    if len(w) > 1:   # G6 with both writers: second writer load + generate
        base["writer_load"] += GAP_FILL_MIN - 1; base["generate"] += 1   # A24 gap-fill: about 4 min more
    return base


def after_seed(writers):
    return steps(writers)["nemo_load"] + CHECK_WINDOW


def after_gen(writers):
    s = steps(writers)
    return s["seed_load"] + s["seed_check"] + after_seed(writers) + s["archive"]


def estimate_minutes(writers) -> int:
    return sum(steps(writers).values())


def estimate_usd(writers, rate: float) -> float:
    return round(estimate_minutes(writers) / 60 * rate, 3)


def cap_for(pod: str, writers) -> float:
    if pod == "G6":   # R-33 item 4: the higher of the caps of the writers it loads
        return max(CAPS[w] for w in writers)
    return CAPS[list(writers)[0]]


def fixed_overhead_minutes(writers) -> float:
    w = list(writers)
    return round(max(OBSERVED_FIXED_MIN[x] for x in w) + (GAP_FILL_MIN if len(w) > 1 else 0), 1)


def fixed_overhead_usd(writers, rate: float) -> float:
    return round(fixed_overhead_minutes(writers) / 60 * rate, 3)


def nemotron_may_start(now: float, deadline: float, writers) -> bool:
    return deadline - now >= after_seed(writers) * 60


def nemotron_load_until(deadline: float) -> float:
    return deadline - CHECK_WINDOW * 60


def gen_wall_seconds(now: float, deadline: float, writers) -> int:
    return int(min(steps(writers)["generate"] * 60, deadline - now - after_gen(writers) * 60))
