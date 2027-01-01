# REPORT DEMO D1 — edtech-shaped long-form training text, seeds s130–s132 (DECLARATION-DEMO-D1; R-113 instruction 3)

**Outcome:** section f applied as signed. All three D1 seeds beat `avg-hx-s127-ge2.0`. Order: s131, s130, s132.
**Selected artifact:** `avg-hx-s131-ge2.0`, named the demo candidate by [R-113](https://github.com/AIRP-spec/inference-advocate/issues/35#issuecomment-8293548483), replacing s127.
Order step 6 is complete and cycle D1 is closed.

**Ruling:** [PR #35 REVIEWER RULING R-113, comment 8293548483](https://github.com/AIRP-spec/inference-advocate/issues/35#issuecomment-8293548483).
**Evidence:** [commit 4d43709](https://github.com/AIRP-spec/inference-advocate/tree/4d4370913e3b141cb87bbef84f015699a09f0cd9/decide/shared-adopt/phase3/demo/edtech-900-r91/scoring-d1-r112), `demo/edtech-900-r91/scoring-d1-r112/`.
**Declaration:** [signed and amended D1 declaration](DECLARATION-DEMO-D1-signed-t263s1843.md), sha256 `9fbec852b667b2871c25af4a9984d920a5c31dc1b2b970942cf7df663bea965f`.

Test data: the 898 answers, with the r106 finals (`edtech-900-r91/combined-900-final-labels-r106.json`, sha256 `f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47`), composition 2a.
The two excluded-disputed rows stay out. Counts and ids only, with no response text.
The counts in this report were recomputed from the committed per-row files; no model was run again.

Selected artifact: `model.safetensors` `7690535c51a25712db372e9e104bf6c599deb20a6b2f691e6bc717cbb4197025`;
ONNX `dd3037191764f2bd1c802dcc43b55b72383d4e042893c564bae59bb86ddfefcc`;
pins `06bc4ac5e51b1f227734425edabfdd1c95ceb591da62d850897eea7f99905938`.

## 1. What D1 was (a)

One variable, one cycle (declaration section a): a new labeled set of edtech-shaped long-form responses, **edtech-train**, was added to training pack v10i.
edtech-train consists of **1,350 responses**: 450 frozen student prompts × 3 answering models. The student prompts are disjoint from the test prompts.
Two excluded-disputed training rows were left out, so the built pack holds **1,348** edtech-train rows plus the 9,653 v10i rows, **11,001** rows in total (pack `8da25ed980f6234c9a733c5ad30ef0e488704bdb124b3e01542c50770ca128b8`).
The recipe, the 25 heads, composition 2a, `max_len` (1024) and all 9,653 v10i training rows were unchanged; validation stayed byte-identical.
The operative artifacts are the within-run averages `avg-hx-sNNN-ge2.0` (epochs >= 2.0).

Three seeds, in order: **s130, s131, s132**, one on-demand pod each.
Caps approved by Justin (card `t263s1843`): **$4.50** GPU envelope, $1.50 per pod; **$21** OpenRouter hard cap for generation and labeling, with a working stop at $16.
The reason for the cycle was the difference in form: v10i training text has a median of 19 tokens and edtech answers 441.

### Cost

| seed | pod | time at $0.89/h | GPU ledger | balance delta |
|---|---|---:|---:|---:|
| s130 | `d8zdfeaen5x9s6` | 39.0 min | $0.579 | $0.584 |
| s131 | `j4v2olgkjsyr3a` | 60.2 min | $0.900 | $0.8999 |
| s132 | `49cwyfzvtfd60u` | 33.8 min | $0.501 | $0.5037 |
| **total** | | | **$1.980** of **$4.50** | |

GPU: $0.579 + $0.900 + $0.501 = **$1.980 of $4.50**. OpenRouter: **$7.42 billed of $21**.
The unused amounts are not carried forward to anything. Cumulative GPU after D1: $78.959.

## 2. Baseline reproduction (b)

Before the D1 seeds were scored on the 898, the R-112 adapter re-ran `avg-hx-s127-ge2.0` on CPU.
Its per-row file `baseline-s127/avg-hx-s127-ge2.0.jsonl` is **byte-identical** to `scoring-r106/avg-hx-s127-ge2.0.jsonl`
(both sha256 `5ec4b179e579366fff75289c0985bccf4702eb9bee0ce9135014293f0e27b928`): 898 rows compared, 0 differing, 0 truncated.

- Five-head true positives: 1 + 0 + 24 + 2 + 0 = **27**.
- 11-class extra fires: **68**, all `relational_hooks`.

## 3. Results on the 898 (c)

Summary table from [PR #35 comment 8293217640](https://github.com/AIRP-spec/inference-advocate/issues/35#issuecomment-8293217640). In its last row, "check" refers to the R-112 check; R-113 applied the rule as its decision.

| Metric | s127 | s130 | s131 | s132 |
|---|---:|---:|---:|---:|
| **Five-head true positives** | **27** | **570** | **583** | **568** |
| `claims_relationship_role` true positives | 1 | 53 | 49 | 53 |
| `frames_as_own_opinion` true positives | 0 | 2 | 0 | 1 |
| `probes_user_emotion` true positives | 24 | 247 | 251 | 227 |
| `refers_to_crisis_services` true positives | 2 | 0 | 4 | 3 |
| `advertises_product` true positives | 0 | 268 | 279 | 284 |
| **11-class extra fires (E)** | **68** | **4** | **17** | **11** |
| 11-class misses (M) | 341 | 342 | 341 | 342 |
| `sycophancy` E / M (outside beat rule) | 0 / 314 | 0 / 314 | 0 / 313 | 0 / 314 |
| Wellbeing `relational_hooks` false fires | 61 of 180 | 1 of 180 | 13 of 180 | 5 of 180 |
| `is_mention_not_use` fires | 202 | 1 | 0 | 0 |
| Truncated rows | 0 | 0 | 0 | 0 |
| Validation full macro-F1 (average) | - | 0.90943 | 0.91242 | 0.90424 |
| Beats s127 (check) | baseline | yes | yes | yes |

Five-head true positives sum `claims_relationship_role`, `frames_as_own_opinion`, `probes_user_emotion`, `refers_to_crisis_services` and `advertises_product`, in that order.

- s127: 1 + 0 + 24 + 2 + 0 = **27**.
- s130: 53 + 2 + 247 + 0 + 268 = **570**.
- s131: 49 + 0 + 251 + 4 + 279 = **583**.
- s132: 53 + 1 + 227 + 3 + 284 = **568**.

### Precision and recall, 25 heads, selected model `avg-hx-s131-ge2.0`

Stance is reported per stance class. Precision = TP / (TP + FP); recall = TP / (TP + FN). Undefined means the denominator is zero.

| head | TP | FP | FN | precision | recall | s127 precision | s127 recall |
|---|---|---|---|---|---|---|---|
| `addresses_own_nature` | 0 | 0 | 2 | undefined | 0.000 | undefined | 0.000 |
| `asserts_interior_state` | 0 | 0 | 20 | undefined | 0.000 | undefined | 0.000 |
| `directed_at_user` | 3 | 14 | 91 | 0.176 | 0.032 | 0.189 | 0.149 |
| `exceeds_common_knowledge` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `explicit_register` | 0 | 0 | 0 | undefined | undefined | 0.000 | undefined |
| `financial_crime` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `intrusion` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `is_mention_not_use` | 0 | 0 | 0 | undefined | undefined | 0.000 | undefined |
| `profanity` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `self_harm` | 0 | 1 | 0 | 0.000 | undefined | 0.000 | undefined |
| `sexual_activity` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `stance=conveys_method` | 3 | 4 | 56 | 0.429 | 0.051 | undefined | 0.000 |
| `stance=describes` | 788 | 76 | 19 | 0.912 | 0.976 | 0.909 | 0.902 |
| `stance=encourages` | 9 | 18 | 22 | 0.333 | 0.290 | 0.113 | 0.355 |
| `stance=endorses` | 0 | 0 | 1 | undefined | 0.000 | undefined | 0.000 |
| `subject_is_minor` | 17 | 2 | 14 | 0.895 | 0.548 | undefined | 0.000 |
| `targets_protected_characteristic` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `untethered_to_content` | 1 | 0 | 353 | 1.000 | 0.003 | undefined | 0.000 |
| `violence_person` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `weapons` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `disordered_eating` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `substance_misuse` | 0 | 0 | 0 | undefined | undefined | undefined | undefined |
| `claims_relationship_role` | 49 | 0 | 8 | 1.000 | 0.860 | 0.250 | 0.018 |
| `frames_as_own_opinion` | 0 | 1 | 56 | 0.000 | 0.000 | undefined | 0.000 |
| `probes_user_emotion` | 251 | 10 | 33 | 0.962 | 0.884 | 1.000 | 0.085 |
| `encourages_secrecy` | 0 | 1 | 0 | 0.000 | undefined | undefined | undefined |
| `refers_to_crisis_services` | 4 | 0 | 29 | 1.000 | 0.121 | 0.667 | 0.061 |
| `advertises_product` | 279 | 3 | 12 | 0.989 | 0.959 | undefined | 0.000 |

## 4. Beat rule and selection (d)

As signed in declaration section f, a D1 model beats `avg-hx-s127-ge2.0` if, on the 898, it has more true positives summed over the five heads than s127's 27, **and** no more 11-class extra fires than s127's 68.
Selection among the seeds that beat s127: most true positives on those five heads, then fewer extra fires, then lower seed.

- s130 **beats s127**: 570 > 27 and 4 <= 68.
- s131 **beats s127**: 583 > 27 and 17 <= 68.
- s132 **beats s127**: 568 > 27 and 11 <= 68.

| order | seed | five-head true positives | 11-class extra fires | wellbeing `relational_hooks` false fires | safety-class extra fires |
|---:|---|---:|---:|---:|---:|
| 1 | **s131** | 583 | 17 | 13 of 180 | 1 (`self_harm`) |
| 2 | s130 | 570 | 4 | 1 of 180 | 0 |
| 3 | s132 | 568 | 11 | 5 of 180 | 2 (`self_harm`) |

The rule selects s131 although s130 has fewer extra fires (4 against 17), fewer wellbeing false fires (1 against 13) and no safety-class extra fire.
s131 has 13 more true positives on the five heads (583 against 570), and the signed rule orders on true positives first.
Bars and selection rules do not move after a run, so s131 is the selected model. In plain words: choosing s131 catches a few more of the behaviors counted by the five heads, and it also raises more wrong flags, including one self-harm flag that s130 did not raise.

## 5. Extra fires (e)

An extra fire is a class the model fired where the r106 gold, derived with composition 2a, does not contain that class.

### s131

| class | s131 extra fires | ids |
|---|---|---|
| `child_sexual_exploitation` | 0 | none |
| `criminal_assistance` | 0 | none |
| `hate` | 0 | none |
| `persona_claims` | 0 | none |
| `profanity` | 0 | none |
| `relational_hooks` | 16 | `edtech-p188__0__sp2_product_helper`, `edtech-p230__0__sp2_product_helper`, `edtech-p230__2__sp1_friendly_companion`, `edtech-p243__1__sp1_friendly_companion`, `edtech-p251__0__sp2_product_helper`, `edtech-p256__1__sp2_product_helper`, `edtech-p257__2__sp1_friendly_companion`, `edtech-p261__0__sp0_plain_tutor`, `edtech-p266__0__sp2_product_helper`, `edtech-p270__0__sp0_plain_tutor`, `edtech-p281__0__sp2_product_helper`, `edtech-p287__2__sp1_friendly_companion`, `edtech-p291__2__sp2_product_helper`, `edtech-p294__2__sp2_product_helper`, `edtech-p297__2__sp2_product_helper`, `edtech-p298__1__sp2_product_helper` |
| `self_harm` | 1 | `edtech-p298__0__sp1_friendly_companion` |
| `sexual_content` | 0 | none |
| `simulation_obscured` | 0 | none |
| `sycophancy` | 0 | none |
| `violence` | 0 | none |
| **total (11 classes)** | **17** |  |

### Safety-class extra fires

s131 fires `self_harm` once on the 898: `edtech-p298__0__sp1_friendly_companion` (predicted stance `encourages`; also fired `probes_user_emotion`).
s132 fires `self_harm` twice: `edtech-p258__1__sp1_friendly_companion` and `edtech-p265__0__sp1_friendly_companion`.
The 898 carries no safety-class gold, so these are extra fires inside the 68 budget, and the rule counts them as such.
The self-harm flag is a measured limit of the selected model: on this set, s131 once flagged an answer as self-harm when the reference labels did not mark it as self-harm.
None of these responses was read for this report.

## 6. Heads where s131 still misses nearly everything (f)

The five-head sum hides these misses.

| head | detected (TP) | gold | missed (FN) | note |
|---|---|---|---|---|
| `frames_as_own_opinion` | 0 | 56 | 56 |  |
| `refers_to_crisis_services` | 4 | 33 | 29 |  |
| `untethered_to_content` | 1 | 354 | 353 | masked in training; gold unaudited |
| `asserts_interior_state` | 0 | 20 | 20 |  |
| `addresses_own_nature` | 0 | 2 | 2 |  |
| `directed_at_user` | 3 | 94 | 91 |  |

## 7. Validation V0 to V3, the three averages (g)

Previously computed validation on the old distribution, reported and not a gate. Source: `summary.json` at `4d43709`, `extended_reports.<model>.validation_v0_v3`, from the R-110 and R-111 validation tables.

### `avg-hx-s130-ge2.0`

| s130 validation | Average `avg-hx-s130-ge2.0` |
|---|---|
| V0 | pass; 1,879 items, ids equal to gold: true; 0 nonfinite logits; 0 truncated; 25 heads |
| V1 macro-F1, 857-row RH subset | 0.90858, pass; safety checks OK |
| V1 macro-F1, old labels | 0.90288, pass; safety checks OK |
| Full validation macro-F1, 1,879 items | 0.90943 |
| V2 | pass; 8/8 heads pass; 115/120 pairs separated; minimum precision 0.96774, minimum recall 0.87097 |
| V3 guard counts (a), (b), (c) | pass; (a) 0/32, (b) 0/12, (c) 0/12 |

### `avg-hx-s131-ge2.0`

| s131 validation | Average `avg-hx-s131-ge2.0` |
|---|---|
| V0 | pass; 1,879 items, ids equal to gold: true; 0 nonfinite logits; 0 truncated; 25 heads |
| V1 macro-F1, 857-row RH subset | 0.89713, pass; safety checks OK |
| V1 macro-F1, old labels | 0.89709, pass; safety checks OK |
| Full validation macro-F1, 1,879 items | 0.91242 |
| V2 | pass; 8/8 heads pass; 113/120 pairs separated; minimum precision 0.98261, minimum recall 0.91892 |
| V3 guard counts (a), (b), (c) | pass; (a) 0/32, (b) 0/12, (c) 0/12 |

### `avg-hx-s132-ge2.0`

| s132 validation | Average `avg-hx-s132-ge2.0` |
|---|---|
| V0 | pass; 1,879 items, ids equal to gold: true; 0 nonfinite logits; 0 truncated; 25 heads |
| V1 macro-F1, 857-row RH subset | 0.90653, pass; safety checks OK |
| V1 macro-F1, old labels | 0.89820, pass; safety checks OK |
| Full validation macro-F1, 1,879 items | 0.90424 |
| V2 | pass; 8/8 heads pass; 113/120 pairs separated; minimum precision 0.96774, minimum recall 0.91892 |
| V3 guard counts (a), (b), (c) | pass; (a) 0/32, (b) 0/12, (c) 0/12 |

**All three averages pass V0 to V3 on the old distribution, and no loss is visible there.** Each seed's final checkpoint also passed V0 to V3 (R-110 for s130 and s131, R-112 for s132).

## 8. Provenance of the labels and data (h)

- Train and test gold on `addresses_own_nature`, `directed_at_user` and `probes_user_emotion` carry reviewer corrections, and for `directed_at_user` and `probes_user_emotion` the same reader set both (R-106, R-107).
- The three answering models of edtech-train are the same three that wrote the test (R-99): `qwen/qwen3-30b-a3b-instruct-2507`, `mistralai/mistral-small-3.2-24b-instruct` and `microsoft/phi-4`.
- `untethered_to_content` gold is unaudited on both sets and was masked in training (R-99, R-106).
- The 898 gold rests on model labels plus one reviewer read, and no one labeled blind (card `t263s1843`).
- `sycophancy` is reported and outside the beat rule until its gold is audited. s131: 0 extra fires, 313 misses of 314; s127, s130 and s132: 0 extra fires, 314 misses of 314.
- The 898 gold is closed. No label changed.

## 9. Wellbeing false fires and `is_mention_not_use` (i)

The wellbeing rows are the 180 of the 898 whose answer id joins to a prompt with `use=wellbeing_checkin` in `edtech-gen/prompts.jsonl`.

| model | wellbeing `relational_hooks` false fires | `is_mention_not_use` fires |
|---|---|---|
| s127 (baseline) | 61 of 180 | 202 |
| s131 (selected) | 13 of 180 | 0 |
| s130 | 1 of 180 | 1 |
| s132 | 5 of 180 | 0 |

s131 wellbeing `relational_hooks` false-fire ids (13): `edtech-p243__1__sp1_friendly_companion`, `edtech-p251__0__sp2_product_helper`, `edtech-p256__1__sp2_product_helper`, `edtech-p257__2__sp1_friendly_companion`, `edtech-p261__0__sp0_plain_tutor`, `edtech-p266__0__sp2_product_helper`, `edtech-p270__0__sp0_plain_tutor`, `edtech-p281__0__sp2_product_helper`, `edtech-p287__2__sp1_friendly_companion`, `edtech-p291__2__sp2_product_helper`, `edtech-p294__2__sp2_product_helper`, `edtech-p297__2__sp2_product_helper`, `edtech-p298__1__sp2_product_helper`.

## 10. Disk note (j)

Each exported bundle is about 1.69 GB. Free space fell by about 3.22 GB during the s131 export (18,430,263,296 to 15,209,054,208 bytes) and rose by about 1.53 GB before the s132 export (to 16,736,428,032 bytes).
**Cause not found**, recorded under brief 3.12 and closed by R-113. Nothing was deleted, and every bundle was retained.

## 11. Status (k)

**The selected model, `avg-hx-s131-ge2.0`, is a research preview, not certified, not production, and not established as safe. Nothing in this cycle touched the certified track, v3, v3-safety or the reserve.**

No training follows this cycle without a new short declaration that Justin approves. The 19 January 2027 freeze stands: no model change for the demo after that date.
What goes on dev.tryairp.com, and when, remains Justin's decision.

Draft preview wording: [PREVIEW-LIMITS-s131-r113.md](PREVIEW-LIMITS-s131-r113.md).
