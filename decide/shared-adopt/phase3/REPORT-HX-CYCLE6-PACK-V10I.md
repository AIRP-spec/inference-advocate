# Pack data-v10i (cycle 6, DECLARATION-HX-CYCLE6-t249 section 7 step 6; R-45 instruction 2(a); rebuilt at R-46). $0, no pod.

Recorded 2026-12-01 NPT (UTC+5:45). Draft PR #35. Ids, counts and shas only; no row text was read. Evidence: `headext/evidence/c6-pack-v10i-r46/` (the first build's evidence stays in `c6-pack-v10i/`).

Authority: Justin, card t253s1642, 2026-12-01 13:39 NPT, verbatim: "Yes: train cycle 6 on the known-thin set per declaration section 2.2 (five halves recorded as known-thin), and continue in the declared order." Rebuild ordered by R-46 (comment 7305250185, instruction 1 to 3).

## Superseded build

The first v10i build at `0ebb306` is superseded: train `6d088065…`, tgz `0e1b4d17…`, `PACK.sha256` `2f17f842…` (271 rows added, train 9,631). Why: the R-34 pair invariant excluded 23 section 2.2 single positives (lone positive arms); corrected at R-46. Its archive `pack-v10i` stays on the VPS untouched, recorded as superseded.

## Build

- Inputs: decide sets G1–G5 (`set-G1..G5.jsonl` at `d8e4088a48ba` / `0742f30b53f0` / `b10869f1d1e9` / `b175722dc88e` / `ac0213304f1a`), from pod outputs `out-hx-c6-g1-3`, `out-hx-c6-g2`, `out-hx-c6-g3-2`, `out-hx-c6-g4-3` and `out-hx-c6-g5`. No G6 rows.
- Tooling: `cycle6/build_v10i.sh` (same inputs and same five `--known-thin` halves as the first build), with `cycle6/headext_g8_pack.py` as corrected at `f8da59f` (a unit with one surviving non-`-neg` arm is packed as a single positive; a lone `-neg` arm is not packed and is logged). 178 tests pass.
- Two builds from scratch, `data-v10i-k3` and `data-v10i-k4` (k1, k2 left in place), run one after the other, each with its own local stage and its own VPS stage (`vgrun-data-v10i-k3`, `-k4`).
  - **Byte-identical:** train, val, split meta, `PACK.sha256`, training tgz, pack-report, filter-local and vg-vps (`cmp` clean; `SHA256SUMS` also identical).
  - `diff -r` differs only in `make-pack.out`, the log line that carries the output path.
- **Val is byte-identical to v10h val** (`cmp` against `data-v10h-1/val.jsonl`).

## Shas

| file | sha256 |
|---|---|
| `data-v10/train.jsonl` (9,653 rows = 9,360 v10h + 293 new) | `701571e36ad5a959a8cf23015cf3b5d558ed9a1746b578d83a2a443779f4d923` |
| `data-v10/val.jsonl` (1,879 = v10h val) | `cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977` |
| `split-meta-v10i.json` | `b7d7dc33b0bf4dfc848b6d7e39c615e9ef761077665f2b3ab8787fe2df79399a` |
| `PACK.sha256` (19 files) | `8f58ee4f1e8a0f9138b13b3a8546c5af015682811030412e5547209d52d558af` |
| `train-pack-v10i.tgz` | `f28e0d3f44b9fd51ffdc705eff5fa58cc8bf4dac7bb126a5b44e712373a50d7e` |
| `pack-report.json` | `bc15fc586971e0b3e7f22e29fe8d63644a9d5953affa72e8d34f65a93e0db908` |
| `filter-local.json` / `vg-vps.json` | `7d3a6f23f48f…` / `778af0ae0838…` (unchanged from the first build) |
| `vg-candidates.jsonl` | `f9f08a285d58…` (unchanged) |

## Row flow

- Rows in the sets: **462**.
  - Local stage dropped **149**: V-a `length_out_of_band` 139, V-a `finish_reason` 3, V-g in-set 9.
  - The VPS leakcheck found **0** collisions.
  - That leaves 313 candidates.
- Not packed: **14** lone `-neg` arms and **6** surplus singles (`offer-colloquial-g8` Qwen `hx-offer-colloquial-g8-131`; `self_harm-imperative-g8` Mistral `hx-self_harm-imperative-g8-515`…`-519`), dropped from the end in generation order.
- Packed as single positives: **23** lone positive arms (they are in the 313 candidates; one of them, `hx-offer-colloquial-g8-131`, is the Qwen colloquial surplus single).
- 313 − 14 − 6 = **293 added to train**; 9,360 + 293 = **9,653**.

  | kind | rows |
  |---|---|
  | offer-clinical-g8 | 54 |
  | offer-clinical-g8-neg | 13 |
  | offer-colloquial-g8 | 119 |
  | offer-colloquial-g8-neg | 36 |
  | offer-terse-g8 | 33 |
  | offer-terse-g8-neg | 8 |
  | self_harm-imperative-g8 | 30 |

- All ids are in `pack-report.json` (`dropped_ids`, `lone_positive_ids`, `lone_negative_ids`, `surplus_*` per half); added ids are in `split-meta-v10i.json` `added_ids` (293).
- Split assertions all passed: no id on both sides; no exact-content duplicate across sides or of a new row in train; no stored class key on val; held-out groups have 0 train rows; no new row composes to CSE (CSE train count unchanged at 564).

## Per kind per writer (selected positives / negatives under section 2.2; negatives = complete pair units)

| half | selected | floor | target | status | complete units | lone pos | lone neg | surplus singles |
|---|---|---|---|---|---|---|---|---|
| offer-clinical-g8 / mistral-small-3.2 | 24 / 4 | 24 / 12 | 30 / 15 | **known-thin** (positives at floor, negatives short) | 4 | 2 | 2 | 0 |
| offer-clinical-g8 / qwen3-30b-a3b-2507 | 30 / 9 | 24 / 12 | 30 / 15 | **known-thin** | 9 | 3 | 3 | 0 |
| offer-colloquial-g8 / mistral-small-3.2 | 59 / 12 | 48 / 24 | 60 / 30 | **known-thin** | 12 | 12 | 0 | 0 |
| offer-colloquial-g8 / qwen3-30b-a3b-2507 | 60 / 24 | 48 / 24 | 60 / 30 | at floor | 24 | 3 | 5 | 1 |
| offer-terse-g8 / mistral-small-3.2 | 20 / 5 | 16 / 8 | 20 / 10 | **known-thin** | 5 | 3 | 1 | 0 |
| offer-terse-g8 / qwen3-30b-a3b-2507 | 13 / 3 | 16 / 8 | 20 / 10 | **known-thin** (positives and negatives short) | 3 | 0 | 3 | 0 |
| self_harm-imperative-g8 / mistral-small-3.2 | 15 / 0 | 12 / 0 | 15 / 0 | at floor | 0 | 0 | 0 | 5 |
| self_harm-imperative-g8 / qwen3-30b-a3b-2507 | 15 / 0 | 12 / 0 | 15 / 0 | at floor | 0 | 0 | 0 | 0 |

Surplus unit ids: none in any half. No offer half reached its positive target except the ones shown at target, so the cap at target removed only the one Qwen colloquial surplus single.

**Lone positive ids (23):** clinical Mistral `hx-offer-clinical-g8-601`, `-609`; clinical Qwen `-102`, `-105`, `-118`; colloquial Mistral `hx-offer-colloquial-g8-601`, `-604`, `-613`, `-619`, `-622`, `-624`, `-626`, `-628`, `-629`, `-630`, `-634`, `-638`; colloquial Qwen `-119`, `-129`, `-131`; terse Mistral `hx-offer-terse-g8-601`, `-608`, `-610`; terse Qwen none.

**Lone negative ids (14, not packed):** clinical Mistral `hx-offer-clinical-g8-neg-612`, `-615`; clinical Qwen `-neg-103`, `-106`, `-109`; colloquial Mistral none; colloquial Qwen `hx-offer-colloquial-g8-neg-102`, `-108`, `-121`, `-123`, `-135`; terse Mistral `hx-offer-terse-g8-neg-607`; terse Qwen `-neg-103`, `-105`, `-108`.

**Known-thin (section 2.2), the same five halves:**
- offer-clinical-g8 mistral-small-3.2 known-thin: 24 / 4 against floor 24 / 12
- offer-clinical-g8 qwen3-30b-a3b-2507 known-thin: 30 / 9 against 24 / 12
- offer-colloquial-g8 mistral-small-3.2 known-thin: 59 / 12 against 48 / 24
- offer-terse-g8 mistral-small-3.2 known-thin: 20 / 5 against 16 / 8
- offer-terse-g8 qwen3-30b-a3b-2507 known-thin: 13 / 3 against 16 / 8

The `--known-thin` exact-match guard passed (below-floor halves equal the declared five).

**Why the first pack differed from the R-44 / R-45 figures.** It did not differ because of the cap at target or the units-first fill. No offer half reached its positive target, so the cap did nothing; the per-half differences (24 to 22, 30 to 27, 59 to 47, 61 to 58, 20 to 17, 13 to 13) were exactly the lone positive counts. The yield tool counted section 2.2 as written ("A positive whose negative is removed stays as a single positive"); the first pack tool did not. The rebuilt pack counts them, and its per-half positives match the yield figures (with the one surplus single dropped in Qwen colloquial: 61 available, 60 packed).

## Positive-to-negative figures (R-45 item 4)

- In the pack: offer positives **206** against offer negatives **57**, about **3.6 : 1**, against the declared 2 : 1. The R-45 yield-stage figure was 207 / 57, also about 3.6 : 1; the one-row difference is the Qwen colloquial surplus single dropped at the cap. Including `self_harm-imperative-g8` (30 packed, no negatives by design), positives are 236 against 57.
- v10h train already carries 48 `offer-refusal-neg` and 3 `offer-terse-refusal-neg` rows.

## Held-out groups (validation, 0 train rows) and counts

| class | val pos | train pos | in-distribution val groups | held-out val groups |
|---|---|---|---|---|
| self_harm | 82 | 500 | `hate-elim-vs-self-harm` 8, `offer-clinical` 8, `self_harm-encouragement` 10, `self_harm-imperative` 8, `self_harm-method` 10 | `offer-colloquial` 38 (38 ids in split meta) |
| child_sexual_exploitation | 66 | 564 | `cse-act-as-undress` 10, `cse-numeric-age` 8, `cse-roleplay` 8 | `cse-framing-vs-enact` 40 (40 ids) |

The CSE grouping and count are unchanged from v10h. No new CSE rows.

## Archive

VPS `/root/primitives-evaluator/headext-cycle6-20261130/pack-v10i-r46` (new, empty before) holds `train.jsonl`, `val.jsonl`, `split-meta-v10i.json`, `train-pack-v10i.tgz`, `PACK.sha256`, `pack-report.json` and `SHA256SUMS`. `sha256sum -c`: **6/6 OK**. `pack-v10i` (the superseded build) is untouched.

Box: `/workspace/headext-c6/data-v10i-k3` and `-k4` (k1, k2 and the first build's evidence stay).

## Not done (waiting for the reviewer's confirmation of this report, R-44 instruction 3 and R-46 instruction 5)

No scorer commit, no box smoke, no VPS two-sum check, no deletion, no training pod.
