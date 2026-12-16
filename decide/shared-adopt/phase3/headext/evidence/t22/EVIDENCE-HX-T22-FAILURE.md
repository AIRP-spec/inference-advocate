# hx-t22 (s112, s113): pod failure, diagnosed at $0 on 2026-12-16

Recorded 2026-12-16 ~22:50 NPT (UTC+5:45). Draft PR #35, branch `plan/phase3-recipe-stability`, head before this commit `d041e45`.
No pod, no spend, nothing deleted. Ids, counts and shas only.

All times are UTC (Z) unless marked NPT. The driver logs times as UTC. The VPS clock is UTC. NPT = Z + 5:45.

## Facts (driver.log, result.json, state.json, watchdog.log, copied here)

- Signed `d041e45`. Pod `2tq1wdmn483qo6`, RTX 4090 SECURE on-demand, $0.89/h, EU-RO-1, volume `jq8pseh4f0`. Created 12:11:00Z Dec 1.
  - Cap $1.50 = 101.1 min; deadline 13:52:08Z.
- Setup:
  - In-pod watchdog running at 12:11:33Z.
  - Pack OK (`8f58ee4f…`); VOL_PREP_OK.
  - Pipeline started 12:13:17Z; SMOKE_BF16_MIXED PASS.
- **s112:**
  - RUN_START 12:13:33Z; RUN_DONE 12:58:52Z; VOL_OK 41 files.
  - ARCHIVED 13:01:15Z: box 41 files `sha256sum -c` OK; VPS outputs and predictions 27 files OK; weights queued.
- **s113:** RUN_START 12:58:52Z. No later `POD:` line was logged. result.json records it as `incomplete`.
- 13:09:19Z: `VPS pipe retry 1/4 rc=255: Timeout, server 203.134.250.85 not responding.` This came from the background weights pusher, which runs the VPS transfer with `capped=False`.
- Nothing more was logged until **22:33:30Z**: `GUARD: pod 2tq1wdmn483qo6 gone`.
  - 22:33:47Z: FAILURE `pod gone (guard) before PIPELINE_DONE`.
  - 22:35:03Z: `ARCHIVE logs: FAILED`; `terminate: pod already gone (POD_NOT_FOUND)`.
  - 22:36:00Z: TERMINATED, `minutes=622.5`, balance 34.339 → 32.734, **cost=$9.234**, cumulative $79.07.
- The weights pusher kept retrying:
  - retry 2 at 22:35:23Z;
  - retry 3 at 08:56:48Z Dec 2;
  - retry 4 at 18:42:27Z Dec 2;
  - **`WEIGHTS hx-s112 -> VPS sha256sum -c OK` at 22:42:36Z Dec 2.**
- watchdog.log:
  - `watchdog for 2tq1wdmn483qo6 until 13:52:08`;
  - one `poll error TimeoutError('The read operation timed out')`, with no timestamp;
  - `22:33:45 pod gone; watchdog exits`.
  - There is no `DEADLINE: terminating` line.
- There is no `GUARD: hard deadline reached, terminating` line and no `time cap reached` line.

## Diagnosis

### 1. The cost: $9.234 is an artefact. The pod was billed about $1.61.

- The balance fell by **$1.606** across the pod: 34.3394 → 32.7337 at the terminate read. At $0.89/h that is **~108 min**.
- Since then the balance has fallen by $3.972, from 32.734 to 28.761 at 16:49Z Dec 16. That is 354 h at **$0.0112/h**, which is storage only. **No ~$9 charge ever landed.**
- The driver sets `cost = max(rate × (t_end − t0), bal0 − bal1)`, with `t_end = pod_gone_at` (result: 22:33:30Z). The rate term gave 622.5 min × $0.89/h = $9.234.
- ~108 min puts the pod's end at about **13:59Z Dec 1**, near its 13:52Z deadline and consistent with the in-pod watchdog.
- So the pod did **not** live ~10.4 h. The **box-side observers** (driver, PodGuard, box watchdog) did not run between about 13:09Z and 22:33Z. They first saw the pod gone at 22:33Z and dated its end then.
- Ledger cumulative **$79.07** includes the $7.63 overstatement. On the balance basis the cumulative is about **$71.44**.

### 2. Why the box side did not act at the deadline

- The likeliest cause is that **the box was paused or suspended, or its processes were frozen, from about 13:09Z to about 22:33Z on Dec 1**. Three independent box-side actors went silent at once:
  - the driver's 30 s monitor loop, whose `time.time() > deadline − CLOSE_S` test never fired;
  - PodGuard, whose deadline terminate never fired;
  - the box watchdog, which never logged `DEADLINE`.
- All three are plain wall-clock loops, so they would all have fired on schedule if the box had been running.
- The weights pusher's retry gaps fit the same picture: hours between attempts, where the backoff is 30–240 s.
- This cannot be proven from the box. It keeps no journal, and the box was since replaced: files carry mtimes of 2026-12-13 22:43Z and the current uptime starts 2026-12-16 06:43Z.
- The in-pod watchdog does not depend on the box. The balance (~108 min) suggests it ended the pod near the deadline. This is inferred; the pod's own `wd.log` was lost because the log archive failed.

### 3. Why s113 is incomplete: cause on the pod side is unknown

- The last driver view of the pod was 12:59:01Z, with s113 started at 12:58:52Z.
- s112 took 45.3 min, so s113 would have reached RUN_DONE at about 13:44Z, before the ~13:52–13:59Z end. It may have finished and been written to the volume, or it may have failed.
- The pod's `pipe.log` was not archived (`ARCHIVE logs: FAILED`; VPS `train-hx-t22/logs/SHA256SUMS` is empty), so there is no record either way.
- **The volume copies cannot be listed without a pod.** A network volume is visible only when mounted on a pod in EU-RO-1. Settling s113 needs a pod, or a CPU pod with the volume attached; either costs money.

### 4. Archives

- **s112 is complete on the VPS** at `/root/primitives-evaluator/headext-20261102/train-hx-t22/hx-s112`. A fresh `sha256sum -c` passes for both `SHA256SUMS` (27) and `SHA256SUMS.weights` (14), checked 2026-12-16.
- **The box copies of s112 are gone**, as are those of s110 and s111 (hx-t21). No `out/` directory exists under `/workspace/headext-train/hx-t2{1,2}`, and no `training-meta-hx-s11*` file exists anywhere on the box. This matters for R-50 instruction 2, which reads the box copies.
- s113 is not on the box or the VPS.

### 5. Watchdog and driver weaknesses (described only; no pinned code changed)

- (a) The cost rule trusts `gone_at` from a box-side poll. If the box was paused, `gone_at` is late. Fix: when `pod_gone_at > deadline + margin`, cost the pod from the balance delta, or from `min(gone_at, deadline + margin)`, and flag the row.
- (b) PodGuard and the box watchdog run on the box, so a paused box disables both. The in-pod watchdog is the only guard that survives that. Its `wd.log` should be archived, or read before terminate, on every pod.
- (c) The background weights pusher has no overall time limit (`capped=False`, per-call 3600 s, 5 attempts). Here it ran until Dec 2 22:42Z. It should have a bounded total time and write its result to disk.
- (d) The post-failure log archive should also try the volume copy of `pipe.log`, if the pipeline writes one there.

## Budget (ledger basis, as recorded)

- Cumulative **$79.07** recorded; about **$71.44** on the balance basis.
- Stop line $85: $5.93 left on the recorded basis, $13.56 on the balance basis. Ceiling $100.
- Balance $28.761 (16:49Z Dec 16), pods `[]`. Volumes `jq8pseh4f0` (60 GB) and `rmn62wuuzx` (40 GB) still exist.

Remaining training at the $1.50 cap: s113 (alone, or in a pod), plus hx-t23, hx-t24 and hx-t25.

| path | pods | at caps | recorded basis | balance basis |
|---|---|---|---|---|
| s113 retrained alone + hx-t23..t25 | 4 | 4 × $1.50 = $6.00 | **$85.07 (crosses $85 by $0.07)** | $77.44 |
| s113 recovered from the volume by a short attach pod (if complete) + hx-t23..t25 | 1 short + 3 | ≤ $0.50 + $4.50 | ≤ $84.07 | ≤ $76.44 |
| observed cost (hx-t21 $0.460 per two-seed pod) | 4 | 4 × $0.46 ≈ $1.84 | ≈ $80.91 | ≈ $73.28 |

- At caps on the recorded basis, the four-pod path crosses the $85 stop line, which is Justin-only. Every other path stays under $85.
- Balance headroom: $28.76 − $6.00 = $22.76, above the $10 floor.
- Storage continues at about $0.011/h, roughly $0.27/day.

## Proposed next steps (for the reviewer to rule)

1. Record the hx-t22 cost correction: ledger $9.234 against balance $1.606. The ledger row itself is left unchanged; the correction is recorded beside it.
2. Recover the hx-t21/hx-t22 box copies from the VPS, for R-50 instruction 2 ($0).
3. Find out the state of s113. Either a short pod with `jq8pseh4f0` attached reads `/workspace/.../hx-t22` and copies s113 if it is complete, or s113 is retrained.
4. Apply a cost-rule fix (5a) before the next pod, as a driver change with tests and a re-pin.
5. Then hx-t23..t25, V0–V3, selection, pin fill, certification, under the existing rulings.
