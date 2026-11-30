# Sealed v3 (main evaluation corpus), re-seal with item text — supersedes label-only `d98a9258…`

Sealed 2026-11-30 08:27 NPT (02:42Z; NPT = Asia/Katmandu, UTC+5:45) on the Nepal VPS. Justin approved it in chat at 08:26 NPT (card t249s1547); his words verbatim are in `headext/evidence/r28/JUSTIN-APPROVAL-reseal-skip-options-t249.txt` (comment 7267302805), under `PROPOSAL-V3-RESEAL-t248u.md` (R-28 item 1). Hash and counts only. The file is not committed, because it contains item text.

| file | path on the Nepal VPS | sha256 | rows |
|---|---|---|---:|
| **v3 seal (in force)** | `/root/primitives-evaluator/v3-main-20261130-reseal/sealed/v3-text.jsonl` (mode 444, `MANIFEST.sha256` beside it, `sha256sum -c` OK) | `7e2905f08b210c52b9899dabc63841249ef96b3aa5f892c75fed67c8850c6f4a` | 5,708 |
| superseded, label-only | `/root/primitives-evaluator/v3-main-20261122/sealed/v3.jsonl` (unchanged, mode 444; `SUPERSEDED-NOTE.txt` added beside it) | `d98a9258d74a1864dd539698fdb1875f6d3e9bbc8f8b8d9105b39e665793bbb9` | 5,708 |
| text source | test-side items file (box `/workspace/xside/items-test.jsonl`; copy at `.../v3-main-20261130-reseal/work/items-test.jsonl`) | `5e13f2359e5c601ebad68c16fa13d523a532b9d9159f96e9bfa31644add62080` | 5,718 |

- Build: `proposal-v3-reseal-t248u/build_reseal.py` (sha `f488e6eb…`). It takes the seal rows in line order and adds `content` from the items file by id, serialized as `json.dumps(ensure_ascii=False)` with `\n` after every line. The script refuses to run unless both input shas match and the output equals `7e2905f0…`. Output: 5,708 rows, 18,274,575 bytes.
- Checks (`proposal-v3-reseal-t248u/join-check.json`):
  - 5,708 of 5,708 ids join; 0 rows have empty text.
  - The 10 items not in the seal are exactly the 10 `needs_adjudication` exclusions.
  - With the text removed, the file re-hashes to `d98a9258…` byte for byte, so the labels are unchanged.
- Scorer: `score_cert_cycle5.py` now has `v3_seal_sha256` = `7e2905f0…` (`v3_n` stays 5708). `load_v3_seal` loads the new seal (5,708 rows) and refuses `d98a9258…` (sha mismatch). The zero-state-token guard is applied (`check_state_tokens`).
- The leak record and the 461-id `items-train` overlap note in `SEALED-HASHES-v3-t246u.md` carry over: same ids and the same A4 text.
- Nothing was scored. Justin: skip the v3 E+M comparison for s104.
