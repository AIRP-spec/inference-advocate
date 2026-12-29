# Cycle-6 pod set-up times (R-39 instruction 3, R-40 instruction 1)

Source: the twelve cycle-6 pod logs and result files under `headext/evidence/c6-*` only; no pod, $0. Times are minutes from `POD CREATED` (t+). Where a stage line does not exist in a log, `not logged`. The driver logs `SERVING <model> ... t+X` (model loaded and serving) but no separate download-finish line, so the per-writer column gives the SERVING t+ (download finish plus load) and `none` with the bound missed where no writer finished. Counts and times only. Not acted on in this cycle (R-39 item 3).

| pod | pod id | GPU confirmed (t+) | INSTALL done (t+) | first PREFETCH started (t+) | writer download finish / SERVING (t+) | total min | cost $ | outcome |
|---|---|---|---|---|---|---|---|---|
| G1 att1 | none | not logged | not logged | not logged | none | not logged | 0.005 | cap-guard abort before pod start (no pod created in log); excluded from cap basis |
| G1 att2 | `g37paij1zy3fs9` | 4.4 | 6.4 | 6.4 | qwen3-30b-a3b-2507 13.3; seed-oss-36b 17.2 | 30.1 | 1.351 | accepted as partial (Qwen, Seed-OSS rows) |
| G1 att3 | `13ilamcqggi57e` | 3.5 | 4.0 | 4.0 | nemotron-3-super 21.3 | 22.3 | 1.001 | accepted G1 result (R-33) |
| G2 | `hl6x5kqnxupdaa` | 2.5 | 2.9 | 2.9 | mistral-small-3.2 7.1; seed-oss-36b 9.3; nemotron-3-super 21.3 | 22.4 | 1.002 | accepted (R-34) |
| G3 att1 | `sd5mrdidr8eq7g` | not logged | not logged | not logged | none (no ssh port at 8 min) | 8.7 | 0.388 | host-start failure: no ssh port after 8 min |
| G3 att2 | `ur2mascdputxrx` | 4.2 | 5.5 | 5.6 | qwen3-30b-a3b-2507 12.5; seed-oss-36b 17.0; nemotron-3-super 33.5 | 34.6 | 1.551 | completed |
| G4 att1 | `649wy5w0mcmye5` | 1.7 | 2.8 | 2.8 | none (no download finished by t+21.5) | 21.6 | 0.97 | download stall, terminated by operator at t+21.5; no rows |
| G4 att2 | `i3xzy872hhqift` | 2.5 | 3.0 | 3.0 | mistral-small-3.2 7.1; seed-oss-36b 9.7; nemotron-3-super 25.4 | 26.4 | 1.183 | box-to-pod tunnel failure (see G4-ATTEMPT2-TUNNEL-FAILURE.md); partial reused |
| G4 att3 | `c48pdqi9lj254r` | 4.0 | 5.5 | 5.5 | seed-oss-36b 10.4 | 11.2 | 0.5 | completed (Seed-OSS only, reuse) |
| G5 | `st9yfi8yxkhzry` | 2.5 | 2.9 | 2.9 | qwen3-30b-a3b-2507 6.4; seed-oss-36b 8.4; nemotron-3-super 20.8 | 21.4 | 0.959 | completed |
| G6 att1 | `51o3o6zf4ujufk` | 3.1 | 3.5 | 3.5 | mistral-small-3.2 10.3; qwen3-30b-a3b-2507 12.1 | 12.7 | 0.568 | operator path error at generation; 0 rows |
| G6 att2 | `pwoxw02fvj6dui` | 7.1 | 11.9 | 11.9 | none (Mistral not complete at the t+15.0 bound; others not reached) | 15.3 | 0.698 | writer download stall at t+15; 0 rows |

Notes: G4 attempt 1 minutes are from the operator terminate at 07:54:12Z (21.6 min, $0.970 per the evidence file); `minutes` for rows without `minutes` in result.json are from the TERMINATED line or cost / $2.69/h. G1 attempt 1 log has no pod-creation line (two `POD G1` / `PRECHECK` pairs, then end); cost $0.005 is from the ledger / BALANCE-RECONCILIATION.md.

Observation (record only): GPU-confirmed ranged from 1.7 to 7.1 min and INSTALL-done from 2.8 to 11.9 min across the twelve pods; G6 attempt 2 (11.9) is the slowest INSTALL in the table and the only pod where INSTALL finished after t+7.
