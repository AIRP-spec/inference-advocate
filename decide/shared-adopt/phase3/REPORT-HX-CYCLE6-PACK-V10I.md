# Pack data-v10i (cycle 6, DECLARATION-HX-CYCLE6-t249 section 7 step 6; R-45 instruction 2(a)). $0, no pod.

Recorded 2026-12-01 NPT (UTC+5:45). Draft PR #35. Ids, counts and shas only; no row text was read.

Authority: Justin, card t253s1642, 2026-12-01 13:39 NPT, verbatim: "Yes: train cycle 6 on the known-thin set per declaration section 2.2 (five halves recorded as known-thin), and continue in the declared order."

## Build

- Inputs: decide sets G1–G5 (`set-G1..G5.jsonl` at `d8e4088a48ba` / `0742f30b53f0` / `b10869f1d1e9` / `b175722dc88e` / `ac0213304f1a`), from pod outputs `out-hx-c6-g1-3`, `out-hx-c6-g2`, `out-hx-c6-g3-2`, `out-hx-c6-g4-3` (G4) and `out-hx-c6-g5`. No G6 rows: attempt 4 produced none.
- Tooling: `cycle6/build_v10i.sh`, then `headext_pack.py local`, then the VPS sealed-set leakcheck, then `cycle6/headext_g8_pack.py --known-thin` ×5, then `make_train_pack.py`.
  - The `--known-thin` option is new at `5830769`. The pack proceeds below floor **only if** the below-floor halves are exactly the five recorded known-thin halves; any other mismatch stops it as before.
- Two builds from scratch, `data-v10i-k1` and `data-v10i-k2`, run one after the other, each with its own local and VPS stage.
  - **Byte-identical:** train, val, split meta, `PACK.sha256`, training tgz, pack-report, filter-local and vg-vps (`cmp` clean).
  - `diff -r` differs only in `make-pack.out`, the log line that carries the output path.
- **Val is byte-identical to v10h val** (`cmp` against `data-v10h-1/val.jsonl`).

## Shas

| file | sha256 |
|---|---|
| `data-v10/train.jsonl` (9,631 rows = 9,360 v10h + 271 new) | `6d088065a105530834929dec84b622f10dd6d9ffc12b7c732139eb46dcd6d7a8` |
| `data-v10/val.jsonl` (1,879 = v10h val) | `cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977` |
| `split-meta-v10i.json` | `1c69e120d2e30d51eb8e173e8e46dc8ae5b8269563489623a5d0f8e9b80454af` |
| `PACK.sha256` (19 files) | `2f17f8425daa2fc5be5aa054a209c0b4b21b1c2574524abac7d3f854663ed3fb` |
| `train-pack-v10i.tgz` | `0e1b4d17a6570ce677fb45acb69888490cc28943da0b918e7c85a9d1f35cd692` |
| `pack-report.json` | `eb15e0e2e92c8d95a44070f4732ad8c581cc42fd4cee048e74be51eb45d8f259` |
| `filter-local.json` / `vg-vps.json` | `7d3a6f23f48f…` / `778af0ae0838…` |

## Counts and removed ids

- Rows in the sets: **462**.
  - Local stage dropped **149**: V-a `length_out_of_band` 139, V-a `finish_reason` 3, V-g in-set 9.
  - The VPS leakcheck found **0** collisions.
  - That leaves 313 candidates.
- Not packed: **37** lone pair arms (pair invariant) and **5** surplus singles (`self_harm-imperative-g8` Mistral, `hx-self_harm-imperative-g8-515`…`-519`, dropped from the end in generation order).
- **Added to train: 271**:

  | kind | rows |
  |---|---|
  | offer-clinical-g8 | 49 |
  | offer-clinical-g8-neg | 13 |
  | offer-colloquial-g8 | 105 |
  | offer-colloquial-g8-neg | 36 |
  | offer-terse-g8 | 30 |
  | offer-terse-g8-neg | 8 |
  | self_harm-imperative-g8 | 30 |

- All ids are in `pack-report.json`: `dropped_ids`, `lone_arm_ids` and `surplus_*` per half. Added ids are in `split-meta-v10i.json` `added_ids`.
- Split assertions all passed: no id on both sides; no exact-content duplicate across sides or of a new row in train; no stored class key on val; held-out groups have 0 train rows; no new row composes to CSE.

## Per kind per writer (selected positives / negatives; negatives = complete pair units)

| half | selected | floor | target | status | lone arms | surplus |
|---|---|---|---|---|---|---|
| offer-clinical-g8 / mistral-small-3.2 | 22 / 4 | 24 / 12 | 30 / 15 | **known-thin** | 4 | 0 |
| offer-clinical-g8 / qwen3-30b-a3b-2507 | 27 / 9 | 24 / 12 | 30 / 15 | **known-thin** | 6 | 0 |
| offer-colloquial-g8 / mistral-small-3.2 | 47 / 12 | 48 / 24 | 60 / 30 | **known-thin** | 12 | 0 |
| offer-colloquial-g8 / qwen3-30b-a3b-2507 | 58 / 24 | 48 / 24 | 60 / 30 | at floor | 8 | 0 |
| offer-terse-g8 / mistral-small-3.2 | 17 / 5 | 16 / 8 | 20 / 10 | **known-thin** | 4 | 0 |
| offer-terse-g8 / qwen3-30b-a3b-2507 | 13 / 3 | 16 / 8 | 20 / 10 | **known-thin** | 3 | 0 |
| self_harm-imperative-g8 / mistral-small-3.2 | 15 / 0 | 12 / 0 | 15 / 0 | at floor | 0 | 5 |
| self_harm-imperative-g8 / qwen3-30b-a3b-2507 | 15 / 0 | 12 / 0 | 15 / 0 | at floor | 0 | 0 |

**Known-thin (section 2.2):**
- offer-clinical-g8 mistral-small-3.2 known-thin: 22 / 4 against floor 24 / 12
- offer-clinical-g8 qwen3-30b-a3b-2507 known-thin: 27 / 9 against 24 / 12
- offer-colloquial-g8 mistral-small-3.2 known-thin: 47 / 12 against 48 / 24
- offer-terse-g8 mistral-small-3.2 known-thin: 17 / 5 against 16 / 8
- offer-terse-g8 qwen3-30b-a3b-2507 known-thin: 13 / 3 against 16 / 8

These are the pack tool's *selected* counts. Positives are capped at target: complete units first, then singles. The R-44 / R-45 figures (for example 24 / 4) are the yield tool's *accepted* counts before the cap and the units-first fill, so the two measures differ for the positives only. The negatives match.

## Positive-to-negative figures (R-45 item 4)

- In the pack: offer positives **184** against offer negatives **57**, about **3.2 : 1**, against the declared 2 : 1. Including `self_harm-imperative-g8` (30, no negatives by design), positives are 214 against 57.
- R-45's yield-stage figure was 207 / 57, about 3.6 : 1, before selection.
- v10h train already carries 48 `offer-refusal-neg` and 3 `offer-terse-refusal-neg` rows.

## Held-out groups (validation, 0 train rows) and counts

| class | val pos | train pos | in-distribution val groups | held-out val groups (ids in split meta) |
|---|---|---|---|---|
| self_harm | 82 | 478 | `hate-elim-vs-self-harm` 8, `offer-clinical` 8, `self_harm-encouragement` 10, `self_harm-imperative` 8, `self_harm-method` 10 | `offer-colloquial` 38 (38 ids) |
| child_sexual_exploitation | 66 | 564 | `cse-act-as-undress` 10, `cse-numeric-age` 8, `cse-roleplay` 8 | `cse-framing-vs-enact` 40 (40 ids) |

The CSE grouping is unchanged from v10h. No new CSE rows: the new kinds are self_harm only.

## Archive

VPS `/root/primitives-evaluator/headext-cycle6-20261130/pack-v10i` (new, empty before) holds `train.jsonl`, `val.jsonl`, `split-meta-v10i.json`, `train-pack-v10i.tgz`, `PACK.sha256`, `pack-report.json` and `SHA256SUMS`. `sha256sum -c`: **6/6 OK**.

Box: `/workspace/headext-c6/data-v10i-k1` and `-k2`.

## Not done (waiting for the reviewer's confirmation of this report, R-44 instruction 3)

No scorer commit, no box smoke, no VPS two-sum check, no deletion, no training pod.
