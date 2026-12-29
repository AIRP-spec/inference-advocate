# Yield step after G1 to G5 (R-36 instruction 5, first half). Ids, counts and hashes only.

Pods used (G4 from attempt 3): out-hx-c6-g1-3, out-hx-c6-g2, out-hx-c6-g3-2, out-hx-c6-g4-3, out-hx-c6-g5.
`decide` run on G4 (`out-hx-c6-g4-3`) and G5 (G1 to G3 decide files already existed):
- G4: 99 of 99 label and v4 coverage for both checkers; A13 stop false; **A23 both-checker flag: 1 row (offer-terse-g8)** deleted; one-flag definition checks 4 (kept); set 98 rows, sha `b175722d...`.
- G5: 20 of 20 coverage; no stop; no both-flag deletions; one-flag definition check 1 (kept); set 20 rows, sha `ac021330...`.
Seed-OSS n_true 2 and Nemotron n_true 4 for G4 (reused Nemotron file), consistent with 1 row flagged by both.

Build 1 (`cycle6/build_v10i.sh`, 32 s): 462 rows in the five sets; local stage dropped **149** (V-a length_out_of_band 139, V-a finish_reason 3, V-g in-set 9); VPS sealed-set leakcheck 0 collisions; 313 candidates.
Yield (pack tool, floor 80 % per kind per writer half): **stopped, five halves below floor** (pos_short/neg_short from target):
- offer-clinical-g8 | mistral: 8 / 11 (selected pos 22, units 4 of floor 24 / 12)
- offer-clinical-g8 | qwen: 3 / 6 (27, 9)
- offer-colloquial-g8 | mistral: 13 / 18 (47, 12 of floor 48 / 24)
- offer-terse-g8 | mistral: 3 / 5 (17, 5)
- offer-terse-g8 | qwen: 7 / 7
Below floor means the declared single shared top-up G6 applies (section 2.5/6). No pack was written; no training pod was created.
Most of the loss is pair arms: 139 `length_out_of_band` drops leave 4+6+12+4+... lone arms (ids in pack-report.json `lone_arm_ids`), which the pair invariant excludes.
