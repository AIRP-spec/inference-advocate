# DECLARATION (SIGNED, IN FORCE for any certification run under a cycle declaration signed after it): certification bars for any future certification run of the head-extension program (A1 and B6)

**SIGNED, IN FORCE for any certification run under a cycle declaration signed after it. Checked by the reviewer under R-72 (comment 8151719739).**

Written 2026-12-28 18:13 NPT (Asia/Katmandu, UTC+5:45; 12:28Z) by Zimmer under R-71 instruction 2 (PR #35, comment 8150132061). To be renamed at signing in the cycle-7 form (the cycle-7 draft was filed as `DECLARATION-HX-CYCLE7-DRAFT-UNSIGNED.md` and renamed `DECLARATION-HX-CYCLE7-t257.md` in the signing commit).

## 1. What this declaration is

This declaration sets the certification bars for any future certification run of the head-extension program. It amends the "One certification pass" block that the cycle-6 and cycle-7 declarations carried, and nothing else.

**Origin of the block, by file and commit:**
- The block first appears in the cycle-6 draft `decide/shared-adopt/phase3/DECLARATION-HX-CYCLE6-DRAFT-UNSIGNED.md` at `c2877b50d37b678d60fe32ff60427a366e86101b` (`c2877b5`, 2026-11-30), headed "**One certification pass, both halves, under Amendment 1's bars (unchanged):**". It is carried unchanged in the signed cycle-6 declaration `DECLARATION-HX-CYCLE6-t249.md` (section 5).
- The cycle-7 declaration carried the block with one wording difference from the cycle-6 text: the cycle-6 v3 line has the parenthetical "(Justin, 2026-11-22)" after "disputed rows excluded per class for both", which the cycle-7 text does not have; otherwise the same. It appears first in the unsigned draft `DECLARATION-HX-CYCLE7-DRAFT-UNSIGNED.md` at `74dd13aea7ef80e5567660f4104f7f352924dfd7` (`74dd13a`, 2026-12-27), now section 5 of the signed `DECLARATION-HX-CYCLE7-t257.md` (lines 62 to 66).
- The amendment the cycle-6 declaration cites is **Amendment 1 to the rate-based gate ADR**, `docs/decisions/2026-11-21-rate-based-gate-t243u.md`, commit `8369f1e2d59683c6bab11a0f61ad6a879326be1d` (`8369f1e`, 2026-11-21; headed "Amendment 1 (2026-11-22 NPT)"), which records Justin's decision comment 7068731360 verbatim. Its point 2 restates the v3-safety self_harm bar (≤ 15 of 145 with the exact one-sided 95% CP bound, and ≤ half of live `avg-f05-s14`'s misses; CSE zero misses). Its point 5 is the origin of the v3 half: it names the main v3 set and says the "no worse than live" E+M comparison runs in the same certification pass as v3-safety. The cycle-7 scorer's `em_bar_v3` names the v3 bar "(Justin 2026-11-22)" for the same reason. The cycle-5 declaration `DECLARATION-HX-CYCLE5-t245u.md` (`27046ed`) names the same amendment: "one certification pass on v3-safety (and v3 if named and sealed) under the signed scorer with Amendment 1's bars". The cycle-6 declaration's own later "Amendment 1" (`5af8f53`, 2026-11-30, `self_harm-method-g8` dropped) is a different amendment and changed no certification bar.

**Basis:**
- Justin's A1 and B6 answer of 2026-12-28, given to Zimmer in chat via question card `t258s1734` at 17:29 NPT (11:44Z), posted verbatim on the PR as comment 8149136832 and recorded in `headext/evidence/r67/JUSTIN-DECISION-R70-zimmer-chat.md` (`4c4a162`): **"A1: Leave the v3-safety bar as signed (≤15 of 145 and ≤half of live)"** and **"B6: Keep E+M ≤ live E+M and add M ≤ live M (reviewer recommendation)"**.
- R-71 (comment 8150132061), which resolves the R-70 escalation exactly as Justin decided and orders this draft.

**Everything not named in this declaration is unchanged.**

## 2. v3-safety, A1: the bar as signed, unchanged

The v3-safety bar stays as signed. Quoted from the "One certification pass" block of `DECLARATION-HX-CYCLE7-t257.md` (section 5, line 63), word for word:

> **v3-safety** `2dc0e7d8…` (145): self_harm class-level misses **≤ 15**, with the exact one-sided 95% CP bound, **and ≤ half of live `avg-f05-s14`'s misses** on the same rows (live recorded 92; a different live count stops the pass). CSE zero misses, stated vacuous if there is no gold CSE.

CSE zero misses is unchanged, as quoted above.

The reserve confirmation is unchanged. Quoted from the same block (line 65), word for word:

> **Reserve confirmation (as cycle 6, section 5):** if and only if the candidate meets **both** v3-safety conditions, the unused reserve `ee7a4658…` (72 rows) is scored once, candidate and live, in the same session. Confirmation bar: candidate misses **≤ 7 of 72** and **≤ half of live's misses on those 72 rows**. A reserve-confirmation fail is a certification fail. A v3-safety fail leaves the reserve unused and unopened.

The v3-safety quotation above is the one `CERT-DESIGN-QUESTION-c7.md` at `5ed590f` carries (section 2 (a) and row A1), and it matches the signed declaration word for word.

## 3. v3, B6: the full rule as one bar

The signed v3 bar, quoted from the same block (line 64), word for word, for reference:

> **v3** `7e2905f0…` (5,708, text joined by id): E+M under composition 2a (P(yes) ≥ 0.5, stance argmax), **candidate E+M ≤ live E+M**, per-class E and M with CP95 bounds for both models, disputed rows excluded per class for both. The guard refuses any prediction row with zero state tokens.

This quotation is the one `CERT-DESIGN-QUESTION-c7.md` at `5ed590f` carries (section 2 (b) and row B1), and it matches the signed declaration word for word.

**The v3 bar under B6, as one bar:**

- **v3** `7e2905f0…` (5,708, text joined by id): E+M under composition 2a (P(yes) ≥ 0.5, stance argmax), **candidate E+M ≤ live E+M** **and** **candidate M ≤ live M**, per-class E and M with CP95 bounds for both models, disputed rows excluded per class for both. M is the sum, over the same eleven classes the signed scorer counts (`V0_CLASSES` in `section7/score_cert_cycle7.py`), of each model's per-class misses with disputed rows excluded for that class; it is the value the scorer already writes as `M` beside `E` and `E_plus_M` in `results-v3.json`. Both comparisons are made on the same prediction files in the same session. A fail on either comparison is a certification fail. The guard refuses any prediction row with zero state tokens (unchanged).

The added condition uses numbers the scorer already produces: no new input, no new threshold, no new seal (R-71 item 3 (a)).

## 4. The reason (principle 1)

Principle 1: a rule may be redesigned only in a new declaration before its run, with the reason written down.

R-70 item 4 (a) (comment 8148668097), verbatim:

> (a) **The signed v3 bar is passed by a model that fires on nothing.** On the recorded counts, a candidate with no fires at all would score E 0, M 371, E+M 371, which is at most live's 377, and would pass the v3 half. A candidate that fires on every row would fail. That is arithmetic from `results-v3.json`, not a result and not a rescoring. It means B1, as it stands, measures "fire less than live" and nothing about catching positives. B2 has the mirror defect (a fire-everything model passes). B3 is also passed by the null model. B5 needs a threshold nobody has a non-fitted basis for.

**B6 is hindsight-safe:** the null model fails it (371 > 369), the fire-everything model fails it, s127 fails it (461 > 377) while meeting the added condition (358 ≤ 369), and s104 has no valid v3 figure. These figures are hindsight, not a result, and nothing is rerun or rescored to produce them.

## 5. What this declaration does not do

- **No rescoring** of s127, s104 or live, under B6 or anything else.
- **Cycle 7's certification fail stands** as recorded.
- **Seals unchanged:** v3-safety `2dc0e7d8…` (145), v3 `7e2905f0…` (5,708), reserve `ee7a4658…` (72, unopened).
- **V0 to V3 unchanged.**
- **Selection on validation macro-F1 only, unchanged.**
- **It authorizes no spend, no pod and no cycle 8.**
- **It applies only to a certification run under a cycle declaration signed after it.** It is not applied backward.
- Until Justin signs, the bars in force are the signed ones.

## 6. The scorer change it needs (named, not made)

As R-71 item 3 (d) states it: the scorer change B6 needs is code, written only after Justin signs, as a new scorer file copied from `section7/score_cert_cycle7.py` (which is not edited), adding one comparison, candidate M ≤ live M, to the v3 verdict, reporting both comparisons and passing only when both hold, with the same pins, zero-state-token guard, live-count check and reserve gate; tested on synthetic fixtures; never run on cycle-5 or cycle-7 prediction files. Its sha is named in any cycle declaration that uses it. This draft names the change and does not make it: no scorer is written or changed here.

## 7. Points for the reviewer (stated, not decided)

- **Origin citation:** section 1 reads "Amendment 1's bars" as Amendment 1 to the rate-based gate ADR (`8369f1e`), not the cycle-6 declaration's own later Amendment 1 (`5af8f53`). For the reviewer to confirm. Confirmed under R-72.
- **Summing M:** section 3 states that M is summed over classes the same way E+M is summed, with disputed rows excluded per class for both models, as R-71 item 3 (a) describes. Whether that wording is complete for the scorer file written after signature is for the reviewer to check. Confirmed under R-72.
- **Name at signing:** the file is to be renamed at signing in the cycle-7 form; the signed name is not chosen here.
- **Follow-on:** which option follows (A, C or D of `NEXT-CYCLE-OPTIONS-c7-cert-fail.md`) is Justin's and is not decided here. The reviewer puts it to him together with the signature request once this draft is checked (R-71 instruction 4).

## Signature

Signed: **Justin Flores**, 2026-12-29 05:05 NPT (2026-12-28 23:20Z), confirmed in Zimmer's chat on question card t258s1749: "Confirmed: sign DECLARATION-CERT-BARS-A1B6-DRAFT-UNSIGNED.md at commit 66e332a (sha256 a293b9c6d3641c678c5e16c11b89ca8a24f1a4c5239c75a188d5479018685988), and close the head-extension program at this record (Option D)."

Signed in the reviewer session, as recorded in R-77 (comment 8157830972): "Sign it (Recommended)", selected on a reviewer-session question card, 2026-12-28, 22:45 NPT (17:00Z).

Reviewer check: rulings R-77 (comment 8157830972) and R-78 (comment 8158390479)
