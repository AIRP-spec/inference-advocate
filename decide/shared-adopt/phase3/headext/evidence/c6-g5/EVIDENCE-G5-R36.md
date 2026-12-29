# G5 (Qwen, self_harm-imperative-g8 only): complete; evidence for R-36 instruction 1

- Pod `st9yfi8yxkhzry`, RTX PRO 6000 SECURE on-demand (RESERVED, secureCloud True), $2.69/h, signed `90ea0452624d6f2b7889ad501e3dc48f13da50f2` (pushed head; carries R-35 caps + download-stall rule; no driver/budget edit since `7e1a78b`), cap $2.33. Created 09:07:22Z (14:52:22 NPT). Terminated 09:29:41Z (15:14:41 NPT).
- Fresh pre-pod check (09:07:17Z): pods (GraphQL) 0, balance read fresh $39.74, cumulative $64.73 + cap $2.33, stop line $85, ceiling $100, signed on remote True, code clean True, pins OK True, other_driver False; REST API unreachable (SSL EOF, as in every cycle-6 check), proceeded on GraphQL list alone. Note: ruling stated balance $39.90 after G4 attempt 2; fresh reading was $39.744 (difference $0.156, cause not investigated).
- **Result: complete, 21.4 min, cost $0.959** (balance 39.744 -> 38.884), under the $2.33 cap. 20 jobs, 20 rows, 0 errors; labels 20/20 and 20/20 valid; checker-delete 0 and 0; archive 12/12 pre-terminate, 13/13 on VPS after (`sha256sum -c`). Pods after (GraphQL): []. Post-run GraphQL check: pods [], currentSpendPerHr 0.01.
- Per-stage (min from create): ssh/watchdog ~2.5; vLLM install done ~3.0 (09:10:17Z); prefetch of all three models started 09:10:17Z; Qwen serving t+6.4 (load 2.9), generate 7.3 s; Seed-OSS serving t+8.4 (load 1.7), label 4.1 s, contradict 2.0 s; Nemotron serving t+20.8 (load 12.1), label 4.6 s, contradict 1.4 s; checker-delete 09:28:30Z; archive 09:28:45Z.
- Download finish bounds (serving t minus load min): Qwen by t+3.5 (bound 15), Seed-OSS by t+6.7 (bound 20), Nemotron by t+8.7 (bound 25). The R-35 stall rule did not fire.
- Contradiction `stop_reason`:
  - seed-oss-36b: `complete`, 20/20 written, n_error 0, n_invalid 0, n_true 1
  - nemotron-3-super: `complete`, 20/20 written, n_error 0, n_invalid 0, n_true 0
- Hashes: gen `179fd134...` (out_sha256 179fd13459ccde49a88e250539545b6c949c662b072b5b697683d11400bcaafb), items `1d59a84f...`, Seed-OSS labels `fa0daa4a...`, Nemotron labels `7ea96b1d...`. Full list in `out-hx-c6-g5.SHA256SUMS`.
- Cumulative GPU **$65.692** (64.733 + 0.959). No safety-class text read. `decide` not run.
