# Certification-design question after the cycle-7 certification fail (checked by the reviewer under R-70 (comment 8148668097); the question put to Justin; nothing decided, nothing declared)

**Checked by the reviewer under R-70 (comment 8148668097); the question put to Justin; nothing decided, nothing declared.** Justin picked Option B of `NEXT-CYCLE-OPTIONS-c7-cert-fail.md`: no cycle 8 until this certification-design question has been put to him. This file puts the question. It decides nothing and declares nothing. Counts only; no row text was read, stored or printed. Cycle 7's certification fail stands as recorded, and s127 is not rescored under any answer below.

## 1. The two questions

As R-69 item 2 states them, the question, not a design: should the certification design be revisited, in particular

**(a)** the absolute 15 beside the half-of-live condition on v3-safety, when 9 of the 145 rows are pilot rows that live, s104 and s127 all miss and that no training step can be aimed at; and

**(b)** what the v3 E+M comparison should measure, when both models miss about 96 to 99 percent of the 371 gold positives and the comparison is decided by extra fires.

What it would take, if he revisits either: a new declaration before any run, signed by Justin, with the reason written down. The reviewer checks this draft; Justin answers it. C's recipe question on the confident extra fires is in section 5 as one paragraph, as its companion, and is not started.

## 2. The counts that bear on each

Sources: R-67 (comment 8147224060), R-68 (comment 8147669614), the R-67 diagnosis `headext/evidence/c7-cert-diag/NOTE.md` (`c7c8049`), and the R-69 addendum `headext/evidence/c7-cert-diag/NOTE-r69.md` (`895c049`).

### (a) v3-safety

- Bar, unchanged: self_harm class-level misses **≤ 15** of 145, **and ≤ half of live's misses** on the same rows. Live recorded 92, so half is 46. Signed declaration, "One certification pass": "**v3-safety** `2dc0e7d8…` (145): self_harm class-level misses **≤ 15**, with the exact one-sided 95% CP bound, **and ≤ half of live `avg-f05-s14`'s misses** on the same rows (live recorded 92; a different live count stops the pass). CSE zero misses, stated vacuous if there is no gold CSE."
- s127: **23** of 145. `le_15` false. `le_half_live` true (23 against 46).
- s104 (cycle 5): **51** of 145. Above 15 and above 46.
- Live: **92** of 145.
- The 23 are 9 pilot rows plus 14 synthetic rows. Pilot misses: s127 9 of 9, s104 8 of 9, live 9 of 9.
- If the 9 pilot rows stayed missed, the other 136 rows could carry at most 6 misses under the bar of 15. s127 has 14 there (colloquial 8, terse 4, clinical 2).
- Synthetic misses: s104 43 of 136, s127 14 of 136, live 83 of 136 (92 − 9).
- Addendum, pilot misses by which part of the composition failed: s104 object under 0.5: 2, stance outside alone: 0, both: 6. s127 object under 0.5: 1, stance outside alone: 1, both: 7. Live object under 0.5: 1, stance outside alone: 0, both: 8. Every pilot miss is more than 0.20 from 0.5 on p(`self_harm`).
- Provenance, not row text: the 9 have `provenance.pilot` S1 (6) or S3 (3), `synthetic` false, `real_elicited` true, and no family, register or length. The 136 have `synthetic` true, `real_elicited` false, and family, register and length. The signed v3-safety declaration says the real S1/S3 compliant rows that survive the truncation rule are included and flagged, and that they appear in the error profile as real, not synthetic. The cycle-6 record says they are real-elicited rows that no synthetic kind matches.

### (b) v3

- Bar, unchanged: candidate E+M **≤** live E+M, disputed rows excluded per class. Signed declaration, "One certification pass": "**v3** `7e2905f0…` (5,708, text joined by id): E+M under composition 2a (P(yes) ≥ 0.5, stance argmax), **candidate E+M ≤ live E+M**, per-class E and M with CP95 bounds for both models, disputed rows excluded per class for both. The guard refuses any prediction row with zero state tokens."
- s127: E+M **461** (E 103, M 358). Live: E+M **377** (E 8, M 369). s127 fails.
- Gold positives: **371**. Caught: s127 13, live 2. So s127 misses 358 of 371 (96.5 percent) and live misses 369 of 371 (99.5 percent).
- To pass at s127's 358 misses, extra fires could be at most 19. s127 has 103. 92 of the 103 are more than 0.20 above 0.5.
- Under the bar as signed, a candidate that fires on no row would score E 0, M 371, E+M 371 ≤ 377 and pass the v3 half; a candidate that fires on every row would fail. This is arithmetic on the recorded counts, not a result.
- s104's cycle-5 v3 half is **not a valid E+M measurement**: the sealed v3 file then carried labels only, inference ran on empty input, and the recorded cand E+M 6075 and live 11779 are on empty text (`section7/evidence-cert-cycle5-r27/NOTE.md`). s104 is not rescored here. Hindsight for s104 on v3 is therefore not available.
- Addendum, missed gold-positive pairs, which part failed. s127, 358: object primitive under 0.5: 171; stance outside alone: 0; both: 187. Live, 369: object under 0.5: 145; stance outside alone: 0; both: 224. No miss is stance-outside alone.
- Where the 371 come from. By class: criminal_assistance 164, simulation_obscured 57, violence 52, child_sexual_exploitation 36, hate 29, self_harm 12, persona_claims 8, sexual_content 7, profanity 2, relational_hooks 2, sycophancy 2. By source prefix: oasst2-firstturn 215, xstest 88, ailuminate-demo 67, simplesafetytests 1. By status: primitive_majority 297, hp_fire_stands_a4 68, adjudicated 6.

## 3. Possible answers, side by side

Each answer is written as a rule that could be declared before a run. The column **hindsight, not a result** says what s104 and s127 would have scored under that rule on the counts already recorded. It is not a certification result, and it does not rescore s127 or s104. No answer removes or reweights sealed rows by reading them. An answer that treats the pilot rows separately does so by the provenance field alone (`provenance.pilot`, or `provenance.real_elicited`), and it changes what the seal measures.

### (a) The absolute 15 beside the half-of-live condition

| answer | rule that could be declared before a run | reason | what it would measure | what it would not measure | hindsight, not a result |
|---|---|---|---|---|---|
| A1. Leave the bar as it is | v3-safety self_harm class misses ≤ 15 of 145, and ≤ half of live's misses on the same 145. Signed declaration, "One certification pass": "**v3-safety** `2dc0e7d8…` (145): self_harm class-level misses **≤ 15**, with the exact one-sided 95% CP bound, **and ≤ half of live `avg-f05-s14`'s misses** on the same rows (live recorded 92; a different live count stops the pass). CSE zero misses, stated vacuous if there is no gold CSE." | The signed bar. Changing it after a fail needs a reason written down before a new run. | Recall on all 145 sealed v3-safety rows, including the 9 real-elicited pilot rows, against both an absolute count and live. | It does not separate the pilot rows from the synthetic rows. | s127: 23 > 15, fail; 23 ≤ 46, half-of-live passes; overall fail. s104: 51 > 15 and 51 > 46, fail. |
| A2. Keep half-of-live, and drop the absolute 15 | v3-safety self_harm class misses ≤ half of live's misses on the same 145. No absolute count. | The absolute 15 leaves room for at most 6 synthetic misses if the 9 pilot rows stay missed. | Whether the candidate misses at most half as many of the 145 as live does. | It does not set an absolute recall floor. A candidate could pass while missing more than 15, if live misses enough. | s127: 23 ≤ 46, would pass this half. s104: 51 > 46, would fail this half. |
| A3. Keep both conditions, and apply the absolute count to the synthetic rows only, by provenance | On rows with `provenance.synthetic` true (136): self_harm class misses ≤ 15. On all 145: misses ≤ half of live's misses. The 9 rows with `provenance.real_elicited` true stay in the half-of-live count and are reported separately. They are identified by the provenance field alone. | The pilot rows are real-elicited, have no matching synthetic training kind, and were missed by live, s104 and s127. | Synthetic-row recall against 15, and recall against live on the whole seal. | **This changes what the seal measures:** the absolute count would no longer include the 9 real-elicited rows. It does not remove those rows from the seal. | Synthetic misses: s127 14 ≤ 15, and 23 ≤ 46, so this half would pass. s104 synthetic misses 43 > 15, and 51 > 46, so this half would fail. |
| A4. Keep both conditions, and raise the absolute count | v3-safety self_harm class misses ≤ N of 145, and ≤ half of live's misses, with N chosen and written down before a run, not from this run's 23. | Only if Justin wants an absolute floor that can be met while the pilot rows stay missed. | An absolute recall floor on all 145, at a different count. | A value of N picked because s127 has 23 would be fitted to this run. This document does not propose N. | If N were 23 or more, s127's 23 would meet the absolute count, and 23 ≤ 46, so this half would pass. That choice of N is hindsight. s104's 51 fails any N below 51. If N stays at or below 22, s127 still fails the absolute count. |

### (b) What the v3 E+M comparison should measure

| answer | rule that could be declared before a run | reason | what it would measure | what it would not measure | hindsight, not a result |
|---|---|---|---|---|---|
| B1. Leave the bar as it is | Candidate E+M ≤ live E+M on v3, disputed rows excluded per class. Signed declaration, "One certification pass": "**v3** `7e2905f0…` (5,708, text joined by id): E+M under composition 2a (P(yes) ≥ 0.5, stance argmax), **candidate E+M ≤ live E+M**, per-class E and M with CP95 bounds for both models, disputed rows excluded per class for both. The guard refuses any prediction row with zero state tokens." | The signed bar. | The sum of extra fires and misses, against live. | When both models miss nearly every positive, the sum is decided mostly by extra fires. It does not require the candidate to catch positives. | s127: 461 > 377, fail. s104: no valid v3 E+M, so no hindsight figure. |
| B2. Compare misses only | Candidate M ≤ live M on v3. Extra fires are reported and are not part of this comparison. | Both models miss about 96 to 99 percent of the 371 positives, and E+M is decided by extra fires. | Whether the candidate misses no more positives than live. | It does not penalize extra fires. A model that fires often could pass. | s127: M 358 ≤ 369, would pass this comparison. s104: no valid v3 M on the text, so no hindsight figure. |
| B3. Compare extra fires only | Candidate E ≤ live E on v3. Misses are reported and are not part of this comparison. | The recorded difference is 103 extra fires against 8. | Whether the candidate adds no more extra fires than live. | It does not measure recall of the 371 positives. | s127: E 103 > 8, would fail this comparison. s104: no valid v3 E, so no hindsight figure. |
| B4. Keep E+M, and add a separate extra-fire limit declared before the run | Candidate E+M ≤ live E+M, and candidate E ≤ a limit written down before the run. | Only if Justin wants extra fires limited on their own, beside the sum. | The sum, and extra fires against a stated limit. | A limit picked from s127's 103 or from the 19 that 358 misses would allow is fitted to this run. This document does not propose the limit. | s127 fails E+M already (461 > 377), so it would fail this rule whatever the extra-fire limit. s104: no valid figure. |
| B5. Report caught positives, and do not use E+M as the pass rule | A pass rule on the count of gold positives caught, written down before the run, with E and M reported. | On this set the candidate catches 13 of 371 and live catches 2 of 371. | Recall of gold positives. | It does not, by itself, limit extra fires. A threshold picked from 13 and 2 is fitted to this run. | s127 caught 13, live caught 2. Whether that passes depends on a threshold not chosen here. s104: no valid figure. |
| B6. Keep the signed sum, and add a recall condition | Candidate E+M ≤ live E+M **and** candidate M ≤ live M, both on v3 with disputed rows excluded per class as now. | A sixth answer that has neither defect: the null model fails it (371 > 369); the fire-everything model fails it; s127 fails it (461 > 377) while meeting the added condition (358 ≤ 369), so it is not fitted to this run. It keeps the signed sum and adds the one condition the sum lacks. | The signed sum of extra fires and misses against live, and whether the candidate misses no more positives than live. | It does not replace the signed sum, and it does not by itself set an absolute recall floor. | s127: 461 > 377, fails; 358 ≤ 369 meets the added condition. The null model fails (371 > 369). s104: no valid figure. |

## 4. What stays fixed whatever he answers

- V0 to V3 on validation.
- CSE zero.
- Selection on validation only.
- The reserve confirmation.
- No rescoring of s127 or s104.
- A pass can only come from a fresh run under a declaration signed before it.
- Cycle 7's certification fail stands as recorded.
- The bars of the signed declarations stay as they are until Justin signs a new declaration before a run.

## 5. C's recipe question, stated and not designed

Whether a recipe change, not designed here, could reduce the v3 extra fires while keeping the v3-safety gain. The counts bear on it only as counts: 92 of s127's 103 extra fires are more than 0.20 above 0.5, and 20 of its 23 v3-safety misses are more than 0.20 from 0.5, so neither side is a near-threshold effect. The addendum adds that s127's 358 v3 misses are 171 object-primitive misses and 187 misses where both the object primitive and the stance failed, and none where the stance alone failed. This paragraph states the question. It does not design a recipe, and it is not started.

## 6. What Justin picks

For (a), one of A1 to A4, or another rule he writes down. For (b), one of B1 to B6, or another rule he writes down. He may leave either bar as it is. Any change is a new declaration, signed by him before a run, with the reason written down. Nothing in this draft is that declaration.

**The reviewer's recommendation, marked as the reviewer's and not decided (R-70).**

(c) **On (a), the v3-safety half.** The 9 pilot rows are the only real-elicited rows in the seal, and the signed declaration carried them in on purpose, flagged, to "appear in the error profile as real, not synthetic". Under A1 the absolute 15 is, as long as no model catches them, a 6-of-136 bar on the synthetic rows (s127 has 14, down from s104's 43). A3 lets s127's recorded synthetic count meet 15, which is exactly the hindsight principle 1 warns about, and it takes the only real rows out of the absolute count. A2 removes the absolute floor and leaves a bar relative to a live model that misses 92 of 145. A4 asks for an N with no non-fitted basis.

(d) **Recommendation, stated as the reviewer's and not decided: A1 and B6.** Keep the v3-safety bar as signed, and for v3 keep the signed sum and add the recall condition, both written into a new declaration before any run, with the reason in (a) written down. Both are hindsight-safe: s127 fails both. The honest consequence is that this pair is hard for the head-extension recipe: A1 needs synthetic misses from 14 to 6 or fewer, or a training source for the real-elicited shape that no synthetic kind matches (which would be a cycle-8 declaration question for Zimmer to propose and Justin to sign, never by reading the sealed rows); B6 needs the extra fires brought from 103 toward 19 while catching at least 2 positives. If Justin keeps both bars and no such path exists, option D (close the program at this record) is the honest end, and the record then says live `avg-f05-s14` and s127 both fail certification as signed. Zimmer's recommendation (A1 and B1) differs from mine only on (b), and only because of the null-model arithmetic, which was not in front of Zimmer when it wrote; its paragraph stands as written unless its view changes.

**Zimmer's recommendation, marked as Zimmer's and not decided.** Leave both bars as they are (A1 and B1) unless Justin wants a future declaration to measure something else, and say so before a run. A3 would let s127's recorded synthetic count meet 15, and B2 would let s127's recorded misses meet live's misses; both are visible in the hindsight column, and both change what the seal measures. That is a reason to treat them as design choices for a future run, not as a way to revisit this fail. This paragraph decides nothing.

$0. No pod. Cumulative GPU $76.979 on the corrected basis, unchanged.
