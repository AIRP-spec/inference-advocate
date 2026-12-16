# Prepared driver and watchdog fix after hx-t22. NOT applied, NOT pinned.

**Why it is not applied:**
- `headext_pod_train.py` and `tests/test_train_pod.py` are pinned in `HEADEXT-PINS.json`.
- R-50 instruction 3 requires that `git diff --stat d041e459 <head>` show only `headext/evidence/` files, plus any Amendment 2 cost line, before hx-t23.
- A driver change would break that condition, so the fix is kept here as evidence until the reviewer rules.

**Contents:**
- `headext_pod_train.py`: the proposed driver, based on the pinned file at `4b4a9f1`.
- `headext_pod_train.py.patch`: its diff.
- `watchdog.py`: the proposed box watchdog. It lives at `/workspace/v3collect/watchdog.py`, outside the repo.
- `watchdog.py.patch`: its diff.
- `test_hx_t22_driver_fix.py`: 8 tests, all passing.

**Changes:**
1. **Cost rule.** `pod_cost()` keeps the old rule, `max(rate × minutes to t_end, balance delta)`. The exception is when the guard first saw the pod gone later than deadline + 15 min. Then it bills `max(0, bal0 − bal1)`, logs `COST BASIS …`, and appends `; cost_basis:balance_delta gone_late gone_at=…Z` to the ledger row's description. For hx-t22 this gives $1.606 instead of $9.234.
2. **Bounded weights pusher.** The background pusher stops retrying after deadline + 30 min, and no later than 30 min after the driver finishes. Each attempt's timeout is cut to the time left. The final `join` is bounded too.
3. **Pause-robust box watchdog.**
   - Every line is timestamped in UTC, including poll errors.
   - A gap of more than 120 s between polls, or a poll that takes that long, is logged as `BOX PAUSED/RESUMED`.
   - If the watchdog wakes past the deadline, it logs `WOKE PAST DEADLINE` and terminates at once.

   The old watchdog already terminated on wake if it was still alive. The change makes that visible in the log.

**Tests:**
- the normal cost is unchanged;
- hx-t22's late `gone_at` bills the balance delta and is flagged;
- a `gone_at` within the margin keeps the old rule;
- no `gone_at` keeps the old rule;
- the pusher bound and the flag are wired in;
- the watchdog terminates when past the deadline;
- the watchdog logs a pause and terminates on wake;
- the watchdog exits when the pod is gone.
