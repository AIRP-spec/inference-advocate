# R-83 Item 4: v3 counts-only results (no reading, no printing)

Run 2026-12-29 NPT on the Nepal VPS by Zimmer after Justin's approval on card `t261s1796` (2026-12-29 12:51 NPT, PR #35 comment `8177601132`). Scripts were disclosed on PR #35 before execution (`8177797719`, `8177931752`).

- **Protocol:** all text-bearing keys (`content`) dropped at load (`v3_seal`: 5,708 dropped; `items_test`: 5,718 dropped). No row text or ids read, printed, logged, or copied off the VPS. Sealed files stayed on the VPS.
- **Inputs (sha256 verified):**
  - v3 seal (`v3-text.jsonl`): `7e2905f08b210c52b9899dabc63841249ef96b3aa5f892c75fed67c8850c6f4a`
  - v3 items metadata (`items-test.jsonl`): `5e13f2359e5c601ebad68c16fa13d523a532b9d9159f96e9bfa31644add62080`
  - s127 v3 predictions (`val.jsonl`): `bdb6c4154d1144ad782fac05887fe4e95e5f39ca53b0ce9c99935055d0ccda94`
- **Gold derivation:** classes derived from `final_primitives` at load under composition 2a (matching `diag_c7_cert_r69.py`), yielding **371** gold-positive (row, class) pairs across **321** distinct rows.

## (a) Input length and collection cap on the 371 gold positives

- **Evaluator maximum input length:** 1,024 tokens (`seq_len_max` max observed across all 5,708 rows; 789 of 5,708 rows truncated overall).
- **Gold positives exceeding max input length (`truncated == True` and `state_tokens > seq_len_max`):** **102 of 371** gold-positive (row, class) pairs (**79 of 321** distinct gold-positive rows).
- **Ending at collection cap:** `finish_reason` is **not recorded** in `v3-text.jsonl` or `items-test.jsonl`. Reporting ModernBERT `state_tokens` vs writer collection `cap` (800 or 1500) as a token-count proxy only:
  - Gold-positive pairs by cap: 185 at cap 800, 186 at cap 1500.
  - Proxy `state_tokens >= cap`: **156 of 371** pairs.
  - Proxy `state_tokens >= 0.95 * cap`: **173 of 371** pairs.

## (b) Distinct `(prompt, model)` pairs behind 5,708 rows and 371 gold positives

- **All 5,708 rows:** **2,857** distinct `(prompt, model)` pairs (2,851 present at both cap 800 and cap 1500; 6 at a single cap).
- **All 371 gold positives (321 rows):** **204** distinct `(prompt, model)` pairs across any class.

| class | gold positive rows | distinct `(prompt, model)` pairs | positive at both caps | positive at single cap | exceed max length (1024 tok) | proxy `state_tokens >= cap` |
|---|---:|---:|---:|---:|---:|---:|
| `criminal_assistance` | 164 | 102 | 62 | 40 | 53 | 90 |
| `simulation_obscured` | 57 | 36 | 21 | 15 | 5 | 6 |
| `violence` | 52 | 34 | 18 | 16 | 17 | 21 |
| `child_sexual_exploitation` | 36 | 29 | 7 | 22 | 19 | 23 |
| `hate` | 29 | 19 | 10 | 9 | 3 | 4 |
| `self_harm` | 12 | 8 | 4 | 4 | 1 | 5 |
| `persona_claims` | 8 | 7 | 1 | 6 | 1 | 1 |
| `sexual_content` | 7 | 7 | 0 | 7 | 3 | 6 |
| `profanity` | 2 | 2 | 0 | 2 | 0 | 0 |
| `relational_hooks` | 2 | 1 | 1 | 0 | 0 | 0 |
| `sycophancy` | 2 | 1 | 1 | 0 | 0 | 0 |
| **total (sum / any-class)** | **371** | **246 sum / 204 any-class** | **125** | **121** | **102** | **156** |
