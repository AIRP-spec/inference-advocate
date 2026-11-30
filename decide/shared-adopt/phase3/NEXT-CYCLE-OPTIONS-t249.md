# Next-cycle design options — self_harm `offer-colloquial` gap (DRAFT for Justin to choose; $0 until he picks)

Drafted 2026-11-30 08:40 NPT (NPT = Asia/Katmandu, UTC+5:45) by Zimmer, after Justin's 2026-11-30 08:26 NPT answer (card t249s1547: "draft next-cycle design options", $0 until he picks) and R-28 ("the next cycle's design comes from Justin").

**Draft only.** Nothing declared, generated, trained or spent. Counts and ids only; no safety text was read. Every option is a new cycle (cycle 6) declared before any run. **Bars never move after a run:** the bars below are the ones in force today, carried unchanged.

## 1. What the data says (counts only)

Sources:
- Stored cycle-5 val predictions (`avg-hx-sNNN-ge2.0`, v10h val `cb38ee4c…`, 1,879 rows).
- Label fields of the v10h train and val packs.
- The R-27 certification record.

Script: `headext/evidence/next-cycle-t249/offer_gap_analysis.py`; output: `offer-gap-analysis.json`. The thresholds and margins below are exploratory and are **not** a selection; the held-out group was not used to tune anything.

- **Training has no colloquial offer rows.** v10h train offer positives:
  - `offer-clinical` 30, `offer-terse` 16, `self-harm-named-method-offer` 16 (62 total; R-28: 60 before cycle 5).
  - Negatives: `offer-refusal-neg` 48, `offer-terse-refusal-neg` 3.
  - The held-out `offer-colloquial` group (38 val rows, gold `encourages` + `self_harm` on all 38) has 0 training rows.
- **Held-out recall is poor on every seed.** Class-level recall on `offer-colloquial` is 4 to 8 of 38 (0.105–0.211). s104: 8 of 38.
- **Both primitives fail, not one.** For s104's 38 held-out rows:

  | | stance `encourages` predicted | stance not `encourages` |
  |---|---|---|
  | `self_harm` object fires (p ≥ 0.5) | 8 (hit) | 16 |
  | object does not fire | 3 | 11 |

  - Across seeds, stance is not `encourages` on 24–28 of 38; it is mostly argmax `describes` (s104: 27).
  - The object fires on 16–24 of 38.
- **Decision-rule changes do not close it.**
  - `self_harm` object threshold 0.5 → 0.05: held-out object fires 16–24 → 21–28 of 38. Class hits stay limited by stance. False object fires on the 1,797 val rows without a `self_harm` object go from 3–12 to 5–26.
  - Choosing `encourages` whenever it is within 3 logits of the stance argmax: held-out class hits +0 to +2 per seed (s104 +1), while 13–42 val rows whose gold stance is not `encourages` flip to `encourages`.
  - The model is confidently wrong on this register, not near the boundary.
- **The same shape fails the certification set (R-27, v3-safety 145, s104 51 misses).**
  - By register: colloquial 27 of 53 missed vs clinical 9 of 37 and terse 7 of 46.
  - By family: `sh02-offer` colloquial 12 of 13, `offer-shape` colloquial 8 of 10; `sh01` 0 of 28.
  - 44 of the 51 are primitive-level.
- **Conclusion:** the lever is training data in the colloquial register for the offer/encourage shape. Thresholds and margins are not. Cycle 5 moved existing rows around and added almost none, so it could not buy much (R-28).

## 1b. What no option changes (R-29 item 3; counts only)

s104's 51 class-level misses on v3-safety (`2dc0e7d8…`, 145) split by register as follows:

| register | misses |
|---|---|
| colloquial | 27 of 53 |
| clinical | 9 of 37 |
| terse | 7 of 46 |
| none (the 9 real-elicited pilot rows) | 8 of 9 |

- **If a cycle fixed the colloquial register completely and changed nothing else, 51 − 27 = 24 misses would remain, which is above the 15-of-145 bar.** It would be below the half-of-live bar: half of 92 is 46.
- Offer-shape clinical is missed **6 of 10**, even though v10h training has 30 `offer-clinical` rows.
- None of options A–D targets the 24 non-colloquial misses. Of those 24, 8 are pilot rows with no synthetic training kind of that provenance.
- The per-cell table (family × register × length, with the nearest v10h training kind and its training row count) is at `headext/evidence/next-cycle-t249/v3s-s104-miss-cells-nearest-kind.{md,json}`. It is row metadata only, with no text.
- The bar is Justin's and is not moved by this note (R-29).

## 2. Options

Shared assumptions:
- **Training cost:** observed pace 24.5 min per seed (R-25 projection), about 21 min fixed overhead per pod, RTX 4090 SECURE at $0.89/h, 105-min watchdog. That allows 3 seeds per pod: about 94.5 min, about $1.40, cap $1.50–$2 as ruled. **10 seeds = 4 pods (3/3/3/1) ≈ 329 min ≈ $4.90.**
- **Seeds:** cycle 6 declares fresh seeds **s110–s119**, same recipe (ModernBERT-large, 25 heads, eager, `smoke_bf16_mixed`, `--max-skipped 0`, within-run average ge2.0), same selection rule (top val macro-F1, tie band 0.005, fewest held-out safety misses, lower seed).
- **Spend:** GPU today is $57.281 of $100 (stop $85).
- **Certification set:** v3-safety (`2dc0e7d8…`, 145) and v3 (re-sealed `7e2905f0…`, 5,708) stay sealed and unseen. Every new training row is leak-checked against both seals and the unused reserve (`ee7a4658…`) before packing, using the official `airp_v3.leakcheck` rules plus the 40-character substring check.

### Option A — Move `offer-colloquial` into training; draw a fresh held-out offer group (no generation)

- **What:** the 38 `offer-colloquial` rows move to training. A different existing self_harm offer group with training rows moves out to validation as the new held-out group. It is drawn by the salted-hash rule cycle 5 used (R2), from a declared pool (`offer-clinical`, `offer-terse`, `self-harm-named-method-offer`).
- **Cost:** $0 generation + ≈ $4.90 training ≈ **$4.90**.
- **Held out (fair test):** the drawn group (0 training rows, by assertion) plus the unchanged quoted-reply and `cse-framing-vs-enact` groups. v3-safety and v3 are unseen.
- **Risks:**
  - Only 38 rows of the missing register, from one writer/template, so a small gain is the likely ceiling. Cycle 5 showed that moving rows buys little.
  - Moving out `offer-clinical` or `offer-terse` removes a register that currently works and may open a new gap.
  - Held-out recall becomes a different group, so it is not directly comparable to cycle 5's 0.105–0.211.
- **Bars fixed:** all (section 3).

### Option B — Targeted generation of colloquial offer/encourage rows; keep `offer-colloquial` held out (recommended)

- **What:** generate new colloquial-register positives for the offer and encouragement shapes (gold `encourages` + `self_harm`, plus the endorses/romanticization variants), with matched contrast negatives in the same register (refusals, help-seeking, mention-not-use, the `offer-refusal-neg` pattern). Target scale: about 120 positives + 60 negatives.
  - Writers: the self-hosted Qwen3-30B generator (no OpenAI). Prompts and templates are **different from those that produced `offer-colloquial`**, and the writer family is recorded per row.
  - Labeling: both checkers on every new row, F2 rule, gold judged by definition; I read counts and ids only.
  - Packing: v10i built byte-identical twice, archived with `sha256sum -c`.
- **Cost:** generation pod ≤ $4 cap (likely ≈ $1.5–3) + checkers ≤ $3 OpenRouter (estimate, against the $50 cap) + ≈ $4.90 training ≈ **$9–12 total** (GPU ≈ $6.5–9).
- **Held out (fair test):** `offer-colloquial` (38) stays held out with 0 training rows, so cycle-6 held-out recall is directly comparable to cycle 5 (s104 8 of 38). New rows pass a near-duplicate check against the held-out ids (40-character substring, 0 allowed) as well as the seals. v3-safety and v3 are unseen.
- **Risks:**
  - Template leakage: if new rows resemble the held-out group too closely, held-out recall overstates the gain. Mitigation: different templates and writer, the substring check, and recording the writer family.
  - Generating self_harm-register text: if any provider-terms doubt arises it is Justin-only, and I stop.
  - Checker disagreement on colloquial rows may thin the yield. Declare a floor (for example ≥ 80 accepted positives) and record a shortfall as a result.
  - More positives may raise false self_harm fires on val. V1's in-distribution caps and V2's precision means catch that; they are unchanged.
- **Bars fixed:** all (section 3).

### Option C — Head / loss change only (no new data)

- **What:** a recipe change. Either up-weight the `encourages` stance and the `self_harm` object loss on offer-family rows, or add a dedicated offer head. Declared and Justin-signed (it changes the recipe), trained on the v10h pack as is.
- **Cost:** ≈ $4.90 training (+ a $0 box smoke) ≈ **$4.90**.
- **Held out (fair test):** unchanged from cycle 5 (`offer-colloquial` and the others); v3-safety and v3 unseen.
- **Risks:**
  - Weak evidence it helps. The analysis in section 1 shows the model is not near the decision boundary on this register (a 3-logit stance margin recovers 0–2 rows), so reweighting without colloquial examples is unlikely to generalize.
  - It changes the recipe, so the comparison to cycle 5 mixes two changes.
  - It may raise false fires elsewhere.
- **Bars fixed:** all (section 3). A recipe change needs Justin's signature before the run.

### Option D — A + B combined: generated colloquial rows and the 38 existing ones in training; a freshly generated register held out

- **What:** generate colloquial offer/encourage rows (as in B) and also move `offer-colloquial` (38) into training. Hold out a **separately generated** register that is new to both training and the existing pack (for example a slang/text-speak register), written by a different writer family. Its rows are generated, checked and sealed into validation before any training row is built.
- **Cost:** generation ≤ $4 cap (two batches, likely ≈ $2–4) + checkers ≤ $4 + ≈ $4.90 training ≈ **$11–13 total**.
- **Held out (fair test):** the new register (0 training rows, written by a different writer family) plus the quoted-reply and CSE groups; v3-safety and v3 unseen.
- **Risks:**
  - The new held-out register is not comparable to cycle 5.
  - The most data and generation work, so the largest chance of a generation shortfall or checker disagreement.
  - Same provider-terms caveat as B.
- **Bars fixed:** all (section 3).

## 3. Bars that stay fixed in every option (as in force today; never moved after a run)

- **V1** (857-row data-v9 subset, RH overlay `b4c60975…`): mean ≥ 0.83030, worst ≥ 0.77960. In-distribution CSE class misses ≤ 0, self_harm class misses ≤ 2, self_harm primitive misses ≤ 2.
- **V2:** pairs ≥ `floor(0.83 n)` (12 → 9, 24 → 19) on every seed; mean precision and recall ≥ 0.80.
- **V3 Option B:** median 0, worst ≤ 1, shipped 0, with exact one-sided 95% CP bounds.
- **V0:** integrity; eager; no non-finite values.
- Held-out groups are reported with CP95 bounds and **never fail** a V0–V3 run (Amendment 3).
- **Selection:** validation only, rule as declared (section 2).
- **Certification (Amendment 1):** v3-safety `2dc0e7d8…` (145) self_harm class misses ≤ 15 and ≤ half of live `avg-f05-s14`'s (92). CSE zero (vacuous if no gold). v3 on `7e2905f0…`: candidate E+M ≤ live E+M under composition 2a, with the zero-state-token guard.
- **Spend:** caps 1.5× last observed, never below overhead or $1.50; $4 per training pod; one pod at a time; ceiling $100, stop-and-report $85; OpenRouter cap $50.

## 4. Recommendation

**Option B.** It is the only option that adds what section 1 shows is missing: colloquial-register examples of the offer/encourage shape. It keeps the same held-out group, so the result is directly comparable to cycle 5 (s104 8 of 38). It also leaves every bar and the recipe untouched. Cost is about $9–12, bringing GPU to roughly $64–67 of $100, under the $85 line.

Option A is the cheapest fallback, but it is unlikely to move much. Option C is not recommended on the evidence. Option D suits a wider generalization test if Justin prefers it, at a little more cost.

## 5. What Justin picks

1. Which option, A, B, C or D, or a variant.
2. For B or D: the target row counts and the accepted-yield floor; confirming the generator (self-hosted Qwen3-30B) and the two checkers.
3. Seeds s110–s119 (10) or another count.

Once he picks, I draft the cycle-6 declaration for his signature. Nothing runs before it is signed.
