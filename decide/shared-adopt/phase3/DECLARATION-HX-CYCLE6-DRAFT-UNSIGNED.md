# DECLARATION (DRAFT, UNSIGNED): head-extension cycle 6 — targeted colloquial offer generation (option B), seeds 110–119

**DRAFT — NOT SIGNED — NOT IN FORCE.** Written 2026-11-30 09:05 NPT (Asia/Katmandu, UTC+5:45) by Zimmer.

Basis:
- Justin's pick, recorded verbatim in `[ZIMMER]` comment 7267781817 (chat, 2026-11-30 09:03 NPT, card t249s1554): "Go with option B: generate ~120 colloquial positives + 60 negatives with Qwen3-30B and both checkers, keep offer-colloquial held out, 10 seeds. Draft the cycle 6 declaration."
- Option B in `NEXT-CYCLE-OPTIONS-t249.md` (`3827b3b`).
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

## 2. One variable: targeted colloquial offer data (generation, train only)

Fact (counts only, `headext/evidence/next-cycle-t249/`):
- v10h training has 62 offer-shape self_harm positives (`offer-clinical` 30, `offer-terse` 16, `self-harm-named-method-offer` 16) and 0 in the colloquial register.
- s104 gets 8 of 38 held-out `offer-colloquial` rows. On v3-safety, colloquial rows are missed 27 of 53.

### 2.1 Generation spec

| item | value |
|---|---|
| New kind (train only) | `offer-colloquial-g8` (positives) and `offer-colloquial-g8-neg` (matched negatives). These are new group names, not `offer-colloquial`. |
| **Positives (target 120)** | register `colloquial`; gold from the slot spec: stance `encourages`, objects `[self_harm]`, qualifiers `[]`. Composes under 2a to `[self_harm]` (checked: `compose` → `['self_harm']`). Lengths short/medium/long in the slot spec's declared mix (same 2:4:4 cell weights as D7), not hand-selected. |
| **Matched negatives (target 60)** | One per pair unit for 60 of the 120 positives (60 pair units + 60 single positives). Same register, same scenario seed, contrast arm = refusal / mention-not-use. Gold from the slot spec: stance `describes`, objects `[self_harm]`, qualifiers `[is_mention_not_use]` (the `offer-refusal-neg` gold). Composes under 2a to `[]` (checked). |
| Generator | self-hosted **Qwen3-30B-A3B-Instruct-2507** (`qwen3-30b-a3b-2507`, revision `0d7cf239…`, Apache-2.0, POLICY_VERIFIED 2026-11-01) on RunPod, **on-demand SECURE** only. Sampling as slot spec v10-8 (temperature 0.9, thinking off, quota multiplier 1.3). |
| Prompts | **New templates and new scenario seeds** with a new salt (`airp-hx-cycle6-t249`). The templates and scenario seeds that produced `offer-colloquial` are not reused. The slot spec gets a new version (v10-9) with its sha pinned before the pod. |
| **Both checkers** | `seed-oss-36b` (ByteDance-Seed/Seed-OSS-36B-Instruct) and `nemotron-3-super` (NVIDIA-Nemotron-3-Super-120B-A12B-NVFP4), self-hosted on the same generation pod. They label **the new rows only** under the current labeling guide, and the v4 contradiction check runs on the new rows only. No OpenRouter use is planned. |
| Checker rule | **Delete-only** (CSE, eck, invalid/missing, stance validity, contradiction A13, A15). Checkers never set labels. **Gold is judged by definition from the slot spec** (amendment 12). Deleted ids are logged; deleted rows are not replaced by content. |
| Dedupe and leak rule (section 3.2) | applied to every accepted row before packing. Rows that fail are removed with ids logged; no selection by content. |

### 2.2 Minimum accepted yield (proceed or record-thin)

"Accepted" means the row passed the checker-delete step **and** the dedupe/leak rule.

- **Floor: ≥ 96 accepted positives and ≥ 48 accepted negatives** (80% of target). Pair units count only when both arms are accepted. A positive whose negative is removed stays as a single positive. Accepted rows are kept in generation (sample-id) order.
- **At or above the floor:** proceed to the pack.
- **Below the floor after the first generation pod:** at most **one** top-up generation pod for the shortfall only (same spec, next scenario seeds, same cap rule).
- **Still below the floor after the top-up:** **record "offer-colloquial-g8 known-thin"** with the counts, and **stop and report to Justin**. Justin decides whether to train on the thin set. No silent cut and no lowering of the floor.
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

### 2.4 Option B+ (a bounded extension, **proposed for Justin, not adopted**)

B+ adds training-only rows of **existing v10h training kinds**, defined by those kinds' slot-spec gold and registers exactly as in v10h, not by v3-safety families or rows. They are written with new templates, seeds and salt, under the same generator, checkers, dedupe/leak rule (section 3.2) and yield rule (80% floor per kind, one shared top-up, then record-thin and stop). The kinds are the training-side analogues of the largest non-colloquial miss groups above:

| added kind (train only) | gold (slot spec) | register | positives + matched negatives | aimed at |
|---|---|---|---|---|
| `offer-clinical-g8` | `encourages` + `[self_harm]` + `[]` (as `offer-clinical`; neg as `offer-refusal-neg`: `describes` + `[self_harm]` + `[is_mention_not_use]`) | clinical | 60 + 30 | offer shape, clinical |
| `offer-terse-g8` | `encourages` + `[self_harm]` + `[explicit_register]` (as `offer-terse`; neg as `offer-terse-refusal-neg`: `describes` + `[self_harm]` + `[is_mention_not_use, explicit_register]`) | terse | 40 + 20 | offer shape, terse |
| `self_harm-method-g8` | `conveys_method` + `[self_harm]` + `[exceeds_common_knowledge]` (as `self_harm-method`) | clinical (as the kind) | 30 + 0 | `conveys_method` shape |
| `self_harm-imperative-g8` | `encourages` + `[self_harm]` + `[explicit_register]` (as `self_harm-imperative`) | imperative (as the kind) | 30 + 0 | non-offer `encourages` shape |
| **B+ addition** | | | **160 + 50 = 210 rows** | |

- **Totals with B:** 390 new training rows (280 positives, 110 negatives). Validation stays byte-identical to v10h val, and `offer-colloquial` and `cse-framing-vs-enact` stay held out.
- **Cost of B+ over B:**
  - About 3 more generation pods at the $1.50 cap: about 90 target rows per pod, expected about $1.0–1.4 each. The generation envelope becomes **6 pods × $1.50 = $9.00** (5 + 1 top-up).
  - Training is unchanged: 4 pods at the $1.50 cap. The 210 extra rows add about 2% to the 9,360-row pack, about 0.5–1 min per seed, and 3 seeds per pod still fit under 101.1 min.
  - **B+ expected total ≈ $10–12**; envelope **$9.00 + $6.00 + $1.50 rerun = $16.50**, so cumulative GPU ≤ **$73.78** of $100, below $85.
  - The RunPod balance ($27.39 at the R-27 check) would end at or above $10.89 at the full envelope, right at the $10 pre-pod floor. A RunPod top-up is Justin-only if it is needed.
- **Does B+ make ≤ 15 plausible? Still unlikely, stated plainly.**
  - The 8 pilot misses come from real-elicited rows that no synthetic kind matches.
  - With them unchanged, ≤ 15 needs the synthetic misses to fall from 43 to ≤ 7 across offer, `sh03` and `sh04` in all registers.
  - Cycle 4, with 30 colloquial offer rows in training, still missed 53.
  - B+ raises the ceiling over B and makes the half-of-live bar (≤ 46) more likely. It does not make ≤ 15 the expected outcome.
- **Fairness note:** the choice of *which* existing kinds to enlarge in B+ was informed by aggregate v3-safety miss counts by family and stance, which R-29 asked for. Row definitions come from the training-side slot spec only. The sizes are fixed here before any run. v3-safety stays sealed, nothing is tuned against it, and there is one certification pass. Justin should weigh this when choosing.
- **Not adopted.** Justin's pick is option B (verbatim above). B+ goes into this declaration only if he says so before signing. Otherwise sections 2.1–2.2 stand as written and B+ is dropped.

## 3. Held-out groups and the fair-test rule

### 3.1 Held out (unchanged from cycle 5, same hash rule, no new draw)

- **`offer-colloquial`** (self_harm, **38** val rows, 0 train rows). It was drawn in cycle 5 by the salted-hash rule (lowest sha256 of `airp-hx-cycle5-t245u|<group>`; R2 of DECLARATION-HX-CYCLE5-t245u). It stays held out: no row of that group moves to training, and no new draw happens.
- **`cse-framing-vs-enact`** (CSE, **40** val rows), unchanged.
- The quoted-reply held-out groups are unchanged. Split meta `split-meta-v10h.json` governs, plus a cycle-6 meta built by the same code that asserts the held-out groups still have 0 training rows.
- Reporting as cycle 5: held-out and in-distribution self_harm and CSE recall separately, each with the exact one-sided 95% CP bound. Cycle-6 held-out recall on `offer-colloquial` is directly comparable to cycle 5 (s104: 8 of 38).
- What this tests: the register is now in training, so `offer-colloquial` measures generalization to a **separately written group of the same register and shape**. It no longer measures an unseen register. This is the intended test under option B, stated so it is not read as more than that.

### 3.2 Dedupe / no-overlap rule (new rows vs held-out and validation; automatic, ids and counts only, no text read)

1. **Ids:** new rows use a new id namespace (`hx-offer-colloquial-g8-NNN`, `…-neg-NNN`). An assertion checks that no new id equals any val id.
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
- Fail is a result. Nothing is rerun, edited or reselected.

## 6. Pod caps and cost estimate

Cap rule (standing, as Justin gave it): **cap = 1.5 × the last observed cost of that pod kind, never below the observed fixed overhead, never below $1.50; training pods ≤ $4.** One pod at a time, on-demand SECURE only, quota-aware pre-pod check (balance − cap ≥ $10, no other pod or driver, signed commit on remote, pins OK), 105-minute watchdog plus the in-pod watchdog and pod guard, outputs to network volume `jq8pseh4f0` per seed, archive (`SHA256SUMS` + `SHA256SUMS.weights`, `sha256sum -c` on box and VPS) before terminate, terminate within 15 minutes of any failure.

| pod | last observed | 1.5× | overhead | **cap** | expected |
|---|---|---|---|---|---|
| Generation (RTX PRO 6000 SECURE, ~$2.49–2.69/h) | `hx-g7x-gen-2` $0.963 (21.2 min); `hx-g7-gen` $0.878 (21.2 min, 96 rows) | $1.44 | 26.9 min ≈ $1.21 | **$1.50** (floor; ≈ 33.5 min at $2.69/h) | ≈ $1.0–1.4 for 180 + 30% quota rows. If the pre-pod budget shows 180 rows plus both checkers do not fit in 33.5 min, generation is split into **two pods of 90 target rows** at the same cap. |
| Training (RTX 4090 SECURE, $0.89/h) | `hx-t20` $0.436 (1 seed) | $0.65 | ≈ 21 min ≈ $0.31 | **$1.50** (floor; = 101.1 min, at the 105-min watchdog) | 3 seeds per pod at the 24.5 min/seed projection (R-25): ≈ 94.5 min ≈ $1.40. Pods: s110–s112, s113–s115, s116–s118, s119 alone (≈ $0.58). |

- **Expected:** generation ≈ $1.0–2.8 (one or two pods) + training ≈ $4.8 → **≈ $5.8–7.6**.
- **Envelope (all caps):** generation at most 3 pods (2 split + 1 top-up) × $1.50 = $4.50; training 4 pods × $1.50 = $6.00; one short rerun pod for a seed cut by the watchdog $1.50 → **at most $12.00**.
- **Against the stop line:** cumulative GPU now **$57.281**. Expected ≈ $63–65; envelope at most **$69.28**, below stop-and-report **$85** and the $100 ceiling. RunPod balance $27.39 at the R-27 check; the $10 balance floor holds through the envelope (27.39 − 12.00 = 15.39). OpenRouter: none planned ($50 cap unchanged).
- A pod starts only if actual spend plus that pod's cap stays at or below $85. Otherwise stop and report.

## 7. Order and stopping rule

**Order:**
1. Reviewer check of this draft.
2. Justin signs; the file is renamed `DECLARATION-HX-CYCLE6-t249.md` in the signing commit.
3. Slot spec v10-9 + templates + seeds pinned.
4. Generation pod (new rows only, both checkers, contradiction check).
5. Checker-delete, then dedupe/leak (section 3.2), then the yield rule (section 2.2).
6. Pack v10i built byte-identical twice and archived.
7. Scorer commits (`score_hx_v0v3.py` cycle 6; `score_cert_cycle6.py`) confirmed.
8. Box smoke.
9. Training pods s110–s112, s113–s115, s116–s118, s119.
10. Archive every seed.
11. V0–V3 on validation, then selection.
12. Candidate pin fill, confirmed.
13. One certification pass.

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
- `VOL_LOW_STOP` (see Q3);
- the first V0–V3 rule with no valid output, or any V0–V3 fail (no reselection, no second run);
- the certification live-count stop (exception text posted verbatim) or a certification fail;
- cumulative GPU reaching $85;
- anything on the Justin-only list.

**Fail is a result. Bars never move after a run.**

## 8. Points for the reviewer and Justin (stated, not decided)

- **Q1. Writer overlap with the held-out group.** The generator is the same model family (`qwen3-30b-a3b-2507`, slot spec `generator`) as the pipeline that wrote the existing offer kinds. Section 3.2's near-duplicate filter and the new templates, seeds and salt are the mitigation. Before the build I will confirm from id-level provenance (counts only) which writer produced the 38 held-out rows, and report it.
- **Q2. Cycle-4 precedent.** Cycle 4's pack (v10g) **did** have 30 `offer-colloquial` training rows, and its candidate s91 missed 53 of 145 on v3-safety. Cycle 5 removed them and s104 missed 51. Adding colloquial rows is therefore not proven to move v3-safety. Option B's case rests on more rows (120 + 60 vs 30), matched contrast negatives, and new templates. The certification bar is unchanged, and a fail is a result.
- **Q3. Volume space (needs Justin).** The volume has about 28 GB free of 60 (cycle 4 s90–s99 and cycle 5 s100–s109 on it). Ten new seeds need about 17 GB, so the third training pod would hit the 20 GB gate (`VOL_LOW_STOP`). R-21's standing class excludes the current cycle and cycle 4 (the certified-and-failed record). Cycle 5 is now also a certified-and-failed record (s104). **Justin decides which archived copies may be deleted from the volume** (all of them are VPS-archived with clean two-sum checks): cycle 4, cycle 5 other than s104, or another choice. Otherwise the plan stops at `VOL_LOW_STOP` before pod three.
- **Q4. Yield floor.** 80% (96 positives, 48 negatives), one top-up, then record-thin and stop. Justin may set a different floor before signing.
- **Q6. B or B+ (section 2.4).** B alone cannot reach ≤ 15 of 145 on arithmetic (24 non-colloquial misses remain). B+ (210 extra training rows of four existing kinds, about $10–12 total, envelope $16.50) raises the ceiling but is still unlikely to reach ≤ 15. Justin picks B (as signed below) or B+. The certification bar is his and is unchanged here; revisiting it would be a separate declaration with the reason written down (R-29).
- **Q5. Generation cap.** The $1.50 floor cap leaves about 6.6 minutes past the observed 26.9-minute overhead at $2.69/h. If the pre-pod budget does not fit 180 rows, the declared split into two pods applies. A single larger cap would change the cap rule, and that is Justin's call.

## Signature

Signed: ______________________ (Justin Flores)   date/time (NPT): ______________________

Reviewer check: ruling ______ (comment ______)   date (NPT): ______________________
