# G3 attempt 2 (`hx-c6-g3-2`): result and evidence (R-34 instruction 1)

Result: **clean, no stop.** Pod `ur2mascdputxrx` (RTX PRO 6000 Blackwell Server, SECURE on-demand, podType RESERVED, $2.69/h), Qwen3-30B-A3B-2507 writer, slot spec v10-9 (`f889598d…`), cap $3.53 (78.7 min). Signed commit `38863550b94336eec3e32cf6ed5579428c5de586` (`3886355`), on the remote, driver started 06:49:46Z. Pod created 06:53:31Z after 2 `SUPPLY_CONSTRAINT` retries (06:50:29Z, 06:52:00Z), terminated 07:29:03Z.

Fresh pre-pod readings (06:50:26Z): pods(gql) 0; REST pods API unreachable (`SSL: UNEXPECTED_EOF_WHILE_READING`, proceeded on the GraphQL list, as in every cycle-6 check); box free 72G, VPS free 83G; balance $43.53; cumulative $61.03 + cap $3.53 under $85 stop and $100 ceiling; signed_on_remote True; code_clean True; pins_ok True; other_driver False. Licence recheck OK for qwen3-30b-a3b-2507, seed-oss-36b, nemotron-3-super.

Cost and spend: 34.6 min, **$1.551** (balance $43.532 -> $42.031), 44% of the $3.53 cap. Cumulative GPU **$62.580** (G3 attempt 1 $0.388 + attempt 2 $1.551 on $60.641). Remaining envelope at caps (G4 $1.50, G5 $3.53, G6 $3.53, training 5 x $1.56, rerun $1.50) = $17.86; at most **$80.44** cumulative against the $85 stop line.

Per-stage minutes (UTC log times): create to ssh + in-pod watchdog 4.2 (06:53:31 -> 06:57:45); install 1.3 (-> 06:59:04); Qwen load 5.1 (prefetch of all three models from 06:59:05; serving 07:06:00, t+12.5); generate 0.2 (07:06:15, 66 jobs, 99 rows, 0 errors); Seed-OSS load 3.9 (serving 07:10:29), label 99/99 + contradict ~0.7 (07:11:16, cache cleared 07:11:30); Nemotron load 15.5 (serving 07:27:04, t+33.5), label 99/99 + contradict 0.5 (07:27:35); checker-delete + cache clear 07:27:51; archive 0.3 (07:28:07); terminate 0.9 (07:29:03, pods after [] by GraphQL); post-terminate archive verify 07:29:30. Total 34.6.

Counts (ids and hashes only): 99 rows = `offer-clinical-g8` 40, `offer-clinical-g8-neg` 20, `offer-terse-g8` 26, `offer-terse-g8-neg` 13. Seed-OSS contradiction n_true 0; Nemotron n_true 6 (all `offer-terse-g8`, single-flag, kept; gold judged by definition per the pinned rule); checker-delete 0 and 0; A23 both-flag deletes 0; empty rows 0; stop_kinds_a13 none; `stop` False. Set out `b10869f1…` (99 rows). See `decide-G3.json`.

Hashes: gen `c7eec587…`; items `865cff46…`; Seed-OSS labels `b79277a0…`, contradiction `be239316…`; Nemotron labels `c603b09c…`, contradiction `b2786741…`. Archive `out-hx-c6-g3-2`: `sha256sum -c` 13 of 13 OK on the VPS (driver, 07:29:30Z) and 13 of 13 OK on the box (re-run after the driver exited); `SHA256SUMS` sha256 `6295e416…` (copy here as `out-hx-c6-g3-2.SHA256SUMS`). Archive directory: VPS `/root/primitives-evaluator/headext-cycle6-20261130/out-hx-c6-g3-2`; box `/workspace/headext-c6/out-hx-c6-g3-2`.

Files here: `hx-c6-g3-2.log`, `.result.json`, `.state.json`, `.watchdog.log`, `checker-delete-*.json`, `decide-G1.json`, `decide-G2.json`, `decide-G3.json` (the driver's closing step writes the three decide files; `decide-G1.json` is byte-identical to `../c6-g1/decide-G1.json`).

Note: the driver exited by itself (pid 69495 gone); no pod running at the time of this record. Next: G4 (Mistral, cap $1.50) after a fresh pre-pod check, signed at a commit that includes the R-34 item 3 re-pin (`35f3097` or later, pushed).
