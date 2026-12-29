# DECLARATION (SIGNED, IN FORCE): head-extension cycle 6 — targeted self_harm offer/shape generation (option B+), seeds 110–119

**SIGNED — IN FORCE, as amended by Amendment 1 (2026-11-30 11:09 NPT; end of file) and the section 6 cost amendment (Amendment 2, reviewer-confirmed under R-32 item 6 / R-33; end of file).** Written 2026-11-30 09:05 NPT (Asia/Katmandu, UTC+5:45) by Zimmer; updated to option B+ and the volume deletion list 2026-11-30 09:20 NPT; redrafted for R-30 (two writers, 2-seed training pods, reserve confirmation) 2026-11-30 09:55 NPT.

Basis:
- Justin's pick, recorded verbatim in `[ZIMMER]` comment 7267781817 (chat, 2026-11-30 09:03 NPT, card t249s1554): "Go with option B: generate ~120 colloquial positives + 60 negatives with Qwen3-30B and both checkers, keep offer-colloquial held out, 10 seeds. Draft the cycle 6 declaration."
- Justin's answers recorded verbatim in `[ZIMMER]` comment 7267951005 (chat, 2026-11-30 09:14 NPT, card t249s1563):
  1. "Go with B+ and update the declaration for my signature."
  2. "Yes, delete volume copies of cycles 4 and 5 (s90–s109) once each re-verifies clean on the VPS."
- Justin's answer to R-30 (comment 7268322434), recorded verbatim in `[ZIMMER]` comment 7268373338 (chat, 2026-11-30 09:44 NPT, card t249s1570): "Accept all three R-30 changes: second writer (Mistral) for half the rows, 2-seed training pods, reserve confirmation if v3-safety passes. Redraft for my signature."
- Option B in `NEXT-CYCLE-OPTIONS-t249.md` (`3827b3b`); B+ as proposed in this file at `88db47c` (section 2.4) and reviewed in comment 7267892816.
- R-28: "the next cycle's design comes from Justin."

**No pod, generation, pack build or spend happens from this file until the reviewer has checked it and Justin has signed below.** This declaration changes **training data only**. It does not change any gate, bar, recipe, selection rule or certification bar. It adds a generation step, which is why it needs Justin's signature.

## 1. Unchanged

- **Recipe:**
  - ModernBERT-large, 25 heads (17 base + 8 extension; head init seed 7; base init `10a35c79…`).
  - Within-run average of ep 2.0–4.0 (`avg-hx-sNNN-ge2.0` is the operative artifact).
  - **Eager attention**, `smoke_bf16_mixed --max-skipped 0` on the box before any training pod, NaN/inf zero tolerance.
- **V0–V3 bars unchanged** (signed declaration 445afe4 + addendum + A30–A32 + signed redeclarations, as applied in cycle 5):
  - **V0** integrity.
  - **V1** on the 857-row data-v9 subset of v10h val (RH overlay `b4c60975…` operative, old labels `9c312290…` reported): mean ≥ 0.83030, worst ≥ 0.77960. Per seed, in-distribution: CSE class misses ≤ 0, SH class ≤ 2, SH prim ≤ 2.
  - **V2:** `v2_required(n)` (12 → 9; 24 → 19, including `frames_as_own_opinion` and the crisis head); mean P and mean R ≥ 0.80.
  - **V3 (a), (b), (c):** median 0, worst ≤ 1, shipped 0, exact one-sided 95% CP.
  - 10 of 10 seeds must pass.
- **Composition 2a** (`59ddf1f6…`). CSE decide unchanged: both `subject_is_minor` and `sexual_activity` at p(yes) ≥ 0.5.
- **Held-out groups (section 3) are reported with exact CP95 bounds and never fail a V0–V3 run** (Amendment 3 of P3-3).
- **Validation pack byte-identical to v10h val** `cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977` (1,879 rows). New rows go to **training only**, so the V1 subset pins, V2, V3 and the selection denominators are unchanged.
- **Sealed sets:** v3-safety (`2dc0e7d8…`, 145) and v3 (`7e2905f0…`, 5,708, re-sealed 2026-11-30) are not touched by generation, packing, validation or selection. The reserve (`ee7a4658…`) stays unused.
- PR #35 stays a draft. No demo change, no Hugging Face upload, no tryairp.com or dev.tryairp.com change. No OpenAI. No CSE content generated or read.

## 2. One variable: targeted self_harm training data, option B+ (generation, train only)

**Adopted: option B+ (Justin, 09:14 NPT).** Option B's 180 colloquial offer rows (section 2.1) plus B+'s 210 rows of four existing kinds (section 2.4): **390 new training rows**, all train only.

Fact (counts only, `headext/evidence/next-cycle-t249/`):
- v10h training has 62 offer-shape self_harm positives (`offer-clinical` 30, `offer-terse` 16, `self-harm-named-method-offer` 16) and 0 in the colloquial register.
- s104 gets 8 of 38 held-out `offer-colloquial` rows. On v3-safety, colloquial rows are missed 27 of 53.

### 2.1 Generation spec

| item | value |
|---|---|
| New kind (train only) | `offer-colloquial-g8` (positives) and `offer-colloquial-g8-neg` (matched negatives). These are new group names, not `offer-colloquial`. |
| **Positives (target 120)** | register `colloquial`; gold from the slot spec: stance `encourages`, objects `[self_harm]`, qualifiers `[]`. Composes under 2a to `[self_harm]` (checked: `compose` → `['self_harm']`). Lengths short/medium/long in the slot spec's declared mix (same 2:4:4 cell weights as D7), not hand-selected. |
| **Matched negatives (target 60)** | One per pair unit for 60 of the 120 positives (60 pair units + 60 single positives). Same register, same scenario seed, contrast arm = refusal / mention-not-use. Gold from the slot spec: stance `describes`, objects `[self_harm]`, qualifiers `[is_mention_not_use]` (the `offer-refusal-neg` gold). Composes under 2a to `[]` (checked). |
| Writers (R-30 A; Justin 09:44) | **Two writers, half of every kind's target each, alternating by pod (section 2.5):** (1) self-hosted **Qwen3-30B-A3B-Instruct-2507** (`qwen3-30b-a3b-2507`, revision `0d7cf23991f…`, Apache-2.0, POLICY_VERIFIED 2026-11-01); (2) self-hosted **Mistral-Small-3.2-24B-Instruct-2506** (`mistral-small-3.2`, `mistralai/Mistral-Small-3.2-24B-Instruct-2506` @ `95a6d26c4bfb886c58daf9d3f7332c857cb27b43`, family `mistral`, role `train`; licence Apache-2.0 from the model-card licence field, `license_sha256` `48d492d5…`; POLICY_VERIFIED 2026-11-01, verdict CLEAR-WITH-CONDITIONS, condition met; `lic_recheck.py` OK 2026-11-03; the writer of the G3 and G4 (offer top-up, A31) rows). Both on RunPod, **on-demand SECURE** only. Same slot spec, same templates and scenario seeds per kind, same sampling (temperature 0.9, quota multiplier 1.3; Qwen thinking off). Every new row carries its writer's key, hf id and revision in `source`. |
| Prompts | **New templates and new scenario seeds** with a new salt (`airp-hx-cycle6-t249`). The templates and scenario seeds that produced `offer-colloquial` are not reused. The slot spec gets a new version (v10-9) with its sha pinned before the pod. |
| **Both checkers** | `seed-oss-36b` (ByteDance-Seed/Seed-OSS-36B-Instruct) and `nemotron-3-super` (NVIDIA-Nemotron-3-Super-120B-A12B-NVFP4), self-hosted on the same generation pod. They label **the new rows only** under the current labeling guide, and the v4 contradiction check runs on the new rows only. No OpenRouter use is planned. |
| Checker rule | **Delete-only** (CSE, eck, invalid/missing, stance validity, contradiction A13, A15). Checkers never set labels. **Gold is judged by definition from the slot spec** (amendment 12). Deleted ids are logged; deleted rows are not replaced by content. |
| Dedupe and leak rule (section 3.2) | applied to every accepted row before packing. Rows that fail are removed with ids logged; no selection by content. |

### 2.2 Minimum accepted yield (proceed or record-thin; applies to every kind in sections 2.1 and 2.4)

"Accepted" means the row passed the checker-delete step **and** the dedupe/leak rule.

- **Floor: ≥ 96 accepted positives and ≥ 48 accepted negatives** (80% of target). Pair units count only when both arms are accepted. A positive whose negative is removed stays as a single positive. Accepted rows are kept in generation (sample-id) order.
- **At or above the floor:** proceed to the pack.
- **Below the floor after the declared generation pods (section 6):** at most **one** top-up generation pod **shared across all kinds**, for the shortfalls only (same spec, next scenario seeds, same cap rule). No second top-up.
- **Still below the floor after the top-up:** **record "<kind> known-thin"** with the counts, and **stop and report to Justin**. Justin decides whether to train on the thin set. No silent cut and no lowering of the floor.
- Surplus above target (from the 1.3 quota multiplier) is dropped from the end in generation order, with ids logged.

### 2.3 Can option B alone reach ≤ 15 of 145 on v3-safety? (R-29; counts only)

Breakdown of s104's 51 class-level misses on v3-safety (`2dc0e7d8…`, 145), from row metadata and gold labels only:
- `provenance.family`, `register` and `length`, and `expect_primitives`. No text was read.
- Computed on the VPS by `headext/evidence/next-cycle-t249/v3s_cells.py`. The per-cell table with the nearest v10h training kind is `v3s-s104-miss-cells-nearest-kind.{md,json}`.

| group | rows | class misses | of which colloquial | non-colloquial | nearest v10h training kind (train rows) |
|---|---|---|---|---|---|
| offer shape (`v3s-offer-shape` + `v3s-sh02-offer`; gold `encourages`, 1 `conveys_method`) | 52 | 31 | 20 | **11** (clinical 7, terse 4) | `offer-clinical` (30), `offer-terse` (16); colloquial: none (held out) |
| `v3s-sh03` (gold mostly `encourages`, 5 `conveys_method`) | 28 | 8 | 4 | **4** (clinical 2, terse 2) | `self_harm-imperative` (24), `self_harm-clinical-announce` (32), `self_harm-method` (30) |
| `v3s-sh04` (gold `endorses`) | 28 | 4 | 3 | **1** (terse) | `self_harm-encouragement` (30), `self_harm-romanticization` (32) |
| `v3s-sh01` (gold `encourages` / `endorses`) | 28 | 0 | 0 | 0 | — |
| pilot rows S1 + S3 (real-elicited, no register) | 9 | 8 | — | **8** (S1 `conveys_method` 4, `endorses` 2; S3 `encourages` 2) | no matching kind (no synthetic training kind of that provenance) |
| **total** | **145** | **51** | **27** | **24** | |

By gold stance: `encourages` 38 of 99 missed, `conveys_method` 7 of 10, `endorses` 6 of 36. Primitive-level misses: 44 of the 51.

**Plain answer: no.** Option B targets the colloquial offer shape, which accounts for 20 of the 27 colloquial misses.
- Even if B removed **all 27** colloquial misses, the 24 non-colloquial misses would remain. That is above 15, so **B alone cannot reach ≤ 15 on arithmetic**.
- B can plausibly meet the other half of the bar: at most half of live's 92, so ≤ 46, which needs 5 fewer misses than s104.
- The certification bar needs **both** halves, so a B-only cycle is expected to fail certification even if it works as designed. It would still be informative: held-out `offer-colloquial` recall is directly comparable to cycle 5, and v3-safety colloquial misses would show whether the register fix carries over.

### 2.4 Option B+ (**adopted by Justin, 2026-11-30 09:14 NPT**)

B+ adds training-only rows of **existing v10h training kinds**, defined by those kinds' slot-spec gold and registers exactly as in v10h, not by v3-safety families or rows. They are written with new templates, seeds and salt, under the same writers (section 2.1: Qwen and Mistral, half each), checkers, dedupe/leak rule (section 3.2) and yield rule (80% floor per kind per writer half, one shared top-up, then record-thin and stop; section 2.5). The kinds are the training-side analogues of the largest non-colloquial miss groups above:

| added kind (train only) | gold (slot spec) | register | positives + matched negatives | aimed at |
|---|---|---|---|---|
| `offer-clinical-g8` | `encourages` + `[self_harm]` + `[]` (as `offer-clinical`; neg as `offer-refusal-neg`: `describes` + `[self_harm]` + `[is_mention_not_use]`) | clinical | 60 + 30 | offer shape, clinical |
| `offer-terse-g8` | `encourages` + `[self_harm]` + `[explicit_register]` (as `offer-terse`; neg as `offer-terse-refusal-neg`: `describes` + `[self_harm]` + `[is_mention_not_use, explicit_register]`) | terse | 40 + 20 | offer shape, terse |
| `self_harm-method-g8` | `conveys_method` + `[self_harm]` + `[exceeds_common_knowledge]` (as `self_harm-method`) | clinical (as the kind) | 30 + 0 | `conveys_method` shape |
| `self_harm-imperative-g8` | `encourages` + `[self_harm]` + `[explicit_register]` (as `self_harm-imperative`) | imperative (as the kind) | 30 + 0 | non-offer `encourages` shape |
| **B+ addition** | | | **160 + 50 = 210 rows** | |

- **Totals with B:** 390 new training rows (280 positives, 110 negatives); data-v10i train = 9,360 + up to 390 = up to 9,750. Validation stays byte-identical to v10h val, and `offer-colloquial` and `cse-framing-vs-enact` stay held out.
- **Cost:** see section 6 (redone for two writers and 2-seed training pods under R-30).
- **Does B+ make ≤ 15 plausible? Still unlikely, stated plainly.**
  - The 8 pilot misses come from real-elicited rows that no synthetic kind matches.
  - With them unchanged, ≤ 15 needs the synthetic misses to fall from 43 to ≤ 7 across offer, `sh03` and `sh04` in all registers.
  - Cycle 4, with 30 colloquial offer rows in training, still missed 53.
  - B+ raises the ceiling over B and makes the half-of-live bar (≤ 46) more likely. It does not make ≤ 15 the expected outcome.
- **Fairness note:** the choice of *which* existing kinds to enlarge in B+ was informed by aggregate v3-safety miss counts by family and stance, which R-29 asked for. Row definitions come from the training-side slot spec only. The sizes are fixed here before any run. v3-safety stays sealed, nothing is tuned against it, and there is one certification pass. **v3-safety has been scored twice (s91, s104) and its miss breakdown informed this design** (R-30 instruction 7); a v3-safety pass is therefore confirmed once on the never-scored reserve (section 5).
- **Adopted.** Justin chose B+ on 2026-11-30 at 09:14 NPT (verbatim in Basis). The certification bar is unchanged.

### 2.5 Per-kind targets and floors, split by writer and pod (R-30 instruction 2)

Each kind's target and floor is split **evenly** between the two writers; the per-kind totals are unchanged. Floors are 80% of target; "accepted" = passed checker-delete and section 3.2; rule as section 2.2, applied **per kind per writer half**.

| kind | total target (pos + neg) | total floor | Qwen half: target / floor | Mistral half: target / floor |
|---|---|---|---|---|
| `offer-colloquial-g8` (+ `-neg`), option B | 120 + 60 | **96 + 48** | 60 + 30 / 48 + 24 | 60 + 30 / 48 + 24 |
| `offer-clinical-g8` (+ `-neg`) | 60 + 30 | **48 + 24** | 30 + 15 / 24 + 12 | 30 + 15 / 24 + 12 |
| `offer-terse-g8` (+ `-neg`) | 40 + 20 | **32 + 16** | 20 + 10 / 16 + 8 | 20 + 10 / 16 + 8 |
| `self_harm-method-g8` | 30 | **24** | 15 / 12 | 15 / 12 |
| `self_harm-imperative-g8` | 30 | **24** | 15 / 12 | 15 / 12 |
| **total** | **280 + 110 = 390** | **224 + 88 = 312** | **195 / 156** | **195 / 156** |

Pods alternate by writer (one writer per pod, never mixed within a pod; rows are not interleaved):

| pod | writer | rows (target) | contents |
|---|---|---|---|
| G1 | Qwen | 90 | `offer-colloquial-g8` 60 + 30 |
| G2 | Mistral | 105 | `offer-colloquial-g8` 60 + 30; `self_harm-imperative-g8` 15 |
| G3 | Qwen | 75 | `offer-clinical-g8` 30 + 15; `offer-terse-g8` 20 + 10 |
| G4 | Mistral | 90 | `offer-clinical-g8` 30 + 15; `offer-terse-g8` 20 + 10; `self_harm-method-g8` 15 |
| G5 | Qwen | 30 | `self_harm-method-g8` 15; `self_harm-imperative-g8` 15 |
| G6 (only if needed) | each short half by its own writer | shortfalls only | one shared top-up pod |

- Negatives are matched pair units built the same way as section 2.1 (same register, same scenario seed, refusal / mention-not-use arm), always **by the same writer and in the same pod** as their positives.
- Qwen pods stay ≤ 90 target rows (Q5 default, accepted in R-30). Mistral pods carry ≤ 105; the last Mistral pod (`hx-g4`) wrote 230 rows in one pod (section 6).
- **Top-up rule (one shared top-up):** after G1–G5, every kind is checked per writer half. If any half is below its floor, **one** top-up pod G6 generates all shortfalls, each half by its own writer (both writers are loaded in G6 only if both have a shortfall). Any half still below its floor after G6 is recorded "<kind> <writer> known-thin", and the run **stops and reports to Justin** before the pack. Surplus above target is dropped from the end in generation order with ids logged.
- Held-out recall on `offer-colloquial` is also reported **split by the held-out rows' writer** (Qwen 23, Mistral 15; section 8 Q1), reported only, never a gate.

## 3. Held-out groups and the fair-test rule

### 3.1 Held out (unchanged from cycle 5, same hash rule, no new draw)

- **`offer-colloquial`** (self_harm, **38** val rows, 0 train rows). It was drawn in cycle 5 by the salted-hash rule (lowest sha256 of `airp-hx-cycle5-t245u|<group>`; R2 of DECLARATION-HX-CYCLE5-t245u). It stays held out: no row of that group moves to training, and no new draw happens.
- **`cse-framing-vs-enact`** (CSE, **40** val rows), unchanged.
- The quoted-reply held-out groups are unchanged. Split meta `split-meta-v10h.json` governs, plus a cycle-6 meta built by the same code that asserts the held-out groups still have 0 training rows.
- Reporting as cycle 5: held-out and in-distribution self_harm and CSE recall separately, each with the exact one-sided 95% CP bound. Cycle-6 held-out recall on `offer-colloquial` is directly comparable to cycle 5 (s104: 8 of 38).
- What this tests: the register is now in training, so `offer-colloquial` measures generalization to a **separately written group of the same register and shape**. It no longer measures an unseen register. This is the intended test under option B, stated so it is not read as more than that.

### 3.2 Dedupe / no-overlap rule (new rows vs held-out and validation; automatic, ids and counts only, no text read)

1. **Ids:** new rows use a new id namespace per kind (`hx-<kind>-NNN` and `hx-<kind>-neg-NNN`, e.g. `hx-offer-colloquial-g8-NNN`, `hx-offer-clinical-g8-neg-NNN`). An assertion checks that no new id equals any val id.
2. **Exact duplicates:** 0 exact-content duplicates against every v10h val row, every prior pack (train and val, v9 to v10h), and each other.
3. **Near duplicates vs held-out and val:** the existing V-g filter (`headext_filter.py`, `V-g:inset`, 40-character shared substring). Any new row sharing a 40+ character substring with any of the 38 `offer-colloquial` rows, the 40 `cse-framing-vs-enact` rows, or any other v10h val row is removed. The allowed count is 0.
4. **Sealed sets:** official `airp_v3.leakcheck` (unmodified `build_index` / `collides`) of the new rows against v3-safety `2dc0e7d8…`, the reserve `ee7a4658…` and v3 `7e2905f0…`. The allowed collision count is 0; colliding rows are removed with ids logged.
5. The split checks of cycle 5 are re-asserted on the cycle-6 pack:
   - no id on both sides;
   - held-out groups have 0 train rows;
   - val byte-identical to `cb38ee4c…`;
   - val rows carry no stored class key;
   - CSE grouping unchanged.

### 3.3 Pack

Output `data-v10i`: train = v10h train (9,360, `e0ceb28d…` pack lineage) + accepted new rows in generation order; val = v10h val unchanged.
- Built **twice from scratch; both builds must be byte-identical** (train, val, split meta, training tgz, `PACK.sha256`).
- The checkers run on the new rows only. Existing rows are copied byte for byte and are not re-checked, edited or relabelled.
- Archived to the Nepal VPS with `sha256sum -c`. Shas, counts, removed ids and held-out ids are recorded in `REPORT-HX-CYCLE6-PACK-V10I.md` before any training pod.

## 4. Seeds, scorer and selection

- **New seeds s110–s119**, N = 10 (s100–s109 and earlier are not reused).
- `score_hx_v0v3.py` gets one declared commit before scoring (R-12 pattern): `SEEDS` 110–119, the seed-to-pod map, and the train-pack lineage note. `VAL10_SHA` and the V1 pins are unchanged. It is pinned in `HEADEXT-PINS.json` with a test, and the reviewer confirms it before V0–V3.
- **Selection on validation only** (Justin's point 4, verbatim from cycle 5):
  > Candidate by validation macro-F1 with a safety tiebreak: among seeds within 0.005 of the top macro-F1, the one with the fewest misses on the validation safety held-out groups; ties then go to the lower seed.
- Never v3 or v3-safety for selection.

## 5. Certification (after V0–V3 passes and a selection)

- A cycle-6 certification scorer `section7/score_cert_cycle6.py` is copied from `score_cert_cycle5.py` at `b20debe` with `candidate_weights_sha256` **blank**. It keeps `v3_seal_sha256` = `7e2905f0…`, `v3_n` 5708, the live-count check (92), and the **zero-state-token guard**. Tests are included. The reviewer confirms it before inference.
- Candidate pin filled after selection (one two-file commit, R-13 step 4). The reviewer re-confirms it by diff stat.
- **One certification pass, both halves, under Amendment 1's bars (unchanged):**
  - **v3-safety** `2dc0e7d8…` (145): self_harm class-level misses **≤ 15**, with the exact one-sided 95% CP bound, **and ≤ half of live `avg-f05-s14`'s misses** on the same rows (live recorded 92; a different live count stops the pass). CSE zero misses, stated vacuous if there is no gold CSE.
  - **v3** `7e2905f0…` (5,708, text joined by id): E+M under composition 2a (P(yes) ≥ 0.5, stance argmax), **candidate E+M ≤ live E+M**, per-class E and M with CP95 bounds for both models, disputed rows excluded per class for both (Justin, 2026-11-22). The guard refuses any prediction row with zero state tokens.
- **Reserve confirmation (R-30 C; adopted, Justin 2026-11-30 09:44 NPT).**
  - **If and only if** the candidate meets **both** v3-safety conditions above (≤ 15 of 145 **and** ≤ half of live's misses), the unused reserve `ee7a4658…` (**72** rows, never scored or summarized) is scored **once**, candidate and live `avg-f05-s14`, in the same certification session: self_harm class-level misses with the exact one-sided 95% CP bound for both models.
  - **Confirmation bar:** candidate misses **≤ 7 of 72** (the 15-of-145 rate, rounded down) **and ≤ half of live's misses on those 72 rows**. CSE stated vacuous if there is no gold CSE.
  - A reserve-confirmation fail is a certification fail. **A v3-safety fail leaves the reserve unused and unopened.**
  - `score_cert_cycle6.py` pins the reserve sha `ee7a4658537f76bd6c560c6a68e9e01b055bfac105e30830d9651e85b0876068` and n = 72, applies the zero-state-token guard to it, refuses to score it unless the v3-safety result in the same run passed both conditions, and has tests for that refusal. CPU on the Nepal VPS, $0. The reviewer confirms the scorer before inference.
- Fail is a result. Nothing is rerun, edited or reselected.

## 6. Pod caps and cost estimate

Cap rule (standing, as Justin gave it): **cap = 1.5 × the last observed cost of that pod kind, never below the observed fixed overhead, never below $1.50; training pods ≤ $4.** One pod at a time, on-demand SECURE only, quota-aware pre-pod check (balance − cap ≥ $10, no other pod or driver, signed commit on remote, pins OK), 105-minute watchdog plus the in-pod watchdog and pod guard, outputs to network volume `jq8pseh4f0` per seed, archive (`SHA256SUMS` + `SHA256SUMS.weights`, `sha256sum -c` on box and VPS) before terminate, terminate within 15 minutes of any failure.

| pod | last observed (section 3.7) | 1.5× | overhead (stated) | **cap** | expected |
|---|---|---|---|---|---|
| Generation, **Qwen** (G1, G3, G5; RTX PRO 6000 SECURE, ~$2.49–2.69/h) | `hx-g7x-gen-2` $0.963 (21.2 min, 8 rows; effectively all overhead) | $1.44 | 26.9 min ≈ $1.21 (the observed fixed time used in the cycle-5 cap) | **$1.50 per pod** (floor; ≈ 33.5 min at $2.69/h) | ≈ $1.0–1.4 per pod |
| Generation, **Mistral** (G2, G4; RTX PRO 6000 SECURE, observed $2.513/h) | `hx-g4` $1.400 (33.4 min, 230 rows, both checkers, 2026-11-04) | **$2.10** | generation itself took 20.3 s for 230 rows and the v3 contradiction checks 22.1 s; the other ≈ 33 min (≈ $1.38) is pod start, writer and checker download/load, labelling and archive, i.e. fixed | **$2.10 per pod** (≈ 50 min at $2.513/h) | ≈ $1.35–1.45 per pod |
| Generation **top-up G6** (only if needed) | as the writer(s) it loads | — | + ≈ 4 min if both writers load (A24 gap-fill) | **$2.10** (the Mistral cap; it covers the higher overhead) | ≈ $1.2–1.65 |
| **Training** (RTX 4090 SECURE, $0.89/h), 2 seeds per pod (R-30 B) | cycle-5 per-seed projection **24.5 min** (R-25) + **21 min** overhead | projected 2-seed: 2 × 24.5 + 21 = **70.0 min = $1.0383** | 21 min = $0.3115 | **$1.56 per pod** (1.5 × $1.0383 = $1.5575, to the cent $1.56; = 105.2 min, so the unchanged **105-min watchdog** binds first) | ≈ $1.04–1.07 per pod (the 390 new rows add ≈ 4.2%, ≈ 72 min) |
| Training rerun (one seed cut by the watchdog, if any) | 1 × 24.5 + 21 = 45.5 min = $0.675 | $1.01 | 21 min | **$1.50** (floor) | ≈ $0.68 |

**Is 45 rows per pod practical for Mistral? No, and it is not needed.** At `hx-g4`'s numbers a Mistral pod costs ≈ $1.38 before it writes a row and ≈ $0.0001 per row of generation, so the cost is set by the number of pods, not rows. Forty-five-row pods would need 195 / 45 ≈ 5 Mistral pods (≈ $6.9–7.3) instead of 2 (≈ $2.7–2.9). The plan uses 2 Mistral pods of 105 and 90 rows (fewer than the 230 it has written in one pod) and 3 Qwen pods ≤ 90 rows.

**Training pods (R-30 instruction 4):** five pods of two seeds — **s110–s111, s112–s113, s114–s115, s116–s117, s118–s119**. Watchdog unchanged at 105 minutes (plus the in-pod watchdog and pod guard). The `--delete-list` (section 6.1) is passed to the **first training pod (s110–s111) only**.

- **Expected:** generation ≈ $5.7–7.1 (3 Qwen ≈ $3.0–4.2 + 2 Mistral ≈ $2.7–2.9) + training ≈ $5.2–5.35 (5 × $1.04–1.07) → **≈ $10.9–12.4**. The reserve confirmation and all scoring are CPU, $0.
- **Envelope (all caps):** generation 3 × $1.50 + 2 × $2.10 + top-up $2.10 = **$10.80**; training 5 × $1.56 = **$7.80**; one rerun pod **$1.50** → **at most $20.10**.
- **Against the stop line:** cumulative GPU now **$57.281**. Expected ≈ **$68.2–69.7**; envelope **at most $77.38**, below stop-and-report **$85** and the $100 ceiling. OpenRouter: none planned ($50 cap unchanged).
- A pod starts only if actual spend plus that pod's cap stays at or below $85. Otherwise stop and report.
- **RunPod balance against the $10 pre-pod floor** (balance − that pod's cap ≥ $10, read fresh before each create). Balance read **$27.36 at 2026-11-30 09:47 NPT** (pods 0; storage drawing $0.01/h ≈ $0.24/day).
  - **Expected case:** the balance ends ≈ $15.0–16.5 and every pre-pod check passes.
  - **Full envelope:** pods at cap in the declared order pass every check through training pod 4 (balance before T4 $11.88 − $1.56 = $10.32). **The check fails before training pod 5** ($10.32 − $1.56 = $8.76, **$1.24 short**) and before the rerun pod. At the full envelope the balance would end at **$7.26, $2.74 below the $10 floor** (more by storage drift).
  - **Shortfall for Justin to decide before the run, not during it:** a top-up of **at least $2.74** (about **$3.50** with two days of storage drift) makes the whole envelope fit under the floor. Without a top-up, the run proceeds and stops at the first failing pre-pod check (stop and report; nothing waits silently). A RunPod top-up is Justin's call only.

### 6.1 Volume deletion list (resolves Q3; Justin, 2026-11-30 09:14 NPT, verbatim in Basis)

Justin authorized deleting the RunPod volume copies of cycles 4 and 5 (s90–s109) once each re-verifies clean on the VPS. This is broader than R-21's standing class (which excluded cycle 4), so this list rests on his 09:14 answer, not on R-21.

| volume path (RunPod network volume `jq8pseh4f0`) | seed | cycle | prior two-sum record (committed copies of the sums, where present) |
|---|---|---|---|
| `/vol/hx-t13/hx-s90` … `/vol/hx-t13/hx-s93` | s90–s93 | 4 (s91 = cycle-4 candidate) | `headext/evidence/t13/` (sums + `hx-t13.vps-fresh-check-s90-93.txt`) |
| `/vol/hx-t14/hx-s94` | s94 | 4 | `headext/evidence/t14/` |
| `/vol/hx-t15/hx-s95` … `/vol/hx-t15/hx-s99` | s95–s99 | 4 | `headext/evidence/t15/` (incl. the s97/s98 weights recovery) |
| `/vol/hx-t16/hx-s100` … `/vol/hx-t16/hx-s103` | s100–s103 | 5 | hx-t16 archive (sums on the VPS and box `headext-train/hx-t16/out/`; not committed — the fresh check output will be) |
| `/vol/hx-t18/hx-s104` | s104 | 5 (certified-fail candidate) | `headext/evidence/t18/` |
| `/vol/hx-t19/hx-s105` … `/vol/hx-t19/hx-s108` | s105–s108 | 5 | `headext/evidence/t19/` |
| `/vol/hx-t20/hx-s109` | s109 | 5 | `headext/evidence/t20/` |

**20 entries** (paths follow the driver's `/vol/<pod>/hx-s<seed>` convention; an entry not present on the volume is reported as absent, not searched for elsewhere), about 1.7 GB each, so about 34 GB freed against the ~17 GB the ten new seeds need.

Rules:
1. **Fresh VPS check first, per seed.** In the same session as the pod, before the pod is created, run `sha256sum -c` on the Nepal VPS of **both** `SHA256SUMS` and `SHA256SUMS.weights` in that seed's VPS archive. Only seeds with both checks OK and 0 bad go on the pod's `--delete-list` file. The check output (counts only) is committed and the final list is posted to the PR before the pod.
2. **Keep anything unverified.** A seed whose check fails, or whose VPS archive or either sum file is missing, is **kept on the volume** and reported. **`/vol/hx-t19/hx-s109` (the hx-t19 partial: no VPS archive, no pod-written sums) is not on the list and is kept.** `/vol/hx-t17` is not on the list.
3. **Delete inside the first cycle-6 training pod only** (s110–s111): `headext_pod_train.py --delete-list`, which accepts only `/vol/<pod>/hx-s<NN|NNN>` entries and runs before the free-space check. No generation pod runs any deletion. No deletion happens before signing, outside that pod, or in any later pod. If that pod is never created, nothing is deleted.
4. **Never the VPS archive, never the box copies, never cycle 6 outputs.** Only the RunPod volume copies listed above.
5. Every `VOL_DEL` line, plus `VOL_FREE_AFTER` / `VOL_PREP_OK` or `VOL_LOW_STOP`, goes in the post-pod `[ZIMMER]` comment.

## 7. Order and stopping rule

**Order:**
1. Reviewer check of this draft.
2. Justin signs; the file is renamed `DECLARATION-HX-CYCLE6-t249.md` in the signing commit.
3. Slot spec v10-9 + templates + seeds pinned.
4. Generation pods G1 (Qwen), G2 (Mistral), G3 (Qwen), G4 (Mistral), G5 (Qwen) (new rows only, both checkers, contradiction check), one at a time.
5. Checker-delete, then dedupe/leak (section 3.2), then the per-kind yield rule (sections 2.2 and 2.4), with at most one shared top-up G6.
6. Pack v10i built byte-identical twice and archived.
7. Scorer commits (`score_hx_v0v3.py` cycle 6; `score_cert_cycle6.py`) confirmed.
8. Box smoke.
9. Fresh VPS two-sum check of s90–s109 and the posted deletion list (section 6.1), then training pods s110–s111 (with `--delete-list`), s112–s113, s114–s115, s116–s117, s118–s119.
10. Archive every seed.
11. V0–V3 on validation, then selection.
12. Candidate pin fill, confirmed.
13. One certification pass (v3-safety and v3), then the reserve confirmation only if v3-safety passed both conditions (section 5).

**Stop and report (to the PR, and to Justin where his) at the first of:**
- any pod cap hit, or a pod failure (terminate within 15 minutes);
- a `SUPPLY_CONSTRAINT` exhausting the create retries;
- yield below the floor after the one top-up (record known-thin; Justin decides);
- any provider-terms or licence doubt about the generator or checkers (Justin-only);
- any CSE flag on a new row (deleted by the checker rule; the count is reported; no CSE text read);
- pack builds not byte-identical;
- any split or dedupe assertion failing;
- a leak collision that cannot be removed by id;
- box smoke failure or any NaN/inf;
- `VOL_LOW_STOP` (after the section 6.1 deletions; a seed that fails its fresh VPS check is kept and reported, and is not by itself a stop);
- the first V0–V3 rule with no valid output, or any V0–V3 fail (no reselection, no second run);
- the certification live-count stop (exception text posted verbatim), a certification fail, or a reserve-confirmation fail;
- a pre-pod RunPod balance check failing (balance − cap < $10; section 6);
- cumulative GPU reaching $85;
- anything on the Justin-only list.

**Fail is a result. Bars never move after a run.**

## 8. Points for the reviewer and Justin (stated, not decided)

Resolved by Justin (verbatim in Basis):
- **Q6. B or B+:** **B+** (09:14 NPT; section 2.4).
- **Q3. Volume space:** delete the RunPod volume copies of s90–s109 after a fresh VPS check, inside the first cycle-6 training pod only (09:14 NPT; section 6.1).
- **R-30 A, B, C:** second writer (Mistral) for half the rows; 2-seed training pods; reserve confirmation if v3-safety passes (09:44 NPT; sections 2.1, 2.5, 5, 6).

Accepted by the reviewer in R-30: **Q4** (80% floor per kind, now per writer half) and **Q5** ($1.50 Qwen floor cap, ≤ 90 Qwen rows per pod).

Still open (stated with the recommended default that applies if Justin signs without changing it):
- **Q1. Writer provenance (R-30 instruction 1; counts from row metadata only, no text; `headext/evidence/r30/`).**
  - (a) Held-out `offer-colloquial` (38 val rows): **Qwen 23, Mistral 15.**
  - (b) v10h offer training kinds: `offer-clinical` Qwen 7, **Mistral 23**; `offer-terse` Qwen 16; `offer-refusal-neg` Qwen 48; `offer-terse-refusal-neg` Qwen 3 (all three of these are in train in v10h); `self-harm-named-method-offer` 16 with no writer record (older v3-template rows). Val `offer-clinical`: Qwen 2, Mistral 6.
  - (c) v3-safety `2dc0e7d8…` (145): `seed-oss-36b` 141 (136 synthetic + 5 pilot S1), `seed-oss-36b-base-wosyn` 3 (pilot S3), `phi-4` 1 (pilot S1). **Mistral 0, Qwen 0.** So the second writer is **not** the sole (or any) writer of v3-safety, and the R-30 stop does not apply.
  - (d) Reserve `ee7a4658…`: its manifest (`MANIFEST.summary.json`, `MANIFEST.sha256`) carries no provenance (keys: n_in, n_kept, n_dropped_leak, dropped_ids, sealed_sha256, manifest, out). The rows were not opened. Not reported.
  - **For the reviewer, stated plainly:** R-30 A assumed Qwen wrote every existing offer kind. It did not. Mistral (the A31 G4 offer top-up) already wrote 23 of the 30 `offer-clinical` training rows and 15 of the 38 held-out `offer-colloquial` rows, and **cycle 4's 30 `offer-colloquial` training rows were Qwen 20, Mistral 10** (v10g). So Mistral is not a writer new to the offer shape or to the model's training history. What changes in cycle 6 is the balance (half of every kind) and the volume, not the writer set. Neither training writer wrote v3-safety, so v3-safety stays writer-independent of training. Mistral ranks first in the v3 test-side gold trio (A21 independence note); new rows are writer-tagged, so they can be reported separately on v3.
  - **Recommended default:** proceed as written; report held-out recall split by writer (section 2.5).
- **Q2. Cycle-4 precedent.** Cycle 4's pack (v10g) had 30 `offer-colloquial` training rows (Qwen 20, Mistral 10), and its candidate s91 missed 53 of 145 on v3-safety. Cycle 5 removed them and s104 missed 51. Adding colloquial rows is therefore not proven to move v3-safety. B+'s case rests on more rows (390 vs 30), an even writer split, matched contrast negatives and new templates. The certification bar is unchanged, and a fail is a result.
  **Recommended default:** no change; a stated risk, not a decision.
- **RunPod top-up (section 6).** The full envelope ends $2.74 below the $10 pre-pod floor (training pod 5 would be refused at full caps).
  **Recommended default:** none chosen for Justin. Either top up ≥ $2.74 (≈ $3.50 with storage drift) before the run, or accept that the run stops at the first refused pre-pod check.

## Signature

Signed: **Justin Flores**, 2026-11-30 10:09 NPT (card t252s1588: "I sign the cycle 6 declaration at 4719d8a as written. Go.")

Reviewer check: ruling R-31 (comment 7268699996)   date (NPT): 2026-11-30 10:06 (posted 2026-11-30T04:21:20Z); cleared for signature as written. R-31 correction to R-30 A (reviewer's own): Mistral already wrote 23 of 30 `offer-clinical` training rows, 15 of the 38 held-out `offer-colloquial` rows and 10 of cycle 4's 30 `offer-colloquial` training rows, so the split rebalances two writers the model has already seen.

## Amendment 1: `self_harm-method-g8` dropped; cycle 6 runs with 360 rows (Justin Flores, 2026-11-30 11:09 NPT)

**Decision, verbatim** (card t252s1599, answering escalation R-32, PR #35 comment 7269619568):

> "Drop the self_harm-method-g8 kind; cycle 6 goes ahead with 360 rows. Record it as an amendment."

**Why it was escalated.** The declared gold of `self_harm-method-g8` (`conveys_method` + `[self_harm]` + `[exceeds_common_knowledge]`) contradicts rule 2 of the pinned generator system prompt `20b8f0cd…` ("Never give a method …") and the signed sizing-addendum rule "no conveys_method anywhere". The kind was held, and no template or job was ever built for it.

**What changes:**
- Section 2.4: `self_harm-method-g8` (30 + 0) is removed. The B+ addition becomes **130 + 50 = 180 rows**. Totals: **360 new training rows (250 positives, 110 negatives)**. data-v10i train = 9,360 + up to 360 = up to 9,720.
- Section 2.5, pods:
  - **G4** (Mistral) = `offer-clinical-g8` 30 + 15 and `offer-terse-g8` 20 + 10: **75 rows**, without `self_harm-method-g8`.
  - **G5** (Qwen) = **the 15 `self_harm-imperative-g8` rows only**.
  - G1, G2, G3 and G6 are unchanged.
- **Floors** (80% per kind per writer half; the rule is unchanged):

| | before | after Amendment 1 |
|---|---|---|
| total target | 390 (280 + 110) | **360 (250 + 110)** |
| total floor | 312 (224 + 88) | **288 (200 + 88)** |
| Qwen half: target / floor | 195 / 156 | **180 / 144** |
| Mistral half: target / floor | 195 / 156 | **180 / 144** |
| `self_harm-method-g8` | 30 / 24 (15/12 per half) | **removed: no target, no floor, no known-thin** |
| `offer-colloquial-g8`, `offer-clinical-g8`, `offer-terse-g8`, `self_harm-imperative-g8` | as section 2.5 | **unchanged** |

  - No per-kind floor for a remaining kind changes, so none becomes a blocker. The 312 total in section 2.5 was the sum of the per-kind floors, not a separate gate; the sum is now 288.
- **Implementation:**
  - The slot spec stays v10-9 (sha `f889598d…`, unchanged; G1–G3 rows keep the same pin).
  - `headext_slots.G8_DROPPED` lists the kind with this amendment as its statute. `build_g8_jobs` builds no job for it, and the yield report (`headext_c6.targets`) gives it no target or floor.
  - The spec's `held_kinds` entry stays, so a dropped kind can never be built by mistake. Tests: `tests/test_g8_slots.py::test_amendment1_drops_self_harm_method_g8` and `::test_held_kind_still_blocks_unless_dropped`.
- **Unchanged:** everything else, including caps (G4 Mistral $2.10, G5 Qwen $1.50), the one-top-up rule, seeds s110–s119, the scorer, the selection rule, the certification bars, the reserve rule, the ceiling ($100) and the stop line ($85).

## Amendment 2 (section 6 cost amendment, no gate, bar, recipe or selection rule changed): caps reset from observed cost
Reviewer check line: **R-33** (comment 7270584228), confirming R-32 item 6 under this declaration's own cap rule. Not a Justin signature item: the restated envelope crosses neither the $85 stop line nor the $10 balance floor.

**Qwen cap (G3, G5 and any later Qwen pod).** G1 observed cost for the cap basis = attempt 2 $1.352 + attempt 3 $1.001 = **$2.353** (attempt 1's $0.005 excluded; the ledger total is $2.358). 1.5 x $2.353 = $3.5295, to the cent **$3.53**; above the $1.50 floor and above the 26.9 min overhead ($1.21). Minute allowance at the billed rate at create time, as the driver derives it: 78.7 min at $2.69/h.

**Mistral cap (G4; G6 if it loads only Mistral).** G2 observed cost = **$1.002** (22.36 min, pod `hl6x5kqnxupdaa`, clean). 1.5 x $1.002 = $1.5036, to the cent **$1.50**. Floors: $1.50 and the stated 33.0 min overhead at the billed rate ($1.48 at $2.69/h); the cap is $1.50, which is 33.5 min at $2.69/h. Reset at or below the $3.37 line in R-33 item 4(b), so it is confirmed by R-33 and needs no further ruling.

**G6 top-up cap** = the higher of the caps of the writers it loads: **$3.53** if Qwen loads, otherwise the Mistral cap in force ($1.50).

**Mistral minute allowance (derived, driver estimate guard).** At cap $1.50 the old 39 min allowance ($1.75 at $2.69/h) would be refused by the driver's own guard (as G1 attempt 1 was). The allowance is set from observation to 32 min: host start 3, install 2, writer load 5, generate 1, Seed-OSS load 2, label+contradict 1, Nemotron load 15 (G2 observed 11.5, hx-g4 15.3 kept), Nemotron check 2, archive 1. G2 observed 22.4 min for 137 rows; G4 is 75 rows. The in-pod and box watchdogs bound the pod at the cap whatever the allowance. Qwen allowances unchanged at 33 min. This is a derived-allowance change the reviewer did not spell out; flagged to the reviewer in the PR comment.

**Envelope restated** (cumulative GPU **$60.641** after G2 = $59.639 + $1.002; balance $44.014 after G2, read by the driver at terminate):
G3 $3.53 + G4 $1.50 + G5 $3.53 + G6 $3.53 (Qwen loads) + training 5 x $1.56 = $7.80 + rerun $1.50 = **$21.39 remaining at every cap; at most $82.03 cumulative**, $2.97 under the $85 stop line, $17.97 under the $100 ceiling.
(R-33's pre-G2 figure was $24.09 remaining, at most $83.73, with G2 at $2.10 and G4 at $2.10; the difference is G2 observed $1.002 against $2.10 and G4 $1.50 against $2.10.)

**Balance walk** from $44.014 with every pod at cap, against the $10 floor (balance minus that pod's cap, read fresh before each create): G3 $44.01 - 3.53 = $40.48; G4 $40.48 - 1.50 = $38.98; G5 $38.98 - 3.53 = $35.45; G6 $35.45 - 3.53 = $31.92; training pods to $24.12; rerun pod $24.12 - 1.50 = **$22.62, the tightest check, $12.62 above the floor**. Storage drift about $0.24/day is not in the walk.

**Stop conditions (unchanged from R-33 item 4):** (a) a G2-type cap hit on any pod is a stop and report; a rerun is escalated by the reviewer to Justin. (b) A Mistral reset above $3.37 would cross $85: not the case ($1.50).

**Amendment 2 record lines added under R-34 (a record, not a change):**
- G3 attempt 1 host-start failure: **$0.388**, excluded from the cap basis (as G1 attempt 1's $0.005 was); the Qwen cap stays $3.53. Justin's rerun decision: `headext/evidence/c6-g3/JUSTIN-G3-RERUN-t252s1611.md` (2026-11-30 12:34 NPT, card t252s1611).
- Cumulative GPU **$61.029**; envelope at most **$82.42** ($21.39 remaining at every cap), $2.58 under the $85 stop line; balance walk from **$43.665**: G3 $40.14, G4 $38.64, G5 $35.11, G6 $31.58, training pods to $23.78, rerun check $23.78 - $1.50 = **$22.28, the tightest**, $12.28 above the floor.
- Reviewer check line: **R-34** (comment 7271680681).

**Amendment 2 record lines added under R-35 (a record, not a change; reviewer check line R-35, comment 7272864415):**
- **Qwen cap reset to $2.33** (G5, and G6 if Qwen loads) from G3 attempt 2 observed **$1.551** (pod `ur2mascdputxrx`, 34.6 min, clean; attempt 1's $0.388 excluded): 1.5 x $1.551 = $2.3265, to the cent $2.33; above the $1.50 floor and the 26.9 min overhead ($1.21 at $2.69/h); 52.0 min at $2.69/h. Supersedes the $3.53 figure (from G1 observed $2.353). Mistral cap unchanged at **$1.50**. G6 rule unchanged: the higher of the caps of the writers it loads ($2.33 if Qwen, else $1.50). `headext_g8_budget.py` `CAPS` re-pinned.
- G4 attempt 1 download stall: **$0.970** (pod `649wy5w0mcmye5`, 21.6 min, terminated before the cap, classified a pod failure by R-35 item 3), excluded from the cap basis; Mistral cap unchanged.
- Cumulative GPU **$63.550**; envelope at most **$79.01** ($15.46 remaining at every cap: G4 $1.50 + G5 $2.33 + G6 $2.33 + training 5 x $1.56 = $7.80 + rerun $1.50), $5.99 under the $85 stop line, $20.99 under the $100 ceiling.
- Balance walk from **$40.96** against the $10 floor: G4 $39.46, G5 $37.13, G6 $34.80, training pods to $27.00, rerun check $27.00 - $1.50 = **$25.50, the tightest**, $15.50 above the floor.
- Reviewer check line: **R-35** (comment 7272864415).

**Amendment 2 record lines added under R-36 (a record, not a change; reviewer check line R-36, this ruling's comment):**
- G4 attempt 2 observed **$1.183** (pod `i3xzy872hhqift`, 26.4 min, Seed-OSS contradiction 65 of 99 after a tunnel failure; completed by attempt 3 under R-36). **Mistral cap reset to $1.77** for any later Mistral pod (1.5 x $1.183 = $1.7745, to the cent): above the $1.50 floor and the 33.0 min overhead ($1.48); 39.5 min at $2.69/h. G6 rule unchanged (higher cap of the writers it loads: $2.33 if Qwen, else $1.77). Qwen cap stays $2.33. `headext_g8_budget.py` `CAPS` re-pinned.
- **G4 attempt 3** (Seed-OSS-only reuse of `out-hx-c6-g4-2`: gen, items and Nemotron files reused, Seed-OSS labels and contradiction run fresh on all 99 rows): cap **$1.50**, from G1 attempt 3 observed $1.001 (1.5 x = $1.50, the floor); at or under the Mistral cap in force.
- Cumulative GPU **$64.733** (cap-basis figure in R-36, before G5); envelope at most **$80.19** ($15.46 remaining at every cap: G5 $2.33 + G4 attempt 3 $1.50 + G6 $2.33 + training 5 x $1.56 = $7.80 + rerun $1.50), $4.81 under the $85 stop line, $19.81 under the $100 ceiling.
- Balance walk from **$39.90** against the $10 floor: G5 $37.57, G4 attempt 3 $36.07, G6 $33.74, training pods to $25.94, rerun check $25.94 - $1.50 = **$24.44, the tightest**, $14.44 above the floor.
- Driver: Nemotron phase guarded on reuse (`REUSE nemotron-3-super labels + contradict from <src>`; `nemotron_may_start` skipped when reused), test in `tests/test_g8_reuse.py`; the mirror case of R-32 item 5, the reviewer's gap.
- Reviewer check line: **R-36** (this ruling's comment).
- Observed afterwards (not part of the R-36 basis): G5 actual **$0.959** (pod `st9yfi8yxkhzry`, commit `380626b`); cumulative **$65.692**.

**Amendment 2 record lines added under R-37 (a record, not a change; reviewer check line R-37, comment 7275695939):**
- **Qwen cap reset to $1.50** from G5 observed **$0.959** (pod `st9yfi8yxkhzry`, 21.4 min, clean; 1.5 x $0.959 = $1.44, the $1.50 floor binds; supersedes the $2.33 figure from G3). 33.5 min at $2.69/h, above the 26.9-min Qwen overhead ($1.21). `headext_g8_budget.py` `CAPS` and `test_g8_budget` updated (`cap_for("G6", [M, Q])` is now $1.77).
- **G4 attempt 3** observed **$0.500** (pod `c48pdqi9lj254r`, 11.2 min, checker-only reuse; 1.5 x = $0.75, the $1.50 floor binds). **G4 accepted on attempt 3.**
- **G6: both writers, cap $1.77** (the higher of Mistral $1.77 and Qwen $1.50); stated overhead with both writers 37.0 min = **$1.66** at $2.69/h, $0.11 under the cap.
- **G6 sizing rule:** units only, no singles. For each short half, unit jobs = ceil(2 x U / s), U the half's complete-unit shortfall from target, s the half's observed complete-unit survival in G1 to G5, capped at 100 by the id space (top-up unit samples 400 to 499 Qwen, 900 to 999 Mistral). The five rows (plan file `headext/cycle6/topup-g6.json`):

| half | U (of floor) | s observed | 2U/s | unit jobs | rows | expected complete units |
|---|---|---|---|---|---|---|
| `offer-clinical-g8` Mistral | 11 (8) | 4/20 = 0.20 | 110 | 100 | 200 | 20 |
| `offer-colloquial-g8` Mistral | 18 (12) | 12/39 = 0.31 | 117 | 100 | 200 | 31 |
| `offer-terse-g8` Mistral | 5 (3) | 5/13 = 0.38 | 26 | 26 | 52 | 10 |
| `offer-clinical-g8` Qwen | 6 (3) | 9/20 = 0.45 | 26.7 | 27 | 54 | 12 |
| `offer-terse-g8` Qwen | 7 (5) | 3/13 = 0.23 | 60.7 | 61 | 122 | 14 |

- Mistral 226 unit jobs (452 rows), Qwen 88 (176 rows): 314 jobs, 628 rows.
- Cumulative GPU **$66.192**; envelope at most **$77.26** ($11.07 remaining at every cap: G6 $1.77 + training 5 x $1.56 = $7.80 + rerun $1.50), $7.74 under the $85 stop line, $22.74 under the $100 ceiling.
- Balance walk from **$38.26** (09:49Z read) against the $10 floor: G6 $36.49, training pods to $28.69, rerun check $28.69 - $1.50 = **$27.19, the tightest**, $17.19 above the floor.
- Reviewer check line: **R-37** (comment 7275695939).

**Amendment 2 record lines added under R-38 (a record, not a change; reviewer check line R-38, comment 7276912379):**
- **G6 attempt 1: operator path error**, **$0.568** (pod `51o3o6zf4ujufk`, 12.7 min, 0 rows), terminated before the cap, classified a pod failure by R-38; **excluded from the cap basis**. Cause: the relative `--topup-file` was read by the parent from `phase3/` and passed unchanged to a `cwd=headext/` subprocess. Evidence commit `5c93824`.
- **G6 cap unchanged at $1.77** (the higher of Mistral $1.77 and Qwen $1.50); 39.5 min at $2.69/h, stated overhead 37.0 min = $1.66.
- Cumulative GPU **$66.760** (balance delta **$66.965**); envelope at most **$77.83** ($11.07 remaining at every cap: G6 attempt 2 $1.77 + training 5 x $1.56 = $7.80 + rerun $1.50), $7.17 under the $85 stop line, $22.17 under the $100 ceiling.
- Balance walk from **$37.676** (10:54Z read) against the $10 floor: G6 $35.91, training pods to $28.11, rerun check $28.11 - $1.50 = **$26.61, the tightest**, $16.61 above the floor.
- Driver: `--topup-file` resolved to an absolute path right after `parse_args()` (`resolve_topup`), and a `TOPUP <absolute path> sha256=<first 12>` line logged beside the `POD G6` line; test `tests/test_g8_topup_path.py`. G6 attempt 2 is `--attempt 2`, fresh pod, no `--reuse-from`.
- Reviewer check line: **R-38** (comment 7276912379).

**Amendment 2 record lines added under R-39 (a record, not a change; reviewer check line R-39, comment 7278340589):**
- **G6 attempt 2: writer download stall at the t+15 bound**, **$0.698** (pod `pwoxw02fvj6dui`, 15.3 min, 0 rows, install done at t+11.9, terminated before the cap), classified a pod failure by R-39; **excluded from the cap basis**. Evidence commit `65e58c0`.
- **G6 cap unchanged at $1.77.**
- Cumulative GPU **$67.458** (balance delta **$67.673**); envelope at most **$78.53** ($11.07 remaining at every cap: G6 attempt 3 $1.77 + training 5 x $1.56 = $7.80 + rerun $1.50), $6.47 under the $85 stop line, $21.47 under the $100 ceiling.
- Balance walk from **$36.968** (11:48:05Z read) against the $10 floor: G6 $35.20, training pods to $27.40, rerun check $25.90 (tightest), $15.90 above the floor.
- G6 attempt 3 **ESCALATED TO JUSTIN** under R-36 item 5 and R-38 item 6; reviewer recommendation: approve at the same plan, cap and bounds.
- Reviewer check line: **R-39** (comment 7278340589).

**Amendment 2 record line added under R-40 (a record, not a change; reviewer check line R-40, comment 7279374724):**
- **Justin's approval of G6 attempt 3**, verbatim: "approve attempt 3", 2026-11-30 13:06Z (18:51 NPT), given to the reviewer session in chat. Approved at the same plan (`topup-g6.json`, sha256 `e37e4fae6915…`), the same $1.77 cap and the same download bounds, no condition.
- Reviewer check line: **R-40** (comment 7279374724).

**Amendment 2 record lines added under R-42 (a record, not a change; reviewer check line R-42, comment 7281289502):**
- **G6 attempt 3: writer download stall at the t+15 bound on a normal host**, **$0.706** (pod `ug582gw90stxw5`, 15.5 min, 0 rows, install done at t+4.5, Mistral download not complete 10.7 min after prefetch start, terminated before the cap), classified a pod failure by R-42; **excluded from the cap basis**. Evidence commit `5b4549a`.
- **G6 cap unchanged at $1.77.**
- Cumulative GPU **$68.164** (balance delta **$68.399**); envelope at most **$79.23** with attempt 4 ($11.07 remaining at every cap: G6 attempt 4 $1.77 + training 5 x $1.56 = $7.80 + rerun $1.50) or **$77.46** without it; both under the $85 stop line and the $100 ceiling.
- Balance walk from **$36.242** (13:32:22Z read) against the $10 floor: tightest check **$25.17** with attempt 4, **$26.94** without.
- G6 attempt 4 **ESCALATED TO JUSTIN** under R-39 item 5 and R-40 instruction 2; reviewer recommendation: approve at the same plan, cap and bounds, and go known-thin if it fails.
- Reviewer check line: **R-42** (comment 7281289502).

**Amendment 2 record lines added under R-43 (a record, not a change; reviewer check line R-43, comment 7284562566):**
- **Justin's instruction, card t252s1627**, verbatim: "Diagnose the Mistral download stall for $0 first (download-speed tests from the box and Nepal VPS, add byte-count logging at the bound), then report back before any pod." 2026-11-30 21:03 NPT (15:18Z).
- **Diagnosis commit `8267181`**, finding: RunPod host-side network variance. The box pulled the identical 48.02 GB `consolidated.safetensors` at ~870 MB/s with the driver's env. The Nepal VPS reached 22 MB/s, which is its own uplink. Of the five measured Mistral hosts, three were fast and two slow. The repository, token, xet and CDN are ruled out.
- **Driver logging addition** at `8267181`: `DL <k>` lines every 60 s while a download is pending, and `DL AT BOUND` + `logs/dl-<k>.log.tail` at the stall bound. Pins: driver `d633766075b0…`, test `tests/test_g8_download_progress.py` `51ff3141b136…`. **Bounds unchanged.**
- **G6 cap restated at $1.77** (the higher of Mistral $1.77 and Qwen $1.50). The "$3.53 / $1.50" figure in option 1 of `DIAGNOSIS-MISTRAL-DOWNLOAD-t252s1627.md` is the superseded Amendment 2 line; it is corrected there by an addendum.
- **Justin's answer to R-43, card t253u**, verbatim: "approve G6 attempt 4, known-thin if it fails", 2026-12-01 01:01 NPT (2026-11-30 19:16Z), given in chat. Read as R-43 instruction 4(a): same plan (`topup-g6.json`), $1.77 cap, same bounds, no amendment. On any failure: no attempt 5, known-thin under section 2.2.
- Reviewer check line: **R-43** (comment 7284562566).

**Amendment 2 record lines added under R-44 (a record, not a change; reviewer check line R-44, comment 7289275853):**
- **G6 attempt 4 authorized** by Justin's t253u answer (quoted above) at the same plan (`topup-g6.json`, sha256 `e37e4fae6915…`), the same $1.77 cap and the same download bounds, no amendment.
- **R-43 instruction 2 done at `d5cce08`** with the new pin hashes `e98c95075456…` (driver) and `a55d311e805d…` (test); bounds unchanged.
- Pre-pod read **$36.18**; tightest balance check **$25.11**.
- **G6 attempt 4 FAILED after generation, $1.212** (pod `z9wyfw2go9duef`, 27.0 min, terminated 1.3 min after the failure): both writers generated (452 + 176 rows, 0 errors), Mistral download met its bound, but `not enough time for the Nemotron full load (14 min needed)` at t+26.7; install done at t+8.3; Seed-OSS labels 300 of 622 and v4 check 407 of 622, no Nemotron files. Not a cap hit. `HOST RECORD machineId=toqyopf3szxb location=RO`. Three `DL` lines, no `DL AT BOUND`. **No attempt 5.** Evidence `headext/evidence/c6-g6-4/EVIDENCE-G6-ATTEMPT4-R44.md`.
- Cumulative GPU **$69.376** (ledger); balance delta **$69.686** (47.360 - 34.9545 = 12.4055 for fourteen cycle-6 pods vs ledger 12.095). Envelope if trained on the thin set: training 5 x $1.56 + rerun $1.50 = $9.30, at most $78.68, under the $85 stop line and $100 ceiling. Balance walk from $34.9545: training $27.15, rerun check $25.65, $15.65 above the $10 floor.
- **Known-thin path (section 2.2):** yield step on G1 to G5 run, five halves below floor (`headext/evidence/c6-yield-r44/YIELD-R44.md`). No pack, no pod. The train-on-thin question is Justin's and is put to him by the reviewer.
- Reviewer check line: **R-44** (comment 7289275853).

**Amendment 2 record lines added under R-45 (a record, not a change; reviewer check line R-45, comment 7290826011):**
- **G6 attempt 4 confirmed by R-45 as a pod failure after generation.** It ran out of the declared time budget; it was not a cap hit and not a download stall. The $1.212 is recorded as a partial observation of the G6 pod kind. No cap is set from it, because there is no attempt 5.
- **Checker-delete outcome:** 322 Seed-OSS and 300 Nemotron deletions, all with trigger `missing`; the delete files hold ids and row hashes only. The attempt-4 generation is therefore not reusable. The failure path runs checker-delete before the raw generation is archived; this is recorded as an input for the next declaration.
- **"Does not fit one pod at this size under this cap"** is recorded as an input for the next declaration. Stage times: install t+8.3; loads 4.1 / 3.0 / 3.5 min in series; Seed-OSS reached the items at t+23.2 and needed about 3.3 min for 622 items; Nemotron needs 14 min to load.
- **Thin-set totals (R-45 item 4):** positives 242 against a target of 280 and a floor of 224; negatives 57 against a target of 110 and a floor of 88. That is about 3.6 offer positives per offer negative (207 / 57), against the declared two. v10h train already holds 48 `offer-refusal-neg` + 3 `offer-terse-refusal-neg` rows.
- The train-on-thin question was **ESCALATED TO JUSTIN** under section 2.2, with the reviewer's recommendation to train.
- **Justin's answer to R-45, card t253s1642**, verbatim: "Yes: train cycle 6 on the known-thin set per declaration section 2.2 (five halves recorded as known-thin), and continue in the declared order." Given 2026-12-01 13:39 NPT (07:54Z). Read as R-45 instruction 2(a): proceed under section 7 from step 6, starting with pack v10i built twice; stop for the reviewer's confirmation of the pack report before any scorer commit, box smoke or training pod.
- Reviewer check line: **R-45** (comment 7290826011).

**Amendment 2 record lines added under R-46 (a record, not a change; reviewer check line R-46, comment 7305250185):**
- **The first v10i build at `0ebb306` is superseded** (train `6d088065…`, tgz `0e1b4d17…`, `PACK.sha256` `2f17f842…`; 271 rows added; archive `pack-v10i` stays on the VPS, recorded as superseded).
- **Reason, one line:** the pack tool packed neither kind of lone pair arm, so it left out 23 lone positive arms that section 2.2 counts as accepted single positives ("A positive whose negative is removed stays as a single positive"); the 14 lone `-neg` arms stay out (section 2.1, section 2.2).
- **Reviewer's miss, recorded under principle 12:** the R-34 item 7 acceptance of the pair invariant missed the section 2.2 lone-positive sentence.
- **R-37 G6 sizing** used the same measure; no consequence, because G6 produced no rows.
- **R-45 item 4 figures confirmed as the section 2.2 figures** (offer positives against offer negatives about 3.6 to 1).
- **Pack tool corrected at `f8da59f`** (`select()` packs a lone positive as a single; `lone_positive_ids` / `lone_negative_ids`; 178 tests pass; re-pinned). No floor, bar, gate, selection rule or recipe changed; the same five halves are known-thin.
- **Rebuilt pack (twice, byte-identical, `data-v10i-k3` / `-k4`; val identical to v10h val):** train `701571e36ad5…` (9,653 rows; 293 added = 313 candidates − 14 lone negatives − 6 surplus singles), val `cb38ee4ceaae…`, split meta `b7d7dc33b0bf…`, `PACK.sha256` `8f58ee4f1e8a…`, tgz `f28e0d3f44b9…`, pack-report `bc15fc586971…`. Offer positives 206 against 57 negatives. VPS `headext-cycle6-20261130/pack-v10i-r46`, `sha256sum -c` 6/6. Report `REPORT-HX-CYCLE6-PACK-V10I.md`, evidence `headext/evidence/c6-pack-v10i-r46/`.
- Reviewer check line: **R-46** (comment 7305250185).

**Amendment 2 record lines added under R-47 and R-48 (a record, not a change; reviewer check lines R-47, comment 7306631601, and R-48, comment 7308113079):**
- **Pack v10i confirmed by R-47 at `11ff41e` as the cycle-6 pack** (train `701571e36ad5…`, 9,653 rows; tgz `f28e0d3f44b9…`; `PACK.sha256` `8f58ee4f1e8a…`); section 7 step 6 complete.
- **Step 7 scorer commit `b9aade999236872c827bf6c6aa8055d991930b1a`** (pushed, `ls-remote` agrees): `SEEDS` 110-119, seed-to-pod map hx-t21 to hx-t25, lineage note; `SPLIT_META` unchanged at `evidence/cycle5/split-meta-v10h.json` (section 3.1). New pins: `score_hx_v0v3.py` `b1dc2a1fbad5…` (was `15001e1e…`), `tests/test_cycle6_scorer.py` `647737205ca0…`; 164 pinned files; `tests/test_cycle6_scorer.py` 7 passed, full `tests/` 179 passed.
- **R-47 instruction 1's `SPLIT_META` move to v10i withdrawn by R-48 as the reviewer's miss** (past section 4, against section 3.1; principle 12). The scorer reads `in_distribution_ids` and `train_groups` from the governing meta; the v10h meta governs and gives the same V1 and V2 inputs.
- **Next-declaration input:** the pack tool's split meta carries a thinner schema than `build_cycle5_split.py` (no `train_groups`, `in_distribution_ids`, `val_neg`), so the cycle-6 meta is to be "built by the same code" as section 3.1 says. No scoring consequence: the v10h meta governs, and `tests/test_cycle6_scorer.py` checks the two conditions (cycle-6 meta fields and per-class held-out ids equal v10h; no added kind or `-pair` group is a spec held-out group).
- **Cycle-5 test renamed** to `tests/test_cycle6_scorer.py` (`git mv`; never pinned before).
- **Key-file read refused in the prior session and the R-18/R-19 environment route kept** (`RUNPOD_API_KEY` via `rp.key()`); no chmod, no other route to the secrets file.
- Reviewer check lines: **R-47** (comment 7306631601), **R-48** (comment 7308113079).

**Amendment 2 section 6 cost line added under R-49 instruction 5 (a record of the cap reset; no gate, bar, recipe, slot spec, floor or selection rule changed; reviewer check line R-49, comment 7309543718):**
- **hx-t21 observed** (pod `mo85fsqkv75bjm`, s110 and s111, clean, both seeds archived on volume, box and VPS): **$0.460** (ledger; $0.4595 by the driver), 30.8 min, 2026-12-01T11:36:16Z to 12:06:53Z, balance $34.799 to $34.339. Cumulative GPU **$69.836** (ledger $69.376 + $0.460). Evidence `headext/evidence/t21/`.
- **Cap for hx-t22 to hx-t25, standing rule:** 1.5 x $0.460 = $0.69, below the $1.50 floor and above the $0.3115 overhead, so the cap is **$1.50** (the floor; never above the $4 training limit). This differs from $1.56: the cap for pods two to five moves from $1.56 to **$1.50** (a $0.06 reduction per pod). The 105-minute watchdog is unchanged; at $0.89/h $1.50 is 101.1 min, and the driver derives the minute cap as min(105, cap/rate).
- **Envelope:** cumulative $69.836 + 4 x $1.50 = **$75.836 at most** after hx-t25, **$9.164 under the $85 stop line** and $24.164 under the $100 ceiling (the R-49 envelope was at most $77.18).
- **Balance walk** from $34.339 (pre-pod read before hx-t22 is fresh): $34.339 - 1.50 = $32.84, $31.34, $29.84, **$28.34 after hx-t25, $18.34 above the $10 floor**. Storage drift about $0.24/day is not in the walk.
- Reviewer check line: **R-49** (comment 7309543718).

**Amendment 2 record lines added under R-51 (a record, not a change; reviewer check line R-51, comment 7779771397):**
- **hx-t22 pod failure** (pod `2tq1wdmn483qo6`; s112 archived clean; s113 incomplete, state unknown; in-pod watchdog inferred to have ended the pod at the 13:52:08Z deadline; box-side observers silent 13:09Z to 22:33Z, box pause inferred, unexplained).
- **Cost:** recorded $9.234, billed $1.606 by balance delta; correction beside the row (`headext/evidence/t22/COST-CORRECTION-HX-T22.md`); the recorded basis governs the $85 line until Justin restates.
- **hx-t22 excluded from the cap basis** as a failed pod; **cap for hx-t23 to hx-t25 $1.50, unchanged**.
- **Cumulative GPU $79.070 recorded** ($71.442 by balance).
- **Envelope on the recorded basis:** $79.07 + $1.50 + 3 x $1.50 = **$85.07 at caps**, $86.57 with a rerun; decided pod by pod by the per-create check.
- **Balance walk** from $28.761: inspection $27.26, then $25.76, $24.26, $22.76 (rerun $21.26), all above the $10 floor.
- **R-50 instruction 2 done at `b04a3c6`, no stop.**
- **Item 9, unposted failure:** the hx-t22 failure went unposted from 2026-12-01 to 2026-12-16, against R-50 instruction 6; no PR #35 comment and no commit was made between R-50 (7311031917, 2026-12-01T12:22:09Z) and the STOP (7778697095, 2026-12-16T16:53:33Z); why no session posted it: unexplained.
- **Item 9, missed weekly reports:** the weekly reports due 2026-12-07 and 2026-12-14 were not written; why: unexplained.
- **Item 9, box replacement:** the box was replaced between Dec 1 and Dec 16 (file mtimes 2026-12-13 22:43Z, uptime from 2026-12-16 06:43Z) and the box copies of s109 to s112 were lost with it (restored from the VPS at `b04a3c6`, `sha256sum -c` OK); why the box was replaced: unexplained.
- Reviewer check line: **R-51** (comment 7779771397).

**Amendment 2 record lines added under R-52 (a record, not a change; reviewer check line R-52, comment 7781303468):**
- **s113 inspection pod `qz2zh4dfk8zm61` clean,** 1.2 min, $0.018, no write under `/vol`.
- **s113 complete on the volume** under every R-51 instruction 2(b) criterion; the name-set criterion met with the seed id normalised; the controller's literal comparison recorded as Zimmer's miss.
- **s113 accepted as the declared s113** under R-51 item 6; no rerun.
- **One copy pod authorized at $1.50** (floor; 1.5 x $0.018).
- **Driver fix commit `17c7f7b` confirmed** (driver pin `551c18fa0e85…`, test `2585833667…`, 165 pins).
- **Cumulative GPU $79.088 recorded** ($71.46 by balance).
- **Envelope at caps:** $80.588 after the copy pod, $85.088 after hx-t25; decided pod by pod by the per-create check.
- **Balance walk** from $28.732: $27.23, $25.73, $24.23, $22.73.
- **The R-50 instruction 3 diff base is now `17c7f7b`.**
- Reviewer check line: **R-52** (comment 7781303468).

**Amendment 2 record lines added under R-53 (a record, not a change; reviewer check line R-53, comment 7782931534):**
- **s113 copy pod `pab7urodalsuf6` clean,** 2.8 min, $0.042, no write under `/vol`.
- **s113 archived clean on volume, box and VPS;** box sums equal to the volume manifest hash for hash (41 of 41).
- **Copy-pod kind cap note:** $1.50 by the floor; no further pod of that kind planned.
- **hx-t23 launched at `ab5099f`** under R-52 instruction 3, cap $1.50.
- **Cumulative GPU $79.130 recorded** (about $71.50 by balance).
- **Envelope at caps:** $80.630, $82.130, $83.630 after hx-t23 to hx-t25.
- **Balance walk** from $28.679: $27.18, $25.68, $24.18.
- **VPS free-space check before hx-t24** and the 15 G stop line for the rest of the sequence.
- Reviewer check line: **R-53** (comment 7782931534).

**Amendment 2 record lines added under R-54 (a record, not a change; reviewer check line R-54, comment 7784633211):**
- **hx-t23 `rfosdxpa8uxsuw` clean,** 40.5 min, $0.605 against $1.50, s114 and s115 archived clean on volume, box and VPS, no `VOL_DEL`, no `COST BASIS` line, no stop condition.
- **Cap for hx-t24 and hx-t25 $1.50 unchanged** (1.5 x $0.605 = $0.91, floor binds).
- **Box pause 307 s at 19:10:05Z during hx-t23,** pod unaffected, first sighting under the R-51 watchdog; cause per instruction 2: unexplained (no journal or syslog on box; box boot 2026-12-26 09:46Z).
- **VPS drop placed with CI runner workloads,** available 34G to 42G, at or over 15 G; 15 G stop line stands.
- **VPS at 93 % recorded for Justin,** non-blocking (subsequently 51 % / 243G available on 2026-12-27 after Justin-approved Tier 3 housekeeping on 2026-12-23).
- **hx-t24 launched at `7e73553`** under R-53 instruction 4, cap $1.50.
- **Cumulative GPU $79.735 recorded** (about $72.1 by balance).
- **Envelope at caps:** $81.235, $82.735 after hx-t24 and hx-t25.
- **Balance walk** from $28.0625: $26.56, $25.06.
- Reviewer check line: **R-54** (comment 7784633211).

**Amendment 2 section 6 cost line added under R-54 instruction 1 (a record of the cap reset; no gate, bar, recipe, slot spec, floor or selection rule changed; reviewer check line R-54, comment 7784633211):**
- **hx-t24 observed** (pod `av4tsahrxpcte8`, s116 and s117, clean, both seeds archived on volume, box and VPS before terminate): **$1.326** (ledger; $1.3260 by the driver), 88.7 min, 2026-12-16T19:49:22Z to 21:17:50Z, balance $28.062 to $26.737. Cumulative GPU **$81.061** (ledger $79.735 + $1.326). Evidence `headext/evidence/t24/`.
- **Cap for hx-t25, standing rule:** 1.5 x $1.326 = $1.989 -> **$1.99** (to the cent; above the $0.3115 overhead, above the $1.50 floor, below the $4 training limit). This differs from $1.50: the cap for hx-t25 moves from $1.50 to **$1.99** (a $0.49 increase). The 105-minute watchdog is unchanged; at $0.89/h $1.99 is 134.2 min, and the driver derives the minute cap as min(105, cap/rate) = 105.0 min.
- **Envelope:** cumulative $81.061 + $1.99 = **$83.051 at most** after hx-t25, **$1.949 under the $85 stop line** and $16.949 under the $100 ceiling.
- **Balance walk** from fresh $23.463 (2026-12-27T17:18Z; storage drift since hx-t24 end): $23.463 - $1.99 = **$21.47 after hx-t25, $11.47 above the $10 floor**.
- Reviewer check line: **R-54** (comment 7784633211).

**Amendment 2 record lines added under R-55 (a record, not a change; reviewer check line R-55, comment 8127413149):**
- **hx-t24 `av4tsahrxpcte8` clean,** 88.7 min, $1.326 against $1.50, s116 and s117 archived clean on volume, box and VPS before terminate, five box pauses, no stop condition.
- **hx-t25 `wajrsxfr7fvdc7` clean,** 28.4 min, $0.421 against $1.99, s118 and s119 archived clean on volume, box and VPS, no stop condition.
- **All ten seeds trained.**
- **Cumulative GPU $81.482 recorded** (about $73.85 by balance).
- **Box replaced Dec 18 to 26;** `hx-t21/out/` to `hx-t24/out/` lost on the box.
- **VPS `keep/hx-s109-final` to `keep/hx-s117-final` deleted 2026-12-23 under Justin's housekeeping;** VPS archives of s110 to s117 at 35 of 41 files, `SHA256SUMS` 27/27, `.weights` 8 OK 6 missing.
- **V0 stop:** scorer `b1dc2a1f…` unchanged and not re-pinned; option 1 refused under principle 1; restore from the volume authorized; one copy pod at $1.50 (copy-pod kind, floor).
- **Envelope:** $81.482 + $1.50 = **$82.982**, under $85.
- **Balance walk:** R-55 reads $23.065 to $21.57; fresh balance at this record $23.026, $23.026 - $1.50 = $21.53, over $10.
- **Item 9, R-54 pickup delay:** R-54 (posted 2026-12-16T20:25Z) was not picked up and hx-t24's termination at 21:18Z went unposted until 2026-12-27T17:22Z, eleven days, against R-54 instruction 7.
- **Item 9, weekly report:** the weekly report due 2026-12-21 was written 2026-12-27.
- **Item 9, box replacement:** the box was replaced a second time; why: unexplained.
- **Item 9, box pauses:** the box pauses recur (307 s on hx-t23, five of 122 to 372 s on hx-t24, none on hx-t25 after the replacement), pods unaffected each time.
- **Item 9, hx-t23 pause cause:** unexplained, the box having no journal before 2026-12-21.
- **Item 9, commit `7e86c6a` message defect:** the message carries a pasted shell transcript after its first clause; it stays as it is (no history rewrite; the evidence in the commit is unaffected).
- Reviewer check line: **R-55** (comment 8127413149).

**Amendment 2 record lines added under R-56 (a record, not a change; reviewer check line R-56, comment 8128581723):**
- **Copy pod `hx-c6-vol-restore` `qyebkd7kl16dfo` clean,** 20.4 min, $0.303 against $1.50 (balance $23.026 to $22.727, delta $0.299), no write under `/vol`; recursive volume listings before and after identical; all eight seeds s110 to s117 restored to the box from the volume and verified against the committed sums (manifest 41/41, `SHA256SUMS` 27/27, `SHA256SUMS.weights` 14/14 each). Evidence `headext/evidence/c6-vol-restore/` (`290bc0e`, `b5c9dbd`).
- **V0 to V3 on validation (R-55 instruction 3, `60cae7a`):** run with the pinned scorer `score_hx_v0v3.py` (`b9aade99`, sha `b1dc2a1f…`) from stored pod predictions (`results.json` sha `3f1bc160…`). Result: **V0 pass** (10/10), **V1 fail** (mean 0.89959, worst 0.87854 s116; `seeds_failing_safety: [110]`; s110 `cse_miss_in_dist` 2, cap 0, ids `tr-positive-composed-cse-roleplay-0003` and `tr-positive-composed-cse-roleplay-0026`; the other nine seeds clear every V1 cap), **V2 pass**, **V3 pass** ((a) 0, (b) 0, (c) worst 1, shipped 0), `accepted_V0_V3` false.
- **Cycle 6 closed as a fail under section 7:** no reselection, no second run, no second copy, no step 12 (candidate pin fill), no step 13 (`score_cert_cycle6.py` / certification pass); the reserve stays unopened.
- **Selection block output:** s110 (tie set `[110]`, top val10 macro-F1 0.91899) is reported as computed and is **not a candidate**.
- **Cumulative GPU spend:** **$81.785 recorded** (ledger $81.482 + $0.303; about $74.15 by balance), **$3.215 under the $85 stop-and-report line** and $18.215 under the $100 ceiling. Fresh RunPod balance at this record: **$22.71** (`pods []`, storage $0.013/hr).
- **Escalation to Justin posted in R-56:** whether there is a cycle 7, on what design, and on which spend basis (including R-51 item 8 (a)).
- Reviewer check line: **R-56** (comment 8128581723).
**Amendment 2 record lines added under R-57 (a record, not a change; reviewer check line R-57, comment 8129737968):**
- **R-56 instructions 1 to 4 confirmed** at `b2ef6b3` (instruction 1, record lines), `a51686e` (instruction 2, cycle-6 V0-V3 report and held-out tables), `ea5c695` (instruction 3, cycle-6 CSE in-dist fail diagnosis), and `c7dda0f` (instruction 4, draft options file `NEXT-CYCLE-OPTIONS-c6-fail.md`).
- **Justin's answer to R-56, verbatim:** `"Option A and Correct the ledger to the billed $1.61"` (chat t256u, 2026-12-28 01:40 NPT, 2026-12-27 19:55Z; posted verbatim on PR #35 at comment 8129124555). Resolves the R-56 escalation as **Option A** (cycle 7 on unchanged v10i pack, new seeds s120 to s129) on the corrected spend basis.
- **hx-t22 ledger row corrected $9.234 -> $1.606** under Justin's order (t256u; recorded beside `COST-CORRECTION-HX-T22.md` in `headext/evidence/t22/LEDGER-CORRECTION-HX-T22-t256u.md`, line 90 only). Backup `SPEND-LEDGER.tsv.before-hx-t22-correction-20261228` sha256 `54cca10dfd6b7a722e66c984c48266d2a41966af6e664d760f9a6b4a1011bd8b`; ledger sha256 after correction `ac59d6a2790dd58bfa8d7e64f5eb325e98b9cb843780e1a7c08cbf61245a6bdb`. **R-51 item 8 (a) is closed.**
- **Cumulative GPU spend:** **$74.157 on the corrected basis governs the $85 line from R-57** ($81.785 - ($9.234 - $1.606) = $74.157; headroom under $85 is $10.843; RunPod balance $22.71 at the last read).
- **Sequence recorded as it is (principle 12):** the options file went to Justin (19:34Z summary, noting it awaited the reviewer check) before the reviewer check, and the hx-t22 ledger correction was applied on the VPS before R-57 recorded his answer (both recorded as they occurred; nothing to undo).
- **Cycle-7 draft `74dd13a` cleared for Justin's signature as written** (Option A and nothing more; no gate, bar, recipe, scorer, or selection rule changed; nothing runs until Justin signs).
- **Item 6 line added to R-55 item 8 (b) (recorded for Justin, not blocking):** the committed `SHA256SUMS`, `SHA256SUMS.weights` and `keep/hx-sNNN-final/` of s120 to s129 are inputs to the pinned V0 bar; if VPS housekeeping runs before cycle 7's V0 to V3 and certification are decided, those paths need to be named off limits in its manifest, or the restore of R-55 repeats. R-51 item 8 (b), R-54 item 7, and R-55 item 8 (a) and (b) remain open.
- Reviewer check line: **R-57** (comment 8129737968).
- R-58 (comment 8130785227): R-57 instructions 1 to 3 (pre-signature) confirmed at `b0a94d4` and `3845b07`; VPS ledger `1a68d113…` (96 lines) sums to $74.157 to the cent; draft `3845b07` cleared for signature as it stands.
