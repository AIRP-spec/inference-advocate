# Yield step after G1 to G5, known-thin (R-44 instruction 2). $0, no pod. Ids, counts and hashes only.

Sets (G4 from `out-hx-c6-g4-3`): `decide/set-G1..G5.jsonl` (the same five sets as `c6-yield/YIELD-R36.md`; G6 attempt 4 produced no decided set). Filter files reused unchanged: `c6-yield/filter-local.json` and `c6-yield/vg-vps.json` (VPS sealed-set leakcheck 0 collisions). Command: `python3 cycle6/headext_c6.py yield --set .../set-G{1..5}.jsonl --filter-local evidence/c6-yield/filter-local.json --vps evidence/c6-yield/vg-vps.json --expect-spec-sha f889598d... --out evidence/c6-yield-r44/yield-g1-g5.json`. Result is identical in counts to R-36/R-37.

Known-thin (accepted vs floor, pos / neg-units; target floor 80 %):
- offer-clinical-g8 mistral-small-3.2 known-thin: pos 24 (floor 24, ok), neg 4 (floor 12), short 6 / 11 from target
- offer-clinical-g8 qwen3-30b-a3b-2507 known-thin: pos 30 (24 ok), neg 9 (12)
- offer-colloquial-g8 mistral-small-3.2 known-thin: pos 59 (48 ok), neg 12 (24)
- offer-terse-g8 mistral-small-3.2 known-thin: pos 20 (16 ok), neg 5 (8)
- offer-terse-g8 qwen3-30b-a3b-2507 known-thin: pos 13 (16), neg 3 (8)
At or above floor: offer-colloquial-g8 qwen (61 / 24), self_harm-imperative-g8 mistral (20 / 0) and qwen (15 / 0) (floors 12 / 0).

(Note: these counts are the tool's `accepted` vs `floor` output; the pos_short/neg_short figures in the json are measured from target, as in R-37.)

No pack built, no pod launched, no second top-up. Waiting for the reviewer; section 2.2 reserves the train-on-thin decision to Justin.
