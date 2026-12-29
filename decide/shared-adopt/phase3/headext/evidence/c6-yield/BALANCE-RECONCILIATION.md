# Balance reconciliation, cycle 6 pods (R-37 item 5)

$0. Times are UTC (Z) from the driver logs and results (NPT = Z + 5:45). 'Terminate-time read' is the driver's `bal1` (taken seconds after terminate); 'next fresh read' is the next pod's pre-pod balance (`bal0`), or for G6 the fresh read taken at 10:54:19Z. Where a pod's `t1` (end of work) differs from the terminate log line, the `t1` is shown.

| pod | pod id | terminate-time read (Z) | $ | next fresh read | $ | difference | ledger cost |
|---|---|---|---|---|---|---|---|
| G1 attempt 1 (cap-guard abort pre-start) | `unknown-abort` | 04:43:05 | 47.360 | 04:45:51 (G1 att 2 pre-pod) | 47.360 | +0.000 | 0.005 |
| G1 attempt 2 | `g37paij1zy3fs9` | 05:16:00 | 46.190 | 05:20:04 (G1 att 3 pre-pod) | 45.975 | -0.215 | 1.352 |
| G1 attempt 3 | `13ilamcqggi57e` | 05:42:23 | 45.006 | 06:00:52 (G2 pre-pod) | 44.957 | -0.049 | 1.001 |
| G2 | `hl6x5kqnxupdaa` | 06:23:13 | 44.014 | 06:30:32 (G3 att 1 pre-pod) | 43.927 | -0.087 | 1.002 |
| G3 attempt 1 | `sd5mrdidr8eq7g` | 06:39:12 | 43.665 | 06:53:31 (G3 att 2 pre-pod) | 43.532 | -0.133 | 0.388 |
| G3 attempt 2 | `ur2mascdputxrx` | 07:28:07 | 42.031 | 07:32:34 (G4 att 1 pre-pod) | 41.947 | -0.084 | 1.551 |
| G4 attempt 1 (recovered) | `649wy5w0mcmye5` | 07:54:12 | 41.093 | 08:33:13 (G4 att 2 pre-pod) | 40.954 | -0.139 | 0.970 |
| G4 attempt 2 | `i3xzy872hhqift` | 08:59:36 | 39.900 | 09:07:22 (G5 pre-pod) | 39.744 | -0.156 | 1.183 |
| G5 | `st9yfi8yxkhzry` | 09:28:45 | 38.884 | 09:34:04 (G4 att 3 pre-pod) | 38.771 | -0.113 | 0.959 |
| G4 attempt 3 | `c48pdqi9lj254r` | 09:45:14 | 38.440 | 10:35:06 (G6 pre-pod) | 38.254 | -0.186 | 0.500 |
| G6 attempt 1 (failed, no generation) | `51o3o6zf4ujufk` | 10:47:46 | 37.744 | 10:54:19 (fresh read, 5.6 min after terminate 10:48:42) | 37.676 | -0.068 | 0.568 |
| G6 attempt 2 (failed at writer download stall t+15, no generation; R-38 item 4) | `pwoxw02fvj6dui` | 11:39:44 | 36.968 | 11:48:05 (fresh read, 6.5 min after terminate 11:41:35) | 36.968 | 0.000 | 0.698 |

Sum of differences (next fresh read minus terminate-time read): **-1.230** (negative = balance lower at the next read). Sum of ledger costs in this table: **9.479**; the all-phase ledger cumulative is **$66.760**.

## Balance-delta cumulative against the ledger cumulative

- Balance before G1 attempt 1: **$47.360** (04:42:57Z pre-pod read). Latest fresh read: **$37.676** (10:54:19Z, no pods, spend rate $0.01/h).
- Storage rows inside the cycle-6 window (04:42Z to 10:54Z) in the ledger: **none**. The only storage row is `network-volume-jq8pseh4f0` ($0.586, 2026-11-10 to 11-13, before cycle 6), so nothing is subtracted. The account still shows `currentSpendPerHr` $0.01 with no pod, which over the 6.2 h window would be about $0.06 if it is volume storage (unconfirmed; not subtracted).
- Balance-delta for cycle 6: 47.360 - 37.676 = **$9.684**.
- Ledger cost for the same eleven pods: **$9.479** (sum above). Difference balance-delta minus ledger: **$+0.205**.
- Ledger cumulative GPU, all phases: **$66.760** (SPEND-LEDGER.tsv, after the G6 row). Balance-delta-based cumulative = ledger cumulative + (balance-delta minus ledger cycle-6 cost) = 66.760 + 0.205 = **$66.965**.
- Stop line check: $85.00 - 66.965 = **$18.03** below the stop line, so the balance-delta cumulative is not within $2 of $85. No escalation on this ground.

Decomposition of the $9.684: balance drops inside the pods (bal0 minus bal1) sum to $8.454; the drift between each terminate-time read and the next fresh read sums to $1.230. The ledger records $9.479 for the eleven pods because some rows carry restated or duration-based costs (e.g. G1 attempt 2 $1.352 against a balance drop of $1.170; G3 attempt 1 $0.388 against $0.262; G4 attempt 1 $0.970 against $0.854), so the ledger is $1.025 above the in-pod balance drops and $0.205 below the balance-delta total.

## Observation (operational; cause not established)

The balance is lower at the next fresh read than at the terminate-time read in every row where a pod had run, consistent with R-37 item 5's reading that the last minutes of a pod post after the driver's read. Magnitude per pod is $0.049 to $0.215 (sum $1.230 over ten pods); the per-pod ledger cost is therefore an understatement by about that much. The method of the ledger is unchanged. Two G6 reads: terminate-time $37.744 (10:47:46Z work end; terminate logged 10:48:42Z), fresh $37.676 at 10:54:19Z, 5.6 minutes later, difference $0.068.

## R-38 item 4 update: G6 attempt 2 row and sums (added after attempt 2)

- Sum of differences (next fresh read minus terminate-time read) over twelve pods: **-1.230** (attempt 2 difference 0.000: the balance did not move between the 11:41:35Z terminate and the 11:48:05Z read).
- Sum of ledger costs in the table: 9.479 + 0.698 = **$10.177**; all-phase ledger cumulative **$67.458**.
- Latest fresh read: **$36.968** (11:48:05Z, no pods, spend $0.01/h). Balance-delta for cycle 6: 47.360 - 36.968 = **$10.392**; ledger for the twelve pods $10.177; difference **$+0.215**.
- Balance-delta cumulative = 67.458 + 0.215 = **$67.673**; $85.00 - 67.673 = **$17.33** below the stop line, not within $2 of $85.

## R-40 item 3 update: G6 attempt 3 row and sums (added after attempt 3)

| pod | pod id | terminate-time read (Z) | $ | next fresh read | $ | difference | ledger cost |
|---|---|---|---|---|---|---|---|
| G6 attempt 3 (failed at writer download stall t+15, no generation) | `ug582gw90stxw5` | 13:27:13 (terminate) | 36.2429 | 13:32:22 (fresh read, 5.2 min after terminate) | 36.2419 | -0.001 | 0.706 |

- Pre-pod read 13:09:54Z: **$36.9489** (the 11:48:05Z read was $36.968; $0.019 volume residual at $0.01/h over 1.4 h, not a pod cost).
- Sum of differences over thirteen pods: -1.230 + (-0.001) = **-1.231**.
- Sum of ledger costs in the table: 10.177 + 0.706 = **$10.883**; all-phase ledger cumulative **$68.164**.
- Latest fresh read: **$36.242** (13:32:22Z, no pods, spend $0.01/h). Balance-delta for cycle 6: 47.360 - 36.242 = **$11.118**; ledger for the thirteen pods $10.883; difference **$+0.235**.
- Balance-delta cumulative = 68.164 + 0.235 = **$68.399**; $85.00 - 68.399 = **$16.60** below the stop line, not within $2 of $85.

## R-44 update: G6 attempt 4 row and sums (added after attempt 4)

| pod | pod id | terminate-time read (Z) | $ | next fresh read | $ | difference | ledger cost |
|---|---|---|---|---|---|---|---|
| G6 attempt 4 (failed after generation, Nemotron load time) | `z9wyfw2go9duef` | 19:48:45 (terminate) | 35.0239 | 19:54:31 (fresh read, 5.8 min after terminate) | 34.9545 | -0.069 | 1.212 |

- Pre-pod read (driver precheck, 19:20:42Z): **$36.18** (36.1835); the 13:32:22Z read was $36.2419: $0.058 volume residual at $0.01/h over ~6 h, not a pod cost.
- Sum of differences over fourteen pods: -1.231 + (-0.069) = **-1.300**.
- Sum of ledger costs in the table: 10.883 + 1.212 = **$12.095**; all-phase ledger cumulative **$69.376**.
- Latest fresh read: **$34.9545** (19:54:31Z, no pods, spend $0.01/h). Balance-delta for cycle 6: 47.360 - 34.9545 = **$12.4055**; ledger for the fourteen pods $12.095; difference **$+0.310**.
- Balance-delta cumulative = 69.376 + 0.310 = **$69.686**; $85.00 - 69.686 = **$15.31** below the stop line, not within $2 of $85.
