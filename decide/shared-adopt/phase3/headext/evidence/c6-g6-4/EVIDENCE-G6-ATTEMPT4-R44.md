# G6 attempt 4: FAILURE after generation (Nemotron full load needs 14 min, not enough time), STOP, no attempt 5 (R-44 instruction 2)

Authorized by Justin, "approve G6 attempt 4, known-thin if it fails", 2026-12-01 01:01 NPT (2026-11-30 19:16Z), via R-43 / R-44 (comment 7289275853). Signed and run at pushed head `d5cce081bfb2cb07aab1a5eb8ff0d41a4ba79230` (R-43 item 2: `HOST RECORD`). Times Z (NPT = Z + 5:45). No manual step was taken during the run.

- Command (from `decide/shared-adopt/phase3/`): `python3 headext/cycle6/headext_pod_g8.py --pod G6 --attempt 4 --signed d5cce081bfb2cb07aab1a5eb8ff0d41a4ba79230 --topup-file /workspace/wt-p3/decide/shared-adopt/phase3/headext/cycle6/topup-g6.json --cap-usd 1.77` (no `--reuse-from`; output `out-hx-c6-g6-4`). The driver was found already running (started 19:20Z by the standing routine); this session monitored it and launched nothing.
- `TOPUP .../topup-g6.json sha256=e37e4fae6915`; `POD G6 writers=['mistral-small-3.2', 'qwen3-30b-a3b-2507'] jobs={'mistral-small-3.2': 226, 'qwen3-30b-a3b-2507': 88} rows={'mistral-small-3.2': 452, 'qwen3-30b-a3b-2507': 176}`
- Pre-pod: GraphQL pods 0, balance $36.18, cumulative $68.16, cap $1.77, stop line $85, ceiling $100, box free 71G, VPS free 83G, signed_on_remote=True, code_clean=True, pins_ok=True, other_driver=False; REST pod list unreachable (SSL EOF), GraphQL authoritative.
- Pod `z9wyfw2go9duef` created 19:20:47Z, $2.69/h, RESERVED (on-demand), secure cloud, RTX PRO 6000 Blackwell, cap 39.5 min.
- `HOST RECORD machineId=toqyopf3szxb podHostId=z9wyfw2go9duef-644125f0 dataCenterId=None location=RO gpu=RTX_PRO_6000`
- Stage times (t+ from create): watchdog and GPU confirmed 19:25:22Z; `INSTALL` done 19:29:08Z (**t+8.3**); `PREFETCH started` x4 at 19:29:09-14Z.
- `DL` lines (every one):
  - `19:29:19 DL mistral-small-3.2 t+8.5 (0.1 min since prefetch): hub 6.17 GB; avg 811.6 MB/s; disk avail 287 GB`
  - `19:30:32 DL mistral-small-3.2 t+9.7 (1.3 min since prefetch): hub 31.15 GB; avg 389.3 MB/s; last 344.9 MB/s; disk avail 142 GB`
  - `19:31:40 DL mistral-small-3.2 t+10.9 (2.5 min since prefetch): hub 44.20 GB; avg 297.1 MB/s; last 189.8 MB/s; disk avail 37 GB`
  - No `DL AT BOUND` line and no `dl-<k>.log.tail` file: the Mistral download finished inside the bound (serving at t+15.3, 4.1 min load). Full text of the three lines is in `hx-c6-g6-4.driver.out`.
- Generation: Mistral 226 jobs / 452 rows, 0 errors, complete (19:36:41Z, out sha `25fbb764...`); Qwen 88 jobs / 176 rows, 0 errors, complete (19:40:13Z, out sha `cc4414f6...`). 628 rows, 6 empty, 622 items.
- Seed-OSS (serving t+23.2): labels `stopped_early`, 300 of 622 items written, 300 valid; v4 contradiction check `wall_clock_limit`, 407 of 622 written, n_true 3.
- **Failure:** `FAILURE: RuntimeError('not enough time for the Nemotron full load (14 min needed)')` at 19:47:28Z (t+26.7). Nemotron was never loaded: no Nemotron labels, no Nemotron contradiction file. Cause: install finished at t+8.3 (slowest of the G6 pods other than attempt 2's 11.9), leaving too little of the 39.5 min cap for four sequential model loads. Not a download stall (the download bound was met). Not a cap hit ($1.212 of $1.77).
- Checker-delete (driver, at failure): seed-oss-36b 322 of 622 items deleted (all `missing`), nemotron-3-super all items missing; files in this directory. `decide` was not run on G6 and the G6 rows are not usable.
- Archive before terminate: `sha256sum -c` 10/10 OK on the Nepal VPS (19:47:48Z, `/root/primitives-evaluator/headext-cycle6-20261130/out-hx-c6-g6-4`); final archive 11/11 OK at 19:49:12Z. Box `sha256sum -c` 11/11 OK and VPS `sha256sum -c` 0 failures, re-run at 19:55Z.
- Pod terminated 19:48:45Z, 1.3 min after the failure (rule: within 15 min); `pod_list_after(gql)=[]`; no driver or watchdog process left on the box (checked).
- Cost **$1.212** (27.0 min at $2.69/h; balance 36.184 -> 35.024). Ledger row `hx-c6-g6-4` written on the VPS. Ledger cumulative **$69.376** (from $68.164).
- Balance reads: terminate-time **$35.0239**; fresh read 19:54:31Z (5.8 min after terminate) **$34.9545** (difference -0.0695; pods [], spend $0.01/h).
- Per R-44 instruction 2: **stop, no attempt 5**. Yield step on G1 to G5 only, $0, no pod: see `../c6-yield-r44/YIELD-R44.md`. No pack built, no training pod.
