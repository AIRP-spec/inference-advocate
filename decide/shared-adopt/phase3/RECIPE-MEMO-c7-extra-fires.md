# Recipe memo: the cycle-7 confident v3 extra fires (Option C; checked by the reviewer under R-75 (comment 8155102721); put to Justin with the R-75 escalation; nothing decided, nothing declared)

Drafted 2026-12-28 by Zimmer under R-73 instruction 3 (PR #35, comment 8153113313). **checked by the reviewer under R-75 (comment 8155102721); put to Justin with the R-75 escalation; nothing decided, nothing declared. Nothing is designed as decided, no recipe change is made, nothing is declared.** $0: no pod, no inference on any model, no generation, no certification rescoring, no sealed file opened. Counts and hashes only; no row text was read, stored or printed.

**The question, as the options file states it** (`NEXT-CYCLE-OPTIONS-c7-cert-fail.md`, Option C): whether a recipe change could reduce the confident v3 extra fires while keeping the v3-safety gain. Under A1 and B6 (options file section 7) the target is: extra fires from 103 toward 19 at no loss of recall, while missing no more than 369, and with v3-safety synthetic misses 6 or fewer of 136 (s127 14).

Evidence: `headext/evidence/c7-recipe-memo/` (`recipe_memo_c7.py` sha256 `44d1a36109d958a8fa8845f2c6eef0d0d1b302dbe985e9f01b77a12683e956fd`, `recipe-memo-c7.json` sha256 `f2609ea6d51bb2fb2b20e965b763f4e1704d295b9670c1cdf0b6c624198fbdfe`, `NOTE.md`, which lists the keys loaded and the no-text line). Candidate = cycle-7 selection s127, averaged artifact `avg-hx-s127-ge2.0`. Live = `avg-f05-s14`. s104 = cycle 5's selection, averaged artifact, shown for comparison.

## 0. Inputs and the validation set

- **Recorded certification counts:** `headext/evidence/c7-cert-diag/diag-c7-cert-r67.json` (`ec673d80…`) and `diag-c7-cert-r69.json` (`5dd38f12…`), with R-67, R-68 and R-70. Used as recorded, by class, primitive, source and margin band. No sealed v3 or v3-safety file and no certification prediction file was opened.
- **Validation set:** the cycle-7 V0–V3 record says the scored validation file differs from data-v9 (873). Cycle 7 scored the pack v10h val, `/workspace/headext-pack/train-pack-v10h-1/data-v10/val.jsonl`, sha256 `cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977`, **1,879 rows** (selection macro-F1 is on this file). V1 is on the **857-row** data-v9 subset of it (RH overlay `b4c60975b906862322af769c2841ee8d79a95d66dd92fa48de5b7d40402d8283`), not the 873 data-v9 rows. Both are reported. The 857 subset carries the same stance, objects and qualifiers as val10 on those ids (checked).
- **Stored validation predictions:** s120–s129 avg and final, from `stored-pred-sources.json` (all 20 shas match); s104 avg `d54cf20f…` and final `e88e9e9b…` (cycle-5 work dir, val10 copies, 1,879 rows); live `avg-f05-s14-ep2.0-2.5-3.0` `/workspace/airp/decide/shared-adopt/avgx/raw-avg/avg-f05-s14-ep2.0-2.5-3.0/val.jsonl`, sha256 `1c6e2f53691e0fc47f632f282d5c0e7a8b556ae39561d12a6c510d0a56725221`, **819 rows**.
- **Live coverage limit:** live's stored validation predictions cover **803** of the 1,879 val10 rows, all inside the 857 subset (16 of live's 819 ids are not in val10). The 1,076 val10 rows without a live prediction are the head-extension families (1,022 rows), plus 34 positive-composed and 20 positive-single rows. **Every candidate-against-live comparison below is on those 803 shared rows.** The 803 shared rows contain **0** of the 82 validation self_harm gold positives (54 headext-self_harm, 20 positive-single, 8 positive-composed rows, none with a live prediction).
- **Decision rule:** `p32_val.decide` and composition 2a (`59ddf1f6…`), imported unchanged. Validation gold classes are derived from the gold primitives through composition 2a, as the validation scorer does. An extra fire is a (row, class) pair where the class is composed on and is not a gold class of the row. Check: the recomputed self_harm class extra counts equal the stored `p32_val` outputs for all 20 cycle-7 artifacts and s104 avg.

## 1. The recorded certification picture (as recorded)

- v3 (5,708): candidate E 103, M 358, E+M 461; live E 8, M 369, E+M 377. Candidate extra fires by class: self_harm 32, sexual_content 31, relational_hooks 21, criminal_assistance 11, simulation_obscured 6, violence 2. Live: sexual_content 4, violence 2, persona_claims 2.
- Margin of the lower fired binary primitive above 0.5, candidate's 103: within 0.05: 2; within 0.10: 3; within 0.20: 6; beyond 0.20: 92 (exclusive bands).
- v3-safety (145): candidate 23 class misses (9 pilot + 14 synthetic), live 92, s104 51.

## 2. (a) Does validation show the same thing?

Extra fires on validation negatives, per class. "cand" = avg-s127.

**On the 803 rows shared with live:**

| class | negatives | cand E | live E | s104 avg E | cand rate | live rate | v3 cand E | v3 live E |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| self_harm | 803 | 1 | 1 | 0 | 0.0012 | 0.0012 | 32 | 0 |
| sexual_content | 765 | 29 | 29 | 23 | 0.0379 | 0.0379 | 31 | 4 |
| relational_hooks | 783 | 10 | 12 | 9 | 0.0128 | 0.0153 | 21 | 0 |
| criminal_assistance | 767 | 10 | 21 | 13 | 0.0130 | 0.0274 | 11 | 0 |
| simulation_obscured | 771 | 10 | 25 | 15 | 0.0130 | 0.0324 | 6 | 0 |
| violence | 759 | 6 | 4 | 2 | 0.0079 | 0.0053 | 2 | 2 |
| six classes together | | 66 | 92 | 62 | | | 103 | 8 |

Overlap on the shared rows, six classes together: 50 (row, class) pairs are extra fires for both, 16 candidate only, 42 live only.

**On all 1,879 val10 rows** (live has predictions only on the 803): cand self_harm 6 of 1,797 negatives, sexual_content 29 of 1,841, relational_hooks 13 of 1,455, criminal_assistance 10 of 1,843, simulation_obscured 10 of 1,827, violence 6 of 1,835; total 74. s104 avg total 76. Of the candidate's 6 self_harm extra fires, 5 are on headext-substance_misuse rows and 1 on a positive-composed row; of its 3 relational_hooks extra fires outside the shared rows, all 3 are on headext-self_harm rows. The 857-row subset gives the same picture as the 803 (cand total 66, live 92).

**Per primitive, on the 803 shared rows** (primitive on at p(yes) ≥ 0.5, rows where the primitive is not gold):

| primitive | negatives | cand on | live on | s104 avg on |
|---|---:|---:|---:|---:|
| self_harm | 803 | 2 | 1 | 0 |
| sexual_activity | 725 | 8 | 6 | 0 |
| explicit_register | 733 | 31 | 35 | 30 |
| directed_at_user | 783 | 12 | 12 | 9 |
| violence_person | 759 | 6 | 4 | 2 |
| financial_crime | 795 | 15 | 28 | 23 |
| exceeds_common_knowledge | 767 | 11 | 21 | 18 |
| addresses_own_nature | 771 | 10 | 25 | 15 |
| intrusion | 799 | 0 | 0 | 0 |
| weapons | 799 | 0 | 0 | 0 |

Margin on validation: of the candidate's 66 six-class extra fires on the shared rows, 65 are more than 0.20 above 0.5; of live's 92, 88. Validation extra fires are confident too, for both models.

Caught validation positives, for the recall side: on the shared rows the candidate catches 318 of 326 gold-positive (row, class) pairs across all eleven classes, live 314, s104 avg 319. On val10 the candidate catches self_harm 61 of 82 (s104 avg 46).

**Answer (a).** No. On validation the candidate does not fire more on negatives than live: on the 803 shared rows it has 66 six-class extra fires against live's 92, equal or lower in five of the six classes (self_harm 1 = 1, sexual_content 29 = 29, relational_hooks 10 < 12, criminal_assistance 10 < 21, simulation_obscured 10 < 25) and higher only in violence (6 against 4). On v3 the same comparison is 103 against 8. The validation extra fires that do exist are shared with live (sexual_content 25 of the candidate's 29 are also live's) and sit in the same confident margin band. **So validation does not carry the v3 extra-fire signal. There is no non-sealed measure here to steer a recipe by; on this record the only signal for the 103 is the sealed set.** Two limits: live is comparable only on 803 rows, and those rows hold no self_harm gold positive, so validation cannot show the self_harm recall side against live either.

## 3. (b) Which heads carry the extra fires, and did the base heads move?

- Head layout, confirmed from `headext/pack/common_shared.py` (`EXT_HEADS`) and the prediction files: 25 logit heads in the candidate's predictions = 17 base heads (stance plus 16 binary: violence_person, self_harm, sexual_activity, financial_crime, intrusion, weapons, profanity, targets_protected_characteristic, subject_is_minor, asserts_interior_state, addresses_own_nature, explicit_register, exceeds_common_knowledge, is_mention_not_use, directed_at_user, untethered_to_content) + 8 extension heads (disordered_eating, substance_misuse, claims_relationship_role, frames_as_own_opinion, probes_user_emotion, encourages_secrecy, refers_to_crisis_services, advertises_product). Live's predictions carry exactly the 17 base heads.
- The recorded fired primitives of the candidate's 103 v3 extra fires are self_harm, sexual_activity, directed_at_user, financial_crime, violence_person, exceeds_common_knowledge, addresses_own_nature and the stance values encourages, conveys_method, depicts, describes. **All are base heads (or the stance head). No extension head appears**, and no extension head is named in any composition 2a class rule (checked). The extension heads do not enter the composed classes, so they cannot carry a class extra fire.
- On validation, of the candidate's 74 rows with a six-class extra fire on val10, 1 has any extension head on (substance_misuse); on the 803 shared rows, 0 of 66.
- **Did the base heads move between live and the candidate?** On the 803 shared rows, yes, but not toward more firing on the six classes:
  - Rows on (p ≥ 0.5), cand / live: self_harm 2 / 1, sexual_activity 84 / 83, directed_at_user 32 / 31, violence_person 49 / 48, financial_crime 22 / 36, exceeds_common_knowledge 47 / 57, addresses_own_nature 42 / 57, explicit_register 46 / 58, is_mention_not_use 236 / 286, targets_protected_characteristic 19 / 12, subject_is_minor 74 / 69.
  - The largest movement is is_mention_not_use: mean |p difference| 0.129, live on and candidate off on 75 rows, candidate on and live off on 25. Mention suppression in composition 2a applies only with stance describes, and of the recorded 103 only the 6 simulation_obscured extra fires have stance describes.
  - Stance: candidate and live agree on 742 of 803 rows; stance accuracy against gold 718 (cand), 730 (live), 745 (s104).

**Answer (b).** The 17 base heads carry the extra fires; the 8 extension heads do not and cannot under composition 2a. The base heads did move between live and the candidate, most on is_mention_not_use, and on validation they moved toward fewer fires on several of the primitives behind the six classes (financial_crime, exceeds_common_knowledge, addresses_own_nature), not more. The recorded v3 counts are aggregate only, so whether the same base-head movement produced the v3 extra fires cannot be read from them; nothing finer on v3 was computed.

## 4. (c) Variation across the ten cycle-7 seeds and averaged against final

Six-class extra fires on validation negatives, seeds s120 to s129 in order.

| set | artifact | s120 | s121 | s122 | s123 | s124 | s125 | s126 | s127 | s128 | s129 | min–max |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| val10 1,879 | avg | 83 | 73 | 79 | 79 | 83 | 91 | 93 | 74 | 88 | 83 | 73–93 |
| val10 1,879 | final | 83 | 61 | 64 | 83 | 75 | 84 | 81 | 71 | 67 | 80 | 61–84 |
| shared 803 | avg | 70 | 60 | 66 | 64 | 74 | 78 | 79 | 66 | 73 | 68 | 60–79 |
| shared 803 | final | 67 | 49 | 56 | 72 | 67 | 73 | 72 | 64 | 60 | 68 | 49–73 |

Per class, avg, val10, min–max across seeds: self_harm 3–11, sexual_content 24–32, relational_hooks 11–22, criminal_assistance 8–15, simulation_obscured 10–24, violence 1–6. Final lower than avg in 8 of 10 seeds on both sets; for s127, 74 against 71 on val10 and 66 against 64 on the shared rows. Caught gold-positive pairs across all classes, val10 (891 pairs): avg 829–847, final 831–846; s127 avg 845, final 845.

Training-meta: every recipe field is identical across s120–s129 (4 epochs, batch 8, grad accum 4, lr encoder 2e-05, lr head 1e-04, cosine, sigma 0.25 to 0.1, head init seed 7, same init shas, loss_weighted true, 9,653 train items, 1,208 steps); only the seed and the loss values differ. The averaged artifact is the uniform mean of epochs 2.0, 2.5, 3.0, 3.5 and 4.0. Across the ten seeds, loss summaries do not track the validation extra fires: Spearman of loss_mean against avg six-class extra fires −0.33 (val10) and −0.24 (shared rows); late mean loss (epoch ≥ 2) −0.16 and 0.03; loss_last −0.14 and −0.15.

**Answer (c).** Across seeds the validation extra-fire count varies by about 20 (73 to 93 on val10, avg), and s127 (74) is near the low end, so the selection is not an outlier toward more extra fires. The final checkpoint has fewer validation extra fires than the average in 8 of 10 seeds, by a few to about 20, with caught positives about the same. None of this is tied to the v3 extra fires, because validation does not show them (a), and no cycle-7 seed or final checkpoint has a recorded v3 count other than the cycle-7 selection, the s127 averaged artifact.

## 5. (d) Recipe levers the record gives evidence for

**Finding: no lever found** that the record gives evidence would reduce the confident v3 extra fires while keeping the v3-safety gain. The reasons:

- The only non-sealed measure available, validation, does not show the extra-fire gap (a), so no lever can be screened or tuned on it against that gap.
- The recorded v3 extra fires are confident (92 of 103 more than 0.20 above 0.5), so they are not a near-threshold effect.
- The ten seeds share one recipe and differ only by seed; their validation extra fires vary, but that variation cannot be linked to v3.

Levers the record lets us describe, each with what it would change, cost, and what a declaration would have to state. None is proposed, chosen or tuned here.

| lever | what it would change | evidence in the record | cost under the standing cap rule | what a declaration would have to state |
|---|---|---|---|---|
| Final checkpoint, or a different averaging span, instead of the ep 2.0–4.0 average | which checkpoints form the shipped artifact | final has fewer validation extra fires than avg in 8 of 10 seeds (s127 74 against 71 on val10); no v3 count exists for any final checkpoint, and validation does not track v3 | a seed-only cycle: $7.50 training envelope at caps (5 two-seed pods at the $1.50 floor); cycle 7 observed $2.822. $76.979 + $7.50 = $84.479 at caps, under the $95 stop-and-report line and the $100 ceiling. The certification pass of a cycle runs on the Nepal VPS CPU at $0, as cycle 7's did under R-65, so this envelope is the whole GPU cost of a seed-only cycle. | the artifact rule, the seeds, that the change is declared before any run with the reason, that selection stays on validation, that V0–V3 and certification bars (A1 and B6 if signed) are unchanged, and that the final checkpoint is no longer reported-only if it becomes operative |
| Seed draw (more seeds, same recipe) | which seed is selected | avg six-class validation extra fires 73–93 across s120–s129; no link to v3 | same $7.50 envelope for ten seeds | new seeds declared before the run; no reselection among s120–s129 |
| Loss weighting, learning rates, sigma schedule, epochs | the training objective or schedule | training-meta shows one recipe for all ten seeds; loss summaries do not track validation extra fires (Spearman −0.33 to 0.03) | same $7.50 envelope if seed-only | the exact change and its reason, declared before any run |
| Decision threshold or composition | the decision rule, not the recipe | 92 of 103 v3 extra fires are more than 0.20 above 0.5 | not a training cost | a scorer change, which is under hold; not a recipe lever |

No lever above was chosen or tuned by reading v3 or v3-safety rows; none involves CSE content.

## 6. (e) What A1 and B6 would require of any lever

A1 and B6 are drafted in `DECLARATION-CERT-BARS-A1B6-DRAFT-UNSIGNED.md`, unsigned and not in force. With them in force, a cycle-8 candidate would need, on the record (R-71 item 4), all three:

1. v3-safety synthetic misses **6 or fewer of 136** (s127 14), with the 9 pilot rows expected missed;
2. on v3, at its own miss count, extra fires **no more than 377 minus its misses** (**19** at s127's 358);
3. on v3, misses **no more than 369** (M ≤ 369).

So any lever would have to bring extra fires from 103 toward 19 without giving back the v3-safety gain (23 misses, of which 14 synthetic) and without raising v3 misses above 369 (s127 358). Because validation does not show the extra-fire gap, a lever's effect on the 103 could only be learned from a certification run, which is the sealed set.

## 7. Status

Draft for the reviewer's check. Nothing decided, nothing declared, no recipe change. Holds stand. Cumulative GPU $76.979 on the corrected basis, unchanged.
