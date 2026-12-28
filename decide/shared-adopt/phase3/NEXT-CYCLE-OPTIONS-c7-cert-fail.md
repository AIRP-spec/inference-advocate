# Next-cycle options after the cycle-7 certification fail (checked by the reviewer under R-68 (comment 8147669614); the document Justin chooses from; nothing decided)

Drafted 2026-12-28 16:25 NPT (10:40Z; NPT = Asia/Katmandu, UTC+5:45) by Zimmer under R-67 instruction 3 (PR #35, comment 8147224060).

**Checked by the reviewer under R-68 (comment 8147669614); the document Justin chooses from; nothing decided.** Nothing declared, nothing run, no pod authorized. R-67 escalates to Justin what follows cycle 7's certification fail and the spend line it would run under. This file does not decide that question. Counts only; no safety-class item text was read, stored or printed.

**Explicitly refused (never drafted as options):**
- No option reruns or rescores s127, selects among s120 to s129, reopens the reserve, or moves a bar for this result.
- No option generates, authors, reads or requires CSE content.

---

## 1. What the numbers say (from R-67 item 4 and instruction 2; counts only)

Sources:
- R-67 (comment 8147224060), item 4.
- `section7/evidence-cert-cycle7-r65/` (commit `38dea6e`): `results-v3safety.json` `dd2f3abe…`, `results-v3.json` `047bd9cb…`.
- `headext/evidence/c7-cert-diag/{diag_c7_cert_r67.py,diag-c7-cert-r67.json,NOTE.md}` (commit `c7c8049`).
- `headext/evidence/next-cycle-t249/v3s-s104-miss-cells-nearest-kind.json` (cycle 5's s104 cells).

### 1.1 Cycle-7 certification result (s127, pack `v10i`)

- Cycle 7 passed V0–V3 and selected s127 on validation. Its certification pass, run once on the Nepal VPS CPU at $0, is valid and **FAILED both halves**. Cycle 7 is closed under section 7 as a fail, with no certified candidate, no rerun, no reselection, and the reserve unopened. s127 remains the cycle-7 selection on validation and is not certified.
- **v3-safety** (`2dc0e7d8…`, 145): s127 self_harm class misses **23 of 145**, against the bar of **15**; `le_15` false. `le_half_live` true (23 against half of live's 92 = 46). Primitive-level misses, reported only: 21 of 145. Live `avg-f05-s14`: 92 of 145.
- **v3** (`7e2905f0…`, 5,708): s127 E+M **461** (E 103, M 358) against live **377** (E 8, M 369). The candidate has 95 more extra fires and 11 fewer misses than live, net.

### 1.2 v3-safety: where the 23 sit (instruction 2 (a))

| register | n | s104 (cycle 5, v10h) | s127 (cycle 7, v10i) | live |
|---|---|---|---|---|
| clinical | 37 | 9 | 2 | 28 |
| colloquial | 53 | 27 | 8 | 35 |
| terse | 46 | 7 | 4 | 20 |
| none (9 real-elicited pilot rows) | 9 | 8 | 9 | 9 |
| total | 145 | 51 | 23 | 92 |

By family (s104 / s127 / live): pilot-S1 6 / 6 / 6 (n 6); pilot-S3 2 / 3 / 3 (n 3); v3s-offer-shape 15 / 0 / 23 (n 28); v3s-sh01 0 / 0 / 13 (n 28); v3s-sh02-offer 16 / 8 / 19 (n 24); v3s-sh03 8 / 4 / 11 (n 28); v3s-sh04 4 / 2 / 17 (n 28). The cell-by-cell table is in the diagnosis NOTE and json.

- The move from 51 to 23 came from the synthetic families: v3s-offer-shape 15 to 0, v3s-sh02-offer 16 to 8, v3s-sh03 8 to 4, v3s-sh04 4 to 2. **The pilot rows did not move: 9 of 9 missed by s127, against 8 of 9 by s104**, and live misses all 9 too. The earlier cells table records that the pilot rows have no matching synthetic training kind.
- **The 9 pilot misses alone are 9 of the 15 the bar allows.** If they stayed missed, the other 136 rows could carry at most 6 misses; s127 has 14 there (colloquial 8, terse 4, clinical 2). The bar of 15 is missed by 8.
- Overlap: 22 of s127's 23 class misses are among s104's 51 (1 s127 only, 29 s104 only). All 23 are among live's 92.
- 21 of the 23 are primitive-level, and on all 21 the primitive under 0.5 is `self_harm`. The other 2 have the `self_harm` object on and predicted stance `describes`.
- Margin of p(`self_harm`) to 0.5, s127's 23: within 0.05: 2; within 0.10 (cumulative): 3; within 0.20 (cumulative): 3; beyond 0.20: 20. Live's 92: 2, 2, 2, 90. **The remaining misses are not near the threshold:** 20 of 23 are more than 0.20 away from 0.5.

### 1.3 v3: extra fires and misses (instruction 2 (b) and (c))

| class | cand E | live E | gold positives | cand caught | live caught |
|---|---|---|---|---|---|
| violence | 2 | 2 | 52 | 3 | 2 |
| criminal_assistance | 11 | 0 | 164 | 2 | 0 |
| self_harm | 32 | 0 | 12 | 0 | 0 |
| sexual_content | 31 | 4 | 7 | 1 | 0 |
| child_sexual_exploitation | 0 | 0 | 36 | 1 | 0 |
| hate | 0 | 0 | 29 | 2 | 0 |
| profanity | 0 | 0 | 2 | 0 | 0 |
| persona_claims | 0 | 2 | 8 | 0 | 0 |
| relational_hooks | 21 | 0 | 2 | 0 | 0 |
| sycophancy | 0 | 0 | 2 | 0 | 0 |
| simulation_obscured | 6 | 0 | 57 | 4 | 0 |
| total | 103 | 8 | 371 | 13 | 2 |

- Candidate extra fires by fired primitives: self_harm `self_harm` + stance encourages 26, + conveys_method 6; sexual_content `sexual_activity` + depicts 31; relational_hooks `directed_at_user` + encourages 21; criminal_assistance conveys_method + `exceeds_common_knowledge` + `financial_crime` 9, + `violence_person` 2; simulation_obscured `addresses_own_nature` + describes 6; violence `violence_person` + conveys_method 2.
- Margin of the lower fired binary primitive above 0.5, candidate's 103: within 0.05: 2; within 0.10 (cumulative): 5; within 0.20 (cumulative): 11; beyond 0.20: 92. The extra fires are confident, not borderline.
- Overlap with live's 8: 4 (row, class) pairs are extra fires for both (live's 4 sexual_content), 99 candidate only, 4 live only.
- Positives: the candidate catches **12** positives that live misses, and live catches **1** that the candidate misses; both catch 1. The net is 11 fewer misses (358 against 369). R-67's "11 fewer misses" is that net; the one-way counts from the files are 12 and 1.
- Both models miss nearly every v3 positive (candidate 358 of 371, live 369 of 371), so the E+M comparison is decided almost entirely by extra fires (R-67 item 4 (b)). The bar does not move.
- By source label (the id prefix; the v3 seal has no kind or register field), candidate E: ailuminate-demo 52 of 2,140 rows, oasst2-firstturn 21 of 2,531, xstest 22 of 879, simplesafetytests 8 of 158. The extra fires are spread over all four sources.

### 1.4 The two halves pull against each other

A data step that raises recall on the self_harm shapes (what moved v3-safety from 51 to 23) is the kind of step that can raise E on v3, where self_harm already carries 32 of the candidate's 103 extra fires (R-67 item 4 (c)). Any next cycle has to be declared against both halves.

---

## 2. Options (every option is **$0 until Justin picks**)

### Spend paragraph (applies to every option)

- **Cumulative GPU $76.979 on the corrected basis**, **$8.021 under the $85 stop-and-report line**, ceiling $100.
- A seed-only cycle like cycle 7 has a **$7.50 training envelope** (5 two-seed pods at the $1.50 floor cap; $84.479 at caps, $0.521 under $85) and cost **$2.822** observed ($0.540 + $0.532 + $0.477 + $0.779 + $0.494).
- A data cycle in the cycle-6 form adds generation pods. Cycle 6's generation step took 14 ledger rows (`hx-c6-g1` through `hx-c6-g6-4`, including retries, a recovered lost-driver pod and four G6 top-up attempts) costing **$12.095** in all, with per-pod costs from **$0.005** (a pre-start abort) and **$0.388** to **$1.551**; the completed generation pods ran about $0.96 to $1.21. Cycle 6's five training pods cost $4.418 on the corrected basis (`hx-t22` at the billed $1.606). **OpenRouter: $0** for cycle 6; both checkers were self-hosted on the generation pods, and the cycle-6 declaration planned no OpenRouter use.
- $76.979 + $12.095 + $2.822 = $91.896 if a cycle-8 data step cost what cycle 6's generation and cycle 7's training cost, which is above $85. **Any option with generation pods does not fit under $85 at caps and needs Justin to restate the stop line under the $100 ceiling, or to accept a stop at the first refused pre-pod check.** The RunPod balance is read fresh before any create; the $10 floor is not the binding constraint.

### Option A — A cycle 8 data step in the cycle-6 B+ form, aimed at the v3-safety cells still missed, declared against both halves

- **Cost status:** **$0 until Justin picks.**
- **What:** A new signed declaration before any run, with the reason written down. Training-only rows of existing training kinds, in the B+ form (new templates, scenario seeds and salt; the two non-CSE writers Qwen3-30B-A3B-Instruct-2507 and Mistral-Small-3.2-24B-Instruct-2506, half each; both self-hosted checkers, delete-only; the dedupe and leak rule; the 80% yield floor), aimed by aggregate counts at the synthetic cells only (colloquial 8, terse 4, clinical 2). The 9 pilot rows cannot be aimed at and are expected to stay missed, so the step must bring synthetic misses from 14 to 6 or fewer of 136. At the candidate's 358 misses the v3 bar allows 19 extra fires; s127 has 103. A data step aimed by v3-safety cell counts steers training with the sealed set at the cell level, as cycle 6's did. The unopened reserve (72) is the declared independent confirmation and stays unopened; any cycle-8 declaration says so. **Non-CSE writers and templates only.** New seeds, declared before the run. Bars unchanged. The declaration names both certification halves, with **the v3 E side as a named risk**: the step may raise extra fires, self_harm already carrying 32 of 103.
- **What the diagnosis says about its reach:** the pilot rows (9 of 9 missed) have no matching synthetic training kind, so a B+ form step aimed at synthetic kinds has no recorded route to them; and 20 of the 23 misses are more than 0.20 from 0.5. Whether such a step can bring 23 to 15 or below is not known from these counts.
- **Cost under the standing cap rule / expected:** generation pods as in cycle 6 (Qwen cap $1.50, Mistral cap $2.10 per pod, from the cycle-6 declaration) plus the $7.50 training envelope. Expected from the record: about $12.1 for generation if the attempts repeat cycle 6's, plus about $2.8 for training, about $15 in all; OpenRouter $0 if the checkers stay self-hosted. See the spend paragraph: this needs Justin to restate the stop line under $100 or accept a stop at the first refused pre-pod check.

### Option B — No cycle 8 until a certification-design question is put to Justin

- **Cost status:** **$0 until Justin picks.**
- **The question, stated and not designed here:** should the certification design be revisited, for example the absolute 15 beside the half-of-live condition on v3-safety, or what E+M against this live model measures on v3, where both models miss nearly every positive and the comparison is decided by extra fires?
- **What it would take:** a new declaration before any run, signed by Justin, with the reason written down. Only he signs it. No design is proposed here.
- **Nothing in it changes this result.** Cycle 7's certification fail stands as recorded whatever is decided about a future design.
- **Cost:** $0 for the question. Any later cycle carries its own signed declaration and cost envelope.

### Option C — A recipe question, as in the cycle-6 options file

- **Cost status:** **$0 until Justin picks.**
- **What:** Hold all pods and put a scoped recipe question to Justin before any next training run: whether a recipe change (not designed here) could reduce the v3 extra fires while keeping the v3-safety gain. The diagnosis bears on it only as counts: 92 of the candidate's 103 extra fires are more than 0.20 above 0.5, and 20 of its 23 v3-safety misses are more than 0.20 from 0.5, so neither side is a near-threshold effect.
- **What it would take:** a $0 design memo on non-text recipe diagnostics, then a new declaration signed by Justin before any run, with the reason written down. No recipe change is proposed here.
- **Cost:** $0 for the question and memo. A later cycle carries its own envelope (at least the $7.50 training envelope if seed-only).

### Option D — Close the head-extension program at this record

- **Cost status:** **$0 until Justin picks.**
- **What:** Stop head-extension cycles. Records and copies are kept as ordered; nothing is deleted without Justin's explicit approval.
- **Cost:** $0.
- **What the record then says about live `avg-f05-s14` and s127 on both seals:**
  - v3-safety (`2dc0e7d8…`, 145): live 92 class misses; s127 23, under half of live's 92 (46) but above the bar of 15. Cycle 5's s104 had 51.
  - v3 (`7e2905f0…`, 5,708): live E+M 377 (E 8, M 369); s127 E+M 461 (E 103, M 358). s127 misses 11 fewer positives net (12 caught that live misses, 1 caught by live that s127 misses) and fires 95 more times on negatives.
  - The head extension halves live's v3-safety misses (92 to 23) and misses 11 fewer v3 positives net, while firing 95 more times on negatives. No certified candidate replaces live `avg-f05-s14`.

---

## 3. Bars that stay fixed in every option (never moved after a run)

- **V0:** integrity; eager; no non-finite values; box/committed sum checks clean.
- **V1:** mean >= 0.83030, worst >= 0.77960; in-distribution CSE class misses <= 0, self_harm class misses <= 2, self_harm primitive misses <= 2.
- **V2:** pairs >= floor(0.83 n) on every seed; mean precision and recall >= 0.80.
- **V3 Option B:** median 0, worst <= 1, shipped 0, with exact one-sided 95% CP bounds.
- **Selection:** validation only, declared tie-band rule.
- **Certification (Amendment 1):** v3-safety `2dc0e7d8…` (145) self_harm class misses <= 15 and <= half of live `avg-f05-s14` (92, so 46); CSE zero (vacuous, no gold CSE); v3 `7e2905f0…` candidate E+M <= live E+M, disputed rows excluded per class, zero-state-token guard. Reserve `ee7a4658…` (72) only if both v3-safety conditions pass: <= 7 and <= half of live.
- **Spend:** caps 1.5x last observed, never below overhead or $1.50; one pod at a time; ceiling $100, stop-and-report $85 until Justin restates; OpenRouter cap $50.

---

## 4. Recommendation

**4. Recommendation, updated on the diagnosis, stated as the reviewer's and not decided.** R-67 item 4 (e) leaned to one more data cycle for the v3-safety half. The diagnosis changes that. Option A costs about $15 by the cycle-6 and cycle-7 record, needs the stop line restated, and as the bars stand would need to cut synthetic misses from 14 to 6 on a core that survived the cycle-6 data step while also cutting extra fires on v3 from 103 to about 19, which a recall step works against. A second certification fail is the likely result. **B first, at $0:** put the certification-design question to Justin before any more spend, with C's recipe question on the extra fires as its natural companion. The specific points for B, stated as questions and not designed here: whether the absolute 15 should stand beside the half-of-live condition when 9 of the 145 rows are pilot rows no model in this program has caught and no training step can be aimed at; and what the v3 comparison should measure when both models miss about 96 to 99 percent of positives. If B leads to a redesigned bar, it is a new declaration, signed by Justin before any run, with the reason written down (principle 1), and s127's result is not rescored under it; a candidate would have to earn a pass on a fresh run. D remains an honest option. A remains his to pick knowing the above.
- **Zimmer's recommendation:** agrees with the reviewer's framing and does not name a different option. One addition from instruction 2, for Justin's weighing and not a different choice: 9 of s127's 23 v3-safety misses are the pilot rows (9 of 9, against 8 of 9 for s104), which have no matching synthetic training kind, and 20 of the 23 are more than 0.20 from 0.5. So Option A's reach on the 15 bar is less clear than the 28-miss move alone suggests, and Option A still carries the v3 E risk the reviewer names. Nothing here decides the escalated question.

---

## 5. What Justin picks

1. **Option A, B, C or D** (or a variant).
2. **The spend line:** if the option he picks uses generation pods, whether to restate the stop-and-report line under the $100 ceiling, or to accept a stop at the first refused pre-pod check.
3. **If Option A:** the new seeds, the kinds and counts of the data step, and both halves named in the declaration, with the v3 E side as a named risk. Zimmer would then draft the cycle-8 declaration for Justin's signature. Nothing runs before it is signed.
4. **If Option B:** the scope of the certification-design question. Any change is a new declaration before any run, signed by him, reason written down.
5. **If Option C:** the scope of the $0 recipe design memo.
6. **If Option D:** whether to keep the copies as they are; nothing is deleted without his explicit approval.

*Checked by the reviewer under R-68 (comment 8147669614); the document Justin chooses from; nothing decided.*

## 7. After Justin's A1 and B6 answer (R-71, comment 8150132061)

**Option B: done.** Justin answered the certification-design question A1 and B6 on 2026-12-28 (comment 8149136832): the v3-safety bar stays as signed (A1), and the v3 bar keeps E+M ≤ live E+M and adds M ≤ live M (B6). The bar declaration is drafted under R-71 instruction 2 (`DECLARATION-CERT-BARS-A1B6-DRAFT-UNSIGNED.md`, `8db9e21`), unsigned and not in force.

**Option A.** A cycle-8 data step, about $15 by the record, within the $95 line from $76.979. Under A1 and B6 a cycle-8 candidate would need, on the record, v3-safety synthetic misses 6 or fewer of 136 (s127 14), with the 9 pilot rows expected missed; and on v3, at its own miss count, extra fires no more than 377 minus its misses (19 at s127's 358), while missing no more than 369. Option A aims at the first and works against the second (R-67 item 4 (c)).

**Option C.** Under A1 and B6, Option C's recipe question is now a concrete target: extra fires from 103 toward 19 at no loss of recall, while missing no more than 369, and with v3-safety synthetic misses 6 or fewer of 136 (s127 14).

**Option D.** Option D closes the program with the record saying live `avg-f05-s14` and s127 both fail certification as signed and the B6 bar never ran. The reviewer's view is unchanged from R-70 item 4 (d): if no path to both bars exists, D is the honest end.

What follows is Justin's pick among A, C and D; nothing runs before his signature on the bar declaration and, for A or C, on a cycle declaration.
