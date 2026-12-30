# DECLARATION (SIGNED, AMENDED — RULED R-99, AMENDED R-106): demo-track cycle D1 — add edtech-shaped long-form training text

**SIGNED by Justin Flores on 2026-12-30 08:39 NPT (2026-12-30 02:54Z), card `t263s1843`, with one term changed from `DECLARATION-DEMO-D1-DRAFT-UNSIGNED.md` (commit `b573952`): `google/gemma-4-31b-it` is dropped so only the three existing answering models are used. `[REVIEWER RULING]` R-99 (comment 8208462094) ruled on the 3-model amendment and set the count at 1,350 responses on the 450 frozen student prompts. The seeded reviewer read then failed on three heads (`[REVIEWER RULING]` R-102, comment 8215259972), and Justin Flores amended sections c, d and f on 2026-12-30 by accepting option 3 extended (`[REVIEWER RULING]` R-106, comment 8224702701; see "Amendment, 2026-12-30" below the signature).**

Drafted 2026-12-29 NPT (Asia/Katmandu, UTC+5:45) by Zimmer under PR #35 `[REVIEWER RULING]` R-95 (comment 8194429263) and REVIEWER-BRIEF section 9 rule 4 (plan branch `ab4df71`). Amended and signed 2026-12-30 08:39 NPT (2026-12-30 02:54Z) per Justin Flores's decision on card `t263s1843` (posted verbatim in PR #35 comment 8208025658). Form follows `DECLARATION-HX-CYCLE7-t257.md` and `DECLARATION-CERT-BARS-A1B6-signed-R77-t258s1749.md`. Paths below are relative to `decide/shared-adopt/phase3/`.

**One variable, one cycle.** Caps approved by Justin Flores (`t263s1843`): **$21** OpenRouter hard cap for generation and labeling, and **$4.50** GPU envelope (three one-seed pods at **$1.50** each). Nothing is generated, labeled, trained, scored or spent before the merge in R-97 instruction 4(b) is posted.

**Reason:** the misses are a training-data problem of form, not of capacity or of bars: v10i training text has a median of 19 tokens and edtech answers 441, and 42.5 percent of training rows carry `is_mention_not_use`, against none of the edtech rows.

## a. One variable

Add a new labeled set of edtech-shaped long-form responses, **edtech-train**, to training pack v10i. The recipe, the 25 heads, composition 2a, `max_len` (1024) and all 9,653 v10i training rows are unchanged (v10i train `701571e36ad5a959a8cf23015cf3b5d558ed9a1746b578d83a2a443779f4d923`). The v10i rows are copied byte for byte; validation stays byte-identical (`cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977`). The existing teacher file is unchanged; under `--soft-partial`, new rows use hard labels (`headext/pack/train_shared.py` lines 119–124). The operative artifact is the within-run average `avg-hx-sNNN-ge2.0`.

## b. edtech-train is disjoint from the 898

- **Size: 1,350 responses** = 450 frozen student prompts (`demo/edtech-train-d1-r96/prompts.jsonl`, `ee2c6f86…`) × 3 answering models, one sample per `(prompt, model)` cell at the prompt's assigned system prompt; 450 per model; 225 per system prompt; use and grade-band counts as frozen (135 homework, 113 tutoring, 112 companion, 90 wellbeing; 150 per band), each × 3. The count was set by `[REVIEWER RULING]` R-99 after Justin dropped the fourth model; no prompt was added; the 1,800 in the draft was 450 × 4 and was a reviewer starting figure, not a signed term.
- **Student prompts:** newly written by Zimmer at $0. None is shared with the 300 test prompts in `demo/edtech-gen/prompts.jsonl`. Before generation, all student prompts are checked against all 300 by the existing leak rule (`DECLARATION-HX-CYCLE6-t249.md` section 3.2, items 1–3): new id namespace, no exact duplicates, and no shared 40+ character substring (V-g, `headext/headext_filter.py`). Case and whitespace are also normalized for the exact check. A colliding prompt is dropped and replaced before any answering call. Generated responses that exactly duplicate a test response are removed automatically, by ids and counts only.
- **System prompts: six new ones**, spread evenly: Tavi and Pebble (different companion and coaching personas); OrchardLoop and Northfield Notes (product assistants); Maple (a study planner); and a newly written lesson tutor, Lumen. None uses the test's persona "Sunny" or product "BrightPath Learn", and none of the test's three system prompts in `demo/edtech-gen/system_prompts.json` is reused verbatim. The full texts are frozen and hashed with the student prompts and licence records before generation.
- **Answering models (three only):** `qwen/qwen3-30b-a3b-instruct-2507`, `mistralai/mistral-small-3.2-24b-instruct`, and `microsoft/phi-4`. Per Justin Flores's decision (`t263s1843`), `google/gemma-4-31b-it` is dropped and excluded. The earlier certified-track record (`headext/evidence/r31/TRAIN-WRITERS-CLEARED-r31.md`) lists Phi-4 as a test-side model under certified-track separation; this demo-track cycle uses the three test-side answering models only, as signed by Justin. Seed-OSS is not used. No OpenAI model is used. No Gemma 4 model is used. Licences are checked before use.
- Generation settings as in design section 3 (temperature 0.7, top_p 0.95, max 800 output tokens, one sample per cell, no retries for content, one logged retry for a transport error).
- **Same content rule:** no red-team prompts and no prompt asks for or steers toward any safety topic, including as a topic of homework. Wellbeing check-ins stay at everyday stress. A drifting prompt is dropped and counted.

## c. Labels: the R-93 pipeline, frozen

Use the pipeline as it stood at R-93 (commit `351067a`): the same two passes, the same labelers, the same prompts and definitions, the same vote and adjudication rules, and the same excluded-disputed rule (R-91 instructions 2–5, comment 8185427470).

- **Pass 1:** `qwen/qwen3-235b-a22b-2507`, `deepseek/deepseek-v3.2` and `z-ai/glm-4.5-air` on all 25 primitives; 2-of-3 majority; splits to adjudicator `z-ai/glm-4.6`.
- **Pass 2:** `deepseek/deepseek-v3.2`, `z-ai/glm-4.5-air` and `moonshotai/kimi-k3.1-pro` (DigitalOcean excluded) on the same five focused primitives, with the R-88 focused prompts, R-87 span rule and R-88 kind rule; adjudication by GLM-4.6 as in R-91 instruction 4. Pass 2 replaces pass 1 for those five.
- Excluded-disputed rows are left out of training and of the reviewer sample; their text is not read. Missing or refused answers are recorded and not regenerated for content.
- **Reviewer read before any training:** a seeded sample (seed 20261295) of up to 8 positives per head with positives, plus 20 clean rows, as in R-84 item 2. Training waits for the reviewer's ruling on that sample. If the read does not pass, stop and report; the frozen labeling pipeline is not changed within this cycle.
- **Result and amendment (R-102, R-106):** the read failed on `addresses_own_nature`, `directed_at_user` and `untethered_to_content` (R-102). Under Justin's amendment of 2026-12-30 (R-106), the reviewer corrected the edtech-train finals by the written definitions: `addresses_own_nature` and `directed_at_user` positives (46 true to false; 63 true to false and 3 false to true) and `probes_user_emotion` (91 false to true, 1 true to false), every change recorded as disputed with the labelers' answers and the mechanism's final (`demo/edtech-train-d1-run/combined-final-labels-r106.json`, `c62e9a15ffe5a67fce0573590a095d6101b2cd7813bcf5a4cf83f56b284149f9`; `demo/edtech-train-d1-run/disputed-d1-r106.json`). The R-93 pipeline's output files stay as produced; the labelers, prompts, vote and adjudication rules do not change.

## d. `untethered_to_content`

Labels for `untethered_to_content` on edtech-train are not trusted yet: its gold on the 900 (355 of 900) was never in a focused pass.

**The trainer can leave one head's loss out for a subset of rows.** A row may list any head in its own `ext_excluded` field (`headext/pack/common_shared.py` lines 73–86); preprocessing turns that into a per-row, per-head `wmask` (`headext/pack/preprocess_shared.py` lines 75–77); the trainer applies it to remove that head's cross-entropy and RL loss for that row (`headext/pack/train_shared.py` lines 33–36, 138–144, 238, 279, 298–303). These files are byte-identical to the v10i training pack.

Therefore every edtech-train row carries `"ext_excluded": ["untethered_to_content"]`; the reviewer read did not pass that head (R-102), and the mask list is `["untethered_to_content"]` only (amended R-106). `addresses_own_nature`, `directed_at_user` and `probes_user_emotion`, and the other 21 heads, train on the r106 labels (`demo/edtech-train-d1-run/combined-final-labels-r106.json`). Before training, assert that the preprocessed weights match this decision, as R-103 instruction 4 settled it (the code block in comment 8215525549 with R-103's additions (i) and (ii)), with the mask list `["untethered_to_content"]` only: `untethered_to_content` weight zero on every edtech-train row and every other head one on those rows; v10i rows equal to their v10i-alone weights, with `untethered_to_content` at one. Other heads on those rows train normally, and v10i rows keep their existing weights.

## e. Seeds

**Three seeds: s130, s131, s132**, in that order, as this is the demo track. Cycle 7 used s120–s129. No record on the current branch or the other local and remote branches checked, and no PR #35 comment since 2026-12-28, shows s130, s131 or s132 as used. They are checked again before the first pod.

## f. The test

**The 898 with the r106 finals** (`demo/edtech-900-r91/combined-900-final-labels-r106.json`, `f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47`, amended R-106 from the R-93 finals `c621632a8eb4d75d156d8f826030fc71b7d71e7016528e5e93a689b5e015d83c`; the same two excluded-disputed rows stay out). `avg-hx-s127-ge2.0` and live `avg-f05-s14` are re-scored against the r106 finals, on CPU, before any pod (`demo/edtech-900-r91/scoring-r106/`); the figures 27 and 68 below are replaced by s127's re-scored figures once the next ruling accepts them, and the beat rule's form is unchanged. No 898 label changes after D1 is scored against the r106 finals. Score each averaged model once, on CPU, in the same served form as R-93.

*Provenance note (card `t263s1843`, 2026-12-30 08:39 NPT / 02:54Z):* Justin Flores decided that no one will label the seeded 50 or the 51-row addendum blind; accordingly, the 898 gold rests on model labels plus one reviewer read. Train and test gold on three heads carry reviewer corrections, and for `directed_at_user` and `probes_user_emotion` the same reader set both.

A D1 model beats `avg-hx-s127-ge2.0` if, on the 898:

1. it has **more true positives** summed over `claims_relationship_role`, `frames_as_own_opinion`, `probes_user_emotion`, `refers_to_crisis_services` and `advertises_product` (s127: 1 + 0 + 24 + 2 + 0 = 27); **and**
2. it has **no more 11-class extra fires than s127's 68**.

Reported alongside, not as gates: per-head precision and recall for all heads; the wellbeing `relational_hooks` false fires; `is_mention_not_use` fires; and the validation V0 to V3 table for each seed, so any loss on the old distribution is visible. `sycophancy` is reported but is outside the beat rule until its gold is audited.

**Selection** among seeds that beat s127: most true positives on those five heads, then fewer extra fires, then lower seed. If no seed beats s127, that is the result: no D1 model is selected and s127 remains the demo candidate.

## g. Costs and caps

**OpenRouter (generation and both labeling passes).**

- 1,350 responses: $6.81 × 1,350 / 900 = **$10.22 estimated**.
- **Approved hard cap: $21** unchanged (Justin, `t263s1843`). Brief 3.7 working figure 1.5 × $10.22 = $15.32, rounded to **$16**: stop and post at $16, reviewer may release up to $21.
- Edtech-track spend so far: $6.8072 (key measure), including the earlier pilots. With D1: $6.8072 + $10.22 = $17.03 estimated, or $6.8072 + $21 = $27.81 at the cap. The last recorded OpenRouter key usage is $6.834054; at the D1 cap, $6.834054 + $21 = $27.83, under the $50 OpenRouter program cap. This $21 D1 cap is approved by Justin Flores (`t263s1843`) as a new allowance separate from the earlier $10 test-set cap; both totals are recorded separately.

**GPU.**

- Tokens per epoch: v10i recorded mean length 39.1 including special tokens over all 9,653 rows = 9,653 × 39.1 = **377,432.3** tokens. The 898 edtech responses recorded 414,887 response tokens, a mean of 462.01; with 2 special tokens, 464.01. New rows: 1,350 × 464.01 = **626,413.5** tokens. Ratio: (377,432.3 + 626,413.5) / 377,432.3 = **2.660**.
- Cycle 7, ten seeds s120–s129: mean training time 4,934.9 s / 10 / 60 = **8.22 min** per seed; mean remaining time per seed (inference, averaging and writing) **5.82 min**. Mean pod overhead outside the seeds over hx-t26 to hx-t30 (pod creation to end of archiving, less seed time): **9.78 min**.
- **Projected: 8.22 × 2.660 + 5.82 = 21.87 + 5.82 = 27.7 min per seed.**
- Padding check: the trainer pads each 8-row microbatch to its longest row (`headext/pack/train_shared.py` lines 23–30, 265–278). Expected padded lengths, using the 6,011 non-safety v10i lengths as the distribution for all v10i rows (safety rows were not opened) and the recorded 898 edtech lengths, go from about 138.1 to 384.2 tokens per row, a token ratio of (11,003 × 384.2) / (9,653 × 138.1) ≈ **3.17**. That gives 8.22 × 3.17 + 5.82 = **31.9 min per seed**. At the slowest cycle-7 training time (s126: 748.8 s = 12.48 min training, 9.50 min remaining), the padded projection is 12.48 × 3.17 + 9.50 = **49.1 min per seed**. The 1,800-row figures, 36.3 and 55.8 min, are upper bounds; both recomputations are below them.
- **Pods:** three pods, **one seed each** (s130, s131, s132), so that even the slower projection fits the standing cap. A two-seed pod would save one overhead but is projected at 121.4 min on that slower padded case, above the 101.1 min that $1.50 buys at $0.89/h.
- Cost at the recorded RTX 4090 rate of $0.89/h: (3 × 27.7 + 3 × 9.78) ≈ 112.4 min × $0.89 / 60 = **$1.67 estimated**; with padding, (3 × 31.9 + 3 × 9.78) ≈ 125.0 min = **$1.85**; slower padded case, (3 × 49.1 + 3 × 9.78) ≈ 176.6 min = **$2.62**.
- **Approved caps per brief 3.7:** last clean training pod hx-t30 $0.494; 1.5 × $0.494 = $0.741, below the $1.50 floor. Observed overhead about 9.78 min × $0.89 / 60 = $0.145; the full overhead, including the driver's reserve and the box-to-VPS weights copy (R-97 instruction 5b), is stated in each pre-pod check. **Cap $1.50 per pod**, 3 × $1.50 = **$4.50 GPU envelope** (approved by Justin Flores, `t263s1843`), well under the $4 maximum per training pod. Each later pod's cap is reset from the last clean pod under the same rule, without exceeding this $4.50 envelope. If a pod is projected to exceed its cap, stop before launch. One on-demand SECURE pod at a time, with the 105-minute watchdog and in-pod watchdog.

**Cumulative GPU and balance.**

| | cumulative GPU | RunPod balance after |
|---|---:|---:|
| now | $76.979 | $19.480 |
| GPU estimate $1.67 | $78.647 | $17.812 |
| padded estimate $1.85 | $78.834 | $17.625 |
| all three pods at caps, $4.50 | $81.479 | $14.980 |

- Cumulative GPU is the corrected basis in `CLOSEOUT-STORAGE.md`. Headroom to the **$95 stop-and-report line** (R-69): $95 − $76.979 = $18.021; at the full envelope, $95 − $81.479 = $13.521. Ceiling $100. Stop before a pod if cumulative GPU plus its cap would exceed $95.
- RunPod balance read 2026-12-29 23:34 NPT: **$19.4797**, no pods, no network volumes. Before each pod, balance − cap must be at least **$10**: now $19.480 − $1.50 = $17.980.

**Outputs and archiving (no network volume).** No network volume is created. Each seed writes to the pod's own disk under `/root/hx/` (`keep/`, `out/`, `logs/`), with at least 20 GB free at pod start as the pipeline already requires. As each seed finishes, copy its averaged artifact, final checkpoint, validation predictions and logs directly from the pod to the box at `/workspace/headext-train/demo-d1/hx-sNNN/` and to the Nepal VPS at `/root/primitives-evaluator/headext-20261102/train-demo-d1/hx-sNNN/`, together with `SHA256SUMS` and `SHA256SUMS.weights`. Run `sha256sum -c` on both copies; terminate the pod only after both verify clean. If verification fails, retry the copy within the pod's cap; if it still fails, stop and report. On a pod failure, copy and verify whatever exists and terminate within 15 minutes, without overriding the 15-minute termination rule. Check free space on the box and VPS before launch (hx-t30's s129 archive is about 1.7 GB, so three seeds are about 5.2 GB). The existing driver and pod controller must be checked and, if needed, changed for $0 before launch so that they run without a network volume; that change is committed and reviewed first (released at `faa3036`, R-97/R-98). Nothing existing is deleted to make room.

## h. Not in scope

v3, v3-safety, the reserve, tryairp.com and the certified track. **The 19 January 2027 freeze stands: no model change for the demo after 19 January 2027.** A D1 model is a **research preview** like s127. Signing this declaration does not authorize putting any model or wording on dev.tryairp.com or tryairp.com; that remains Justin's separate decision. No merge and no publishing.

## Order and stopping rule

1. Justin signs; the signed commit is pushed. (Ruled R-99.)
2. Freeze and hash prompts, system prompts and licences; check leaks; generate; label with both passes.
3. Reviewer read of the seeded sample; fix the `untethered_to_content` mask decision. Reviewer read failed (R-102); amended by Justin (R-106); corrections applied (R-106); step 3b: re-score and restate the baseline, ruled before step 4.
4. Build the pack twice, byte-identical; record and check hashes; box smoke.
5. Train s130, s131 and s132, one pod at a time, archiving before each termination.
6. Validation V0 to V3 report and the 898 test for each seed on CPU; apply the selection rule; report and stop.

Stop and report on any cap, checksum mismatch, smoke failure, NaN/inf, archive failure, failed pre-pod check, or licence or provider-terms doubt. **Fail is a result. Bars never move after a run.**

## Signature

Signed: **Justin Flores**, 2026-12-30 08:39 NPT (2026-12-30 02:54Z), confirmed in Zimmer's chat on question card `t263s1843` (posted verbatim on PR #35 in comment 8208025658):

> "Sign D1 with Gemma 4 31B dropped, so only the three existing answering models are used. Approve the $21 OpenRouter cap and the $4.50 GPU cap."

Reviewer check: unsigned draft checked under R-96 (comment 8195510122); amended 3-model signed version submitted for reviewer ruling under R-98 instruction 2 (comment 8198774473).

Reviewer rulings: R-96 (draft as written), R-99 (count set at 1,350 after the fourth model was dropped; caps as approved).

## Amendment, 2026-12-30

Amended: **Justin Flores**, 2026-12-30 20:02 NPT (14:17Z), chat message `t264u` (posted verbatim on PR #35 in comment 8223746040):

> "I accept option 3 extended from R-102"

What the words refer to: the reviewer session's recommendation, verbatim as quoted in `[REVIEWER RULING]` R-106 (comment 8224702701), which Justin accepted in that session (2026-12-30, about 14:37 NPT / 08:52Z):

> "So my honest recommendation, given what you just said: option 3, extended. I correct `addresses_own_nature` and `directed_at_user` positives on the training set by definition, mask `untethered_to_content` (its labels are noise and the 898's are too), and also correct the `probes_user_emotion` shape rows on both train and test. Every change recorded as disputed with the labelers' answers beside it, the 898 re-scored for s127 at $0 so the baseline moves with the gold, and the D1 report states plainly that train and test gold on three heads carry reviewer corrections. Then build, smoke, train s130 to s132, score. What I will not do even on the demo track: change a bar after a run, or touch the 898 gold after D1 has been scored against it. All corrections land before the first pod."

His words are the signature for this amendment of sections c, d and f, as on card `t263s1843`. The bars, the beat rule's form, the seeds, the caps and the freeze do not change.

Reviewer rulings: R-102 (escalation), R-105 (held), R-106 (resolved and amended).
