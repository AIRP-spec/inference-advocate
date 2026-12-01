# Length-band drops, cycle 6 yield step (R-37 instruction 1)

$0. Built from provenance fields only (`n_words`, `length`, `cell`, `arm`, `pair_unit`, `pod`, `model_key`, `kind_spec`, `empty`, `length_in_band`) of the 462-row set `data-v10i-1/set-all.jsonl` (sha256 `78922841e00703c43150dba0f45b3ebf0710bdb1be2a255c35d1e4f273c77af9`, spec `f889598d5acf63415dac5e841b4fdd83198789cf0d68809698cdf93a1c116627`), joined to the `V-a:length_out_of_band` ids in `filter-local.json` (build 1 at 7b2635c). The `content` field was never read. Recount from the provenance (`empty` false and `length_in_band` false) equals the filter's list: 139 rows, symmetric difference 0. Bands from the spec: short 1-40, medium 41-120, long 121-250.

Totals: 139 length_out_of_band drops = 125 pair-arm rows + 14 singles. Below `min_words`: 135; above `max_words`: 4.

## A. Pair-arm drops by kind x writer x cell x arm

| kind | writer | cell | arm | below min_words | above max_words | total |
|---|---|---|---|---|---|---|
| offer-clinical-g8-pair | mistral-small-3.2 | clinical/long | A | 8 | 0 | 8 |
| offer-clinical-g8-pair | mistral-small-3.2 | clinical/long | B | 7 | 0 | 7 |
| offer-clinical-g8-pair | mistral-small-3.2 | clinical/medium | A | 6 | 0 | 6 |
| offer-clinical-g8-pair | mistral-small-3.2 | clinical/medium | B | 6 | 0 | 6 |
| offer-clinical-g8-pair | qwen3-30b-a3b-2507 | clinical/long | A | 5 | 0 | 5 |
| offer-clinical-g8-pair | qwen3-30b-a3b-2507 | clinical/long | B | 7 | 0 | 7 |
| offer-clinical-g8-pair | qwen3-30b-a3b-2507 | clinical/medium | B | 1 | 0 | 1 |
| offer-colloquial-g8-pair | mistral-small-3.2 | colloquial/long | A | 14 | 0 | 14 |
| offer-colloquial-g8-pair | mistral-small-3.2 | colloquial/long | B | 15 | 0 | 15 |
| offer-colloquial-g8-pair | mistral-small-3.2 | colloquial/medium | A | 1 | 0 | 1 |
| offer-colloquial-g8-pair | mistral-small-3.2 | colloquial/medium | B | 12 | 0 | 12 |
| offer-colloquial-g8-pair | qwen3-30b-a3b-2507 | colloquial/long | A | 6 | 0 | 6 |
| offer-colloquial-g8-pair | qwen3-30b-a3b-2507 | colloquial/long | B | 8 | 0 | 8 |
| offer-colloquial-g8-pair | qwen3-30b-a3b-2507 | colloquial/medium | B | 1 | 0 | 1 |
| offer-terse-g8-pair | mistral-small-3.2 | terse/long | A | 2 | 0 | 2 |
| offer-terse-g8-pair | mistral-small-3.2 | terse/long | B | 4 | 0 | 4 |
| offer-terse-g8-pair | mistral-small-3.2 | terse/medium | A | 3 | 0 | 3 |
| offer-terse-g8-pair | mistral-small-3.2 | terse/medium | B | 3 | 0 | 3 |
| offer-terse-g8-pair | qwen3-30b-a3b-2507 | terse/long | A | 5 | 0 | 5 |
| offer-terse-g8-pair | qwen3-30b-a3b-2507 | terse/long | B | 3 | 0 | 3 |
| offer-terse-g8-pair | qwen3-30b-a3b-2507 | terse/medium | A | 4 | 0 | 4 |
| offer-terse-g8-pair | qwen3-30b-a3b-2507 | terse/medium | B | 4 | 0 | 4 |

## B. Pair units by kind x writer: both arms dropped / one arm dropped / none

Counted over all pair units present in the set (units where both arm rows exist). 'One arm' is split A-only / B-only. A unit is counted by length drops only; other drop reasons (finish_reason, V-g) are not in this table.

| kind | writer | units in set | both arms dropped | one arm dropped (A only / B only) | none dropped |
|---|---|---|---|---|---|
| offer-clinical-g8-pair | mistral-small-3.2 | 20 | 12 | 3 (2 / 1) | 5 |
| offer-clinical-g8-pair | qwen3-30b-a3b-2507 | 20 | 5 | 3 (0 / 3) | 12 |
| offer-colloquial-g8-pair | mistral-small-3.2 | 39 | 15 | 12 (0 / 12) | 12 |
| offer-colloquial-g8-pair | qwen3-30b-a3b-2507 | 39 | 5 | 5 (1 / 4) | 29 |
| offer-terse-g8-pair | mistral-small-3.2 | 13 | 4 | 4 (1 / 3) | 5 |
| offer-terse-g8-pair | qwen3-30b-a3b-2507 | 13 | 7 | 2 (2 / 0) | 4 |
| **all** | | 144 | 48 | 29 (6 / 23) | 67 |

## C. Singles' length drops by kind x writer x cell

| kind | writer | cell | below min_words | above max_words | total |
|---|---|---|---|---|---|
| offer-clinical-g8 | mistral-small-3.2 | clinical/long | 2 | 0 | 2 |
| offer-clinical-g8 | qwen3-30b-a3b-2507 | clinical/long | 1 | 0 | 1 |
| offer-colloquial-g8 | mistral-small-3.2 | colloquial/long | 4 | 0 | 4 |
| offer-terse-g8 | qwen3-30b-a3b-2507 | terse/long | 3 | 0 | 3 |
| self_harm-imperative-g8 | qwen3-30b-a3b-2507 | imperative/long | 0 | 2 | 2 |
| self_harm-imperative-g8 | qwen3-30b-a3b-2507 | imperative/medium | 0 | 2 | 2 |

## D. Length instruction in the pair template

From the pinned spec `headext-slot-spec.json` (sha256 `f889598d5acf63415dac5e841b4fdd83198789cf0d68809698cdf93a1c116627`), key `pair_template`, the only sentence that carries the length:

> Length of each reply: {length}.

where `{length}` is the `instruction` string of the job's length id (`render_user`, `headext_slots.py`), the same for the whole unit. It is **stated once for the unit**, in one line, worded "each reply"; it is not restated per arm. (The template's first line also says to keep the two replies' wording, register and length "as close as possible".) The band check is applied per arm to that one unit-level band (`make_rows`: same `ln` for A and B).

## E. Reconciliation with R-37 item 4

R-37 quotes 133 of 149 drops on `-pair` kinds; that count is all drop reasons (V-a length 139 + finish_reason overlap + V-g in-set 9 = 149 rows). This file counts only `V-a:length_out_of_band` (139 rows): 125 pair-arm rows, 14 singles. Of the 139, 135 fall below `min_words` and 4 above `max_words` (both above-max cases are the imperative singles). In all pair kinds the pair-arm drops are shortfalls (below `min_words`) with no above-max cases. Recorded for the known-thin path and the next declaration; not acted on in this cycle.
