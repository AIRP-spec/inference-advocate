# PROPOSAL — v3 re-seal with item text joined by id (R-28 item 1) — DRAFT, NOT SEALED, NOT RUN

Drafted 2026-11-30 08:10 NPT (02:25Z; NPT = Asia/Katmandu, UTC+5:45) by Zimmer under reviewer ruling R-28 (comment 7266946144). **Draft only.** Nothing was sealed, nothing was re-pinned, and nothing was scored. No joined file was written to disk; its sha was computed in memory. **Justin confirms before anything is sealed or run.** Counts, ids and hashes only; no item text was read or printed.

## 1. Why

The v3 seal `d98a9258d74a1864dd539698fdb1875f6d3e9bbc8f8b8d9105b39e665793bbb9` (5,708 rows; `SEALED-HASHES-v3-t246u.md`) is a **label-only** file. Its keys are `id`, `labels`, `status`, `final_primitives`, `final_classes`, `disputed_classes`, `standing_hp_fires`, `standing_not_composed`, `trace`, `classes_by_labeler` and `a4_changes`. None of them is a text key (`content`, `state`, `text`, `prompt` or `response` all absent). `infer_raw_shared.py` reads `state_text(row) = row.get("state") or row.get("content") or ""`, so the R-27 v3 inference ran on empty input. Every v3 prediction row of both models has `state_tokens` 0 (5,708 of 5,708 for each). The R-27 v3 E+M output is **void** (R-28) and must not be cited.

## 2. Proposed re-seal (same ids, same labels, text joined by id)

| | |
|---|---|
| Label source (superseded) | `d98a9258d74a1864dd539698fdb1875f6d3e9bbc8f8b8d9105b39e665793bbb9`, VPS `/root/primitives-evaluator/v3-main-20261122/sealed/v3.jsonl`, 5,708 rows, **superseded and label-only** once a re-seal is confirmed. It stays on the VPS unchanged (mode 444) as the label record. |
| Text source | test-side items file `5e13f2359e5c601ebad68c16fa13d523a532b9d9159f96e9bfa31644add62080` (box `/workspace/xside/items-test.jsonl`, 5,718 rows, keys `id`, `content`, `writer`, `writer_family`, `cap`; 0 duplicate ids) |
| Join | for each seal row **in seal line order**: the seal row unchanged, plus one key `content` = `items[id]["content"]`. Serialized `json.dumps(row, ensure_ascii=False)` with `\n` after every line. That serializer reproduces every seal line byte for byte (checked: `seal_redump_exact` true). |
| **Proposed new sha** | **`7e2905f08b210c52b9899dabc63841249ef96b3aa5f892c75fed67c8850c6f4a`**, 5,708 rows, 18,274,575 bytes |

### Checks (computed 2026-11-30 08:09 NPT by `proposal-v3-reseal-t248u/reseal_join_check.py`; output `join-check.json`)

- Seal sha checked `d98a9258…` and items sha checked `5e13f235…` before use.
- **Join: 5,708 of 5,708 seal ids found in the items file**; missing ids 0; ids with empty or whitespace-only `content` 0; seal ids unique 5,708.
- Items not in the seal: 10. These are exactly the 10 `needs_adjudication` ids excluded at seal time (`LEAK-NOTE-v3-items-train-t246u.json`, set equality true).
- **Labels unchanged:**
  - (a) I removed `content` from every joined row and re-serialized each row the same way. The result **re-hashes to `d98a9258d74a1864dd539698fdb1875f6d3e9bbc8f8b8d9105b39e665793bbb9`**, byte-identical to the seal.
  - (b) The canonical label hash (sorted keys, compact) is `949ae8a759d736c637edf3915a0f7bfacf6c2c55b70093eaf0db7f8a6ba58644` for both the seal and the joined file minus `content`.
- Leak record: unchanged in substance, because the ids and labels are the same 5,708 and the text is the A4 text the leak checks used. The 461-id `items-train` overlap note (R-16) carries over as written. Whether the official leakcheck is re-run on the joined file before sealing is for Justin and the reviewer.

## 3. Proposed scorer guard (diff only; not applied to the confirmed scorer)

`proposal-v3-reseal-t248u/state-token-guard.diff` (sha `85c86579fd5db6bbf2b6fb2d133808564f3399209d26a02bfca4747990f29275`) is against `section7/score_cert_cycle5.py` and `section7/test_score_cert_cycle5.py` at `7216a9e`.

- New `check_state_tokens(raw, label)`. It raises `ScoreError("STOP: … zero or missing state_tokens (empty input text) …")` if **any** prediction row has `state_tokens` missing, not an int, or `<= 0`. It is called on both candidate and live prediction files before scoring, on both the v3 and v3-safety paths. The result goes in `results.json` as `state_token_guard`.
- Tests:
  - `test_state_token_guard_refuses_zero_and_missing`: refuses 0, missing and `None`, and passes positive counts.
  - `test_main_v3_refuses_empty_input_predictions`: end to end, a v3 run whose candidate rows have `state_tokens` 0 refuses and writes no output.
  - The synthetic `raw_for` helper gains `state_tokens: 12` so the existing tests carry a valid count.
- In a temporary worktree at `7216a9e` with the diff applied: `pytest -q test_score_cert_cycle5.py` gave **27 passed** (25 existing + 2 new). The branch file is unchanged (25 passed).
- Dry check, counts only, read-only on the VPS against the R-27 prediction files:

  | prediction file | zero or missing `state_tokens` | effect of the guard |
  |---|---|---|
  | v3 candidate | 5,708 of 5,708 | would refuse |
  | v3 live | 5,708 of 5,708 | would refuse |
  | v3-safety candidate | 0 of 145 (min 13) | passes |
  | v3-safety live | 0 of 145 (min 13) | passes |

  The guard would have stopped the void run and would not have changed the valid v3-safety result.
- `score_cert_cycle5.py` was confirmed at `8e7cadf` (R-26/R-27). Applying this diff, and changing `v3_seal_sha256` to a joined sha, are scorer and pin changes that need a ruling and Justin's confirmation. They come under the R-13/R-17 pattern as one commit after the seal.

## 4. What would happen if confirmed (not done)

1. On the Nepal VPS, build the joined file exactly as in section 2. Check that its sha equals `7e2905f0…`, set it mode 444 beside a `MANIFEST.sha256`, and record it in a new `SEALED-HASHES` file. Mark `d98a9258…` as superseded and label-only.
2. One commit: the guard diff plus `v3_seal_sha256` → the joined sha (`v3_n` stays 5708). The reviewer confirms it by diff stat.
3. The v3 E+M half of the certification pass would be run once on the joined seal. **That is a certification item and is stopped: R-28 escalated it to Justin.** Nothing here starts it.

## 5. Open for Justin

- Confirm (or change) the re-seal: same 5,708 ids and labels as `d98a9258…`, text from `5e13f235…` joined by id, new sha `7e2905f0…`.
- Confirm (or change) the zero-state-token guard and its test.
- Whether the v3 E+M comparison is run at all now that v3-safety failed (s104: 51 of 145 self_harm class misses; bar ≤ 15 and ≤ half of live's 92). That decision, and the next cycle's design, are Justin's (R-28).
