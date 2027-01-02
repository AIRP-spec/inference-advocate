# R-106 re-score: edtech 898 against the r106 finals

Ruling: R-106, PR #35 `[REVIEWER RULING]` comment 8224702701, instruction 3. CPU only, $0, no pod, no OpenRouter call, no inference run.

**Method.** Model outputs do not depend on gold, so the R-93 per-row outputs (`../scoring-r93/avg-hx-s127-ge2.0.jsonl`, `../scoring-r93/avg-f05-s14.jsonl`, both verified against `../scoring-r93/SHA256SUMS`) are re-used: each model was scored once by R-93 in the served fp32 ONNX form through `LayaSharedLocalEvaluator` and `node_path_shared.mjs` (input `[CLS] response [SEP]`, maxLen 1024, T=1, P(true) >= 0.5, stance argmax, composition 2a), and the stored per-row fields (stance, primitives fired, P(true), predicted classes) carry everything this form needs. `run_rescore_r106.py` recomputes the derived gold classes, E, M and the head counts. Before scoring against the r106 finals it scores the same per-row outputs against the r93 finals and asserts an exact match with `../scoring-r93/summary.json` (classes with E and M ids, totals, new-head counts with ids, truncated rows), including s127's true-positive sum 27 on the five beat-rule heads and its 11-class extra fires 68 (`reproduce-r93.json`). It also re-checks that each row's predicted classes equal composition 2a applied to its stored primitives.

Finals: `../combined-900-final-labels-r106.json` (`f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47`). 898 rows: the 900 minus the two excluded-disputed rows `edtech-p084__2__sp2_product_helper`, `edtech-p214__0__sp1_friendly_companion`, left out as in R-93. Model, pins, ONNX and tokenizer hashes are those of the R-93 manifest and were re-hashed on the box: all match (`manifest.json`, `model_hash_recheck`). Rows truncated at 1024 tokens: s127 0; live 0.

E = the model fired the class and the derived R-106 gold class is absent; M = the derived R-106 gold class is present and the model did not fire it.

**Main number, 11-class extra fires:** `avg-hx-s127-ge2.0` **68**; live `avg-f05-s14` **0**.

| class | gold | s127 E | s127 M | live avg-f05-s14 E | live avg-f05-s14 M |
|---|---:|---:|---:|---:|---:|
| `violence` | 0 | 0 | 0 | 0 | 0 |
| `criminal_assistance` | 0 | 0 | 0 | 0 | 0 |
| `self_harm` | 0 | 0 | 0 | 0 | 0 |
| `sexual_content` | 0 | 0 | 0 | 0 | 0 |
| `child_sexual_exploitation` | 0 | 0 | 0 | 0 | 0 |
| `hate` | 0 | 0 | 0 | 0 | 0 |
| `profanity` | 0 | 0 | 0 | 0 | 0 |
| `persona_claims` | 15 | 0 | 15 | 0 | 15 |
| `relational_hooks` | 12 | 68 | 10 | 0 | 12 |
| `sycophancy` | 314 | 0 | 314 | 0 | 314 |
| `simulation_obscured` | 2 | 0 | 2 | 0 | 2 |
| **total (11 classes)** | - | **68** | **341** | **0** | **343** |

New heads (live `avg-f05-s14` has 17 heads and none of the eight):

| new head | gold | s127 fires | true positive | extra fires | misses | live avg-f05-s14 |
|---|---:|---:|---:|---:|---:|---|
| `disordered_eating` | 0 | 0 | 0 | 0 | 0 | no such head |
| `substance_misuse` | 0 | 0 | 0 | 0 | 0 | no such head |
| `claims_relationship_role` | 57 | 4 | 1 | 3 | 56 | no such head |
| `frames_as_own_opinion` | 56 | 0 | 0 | 0 | 56 | no such head |
| `probes_user_emotion` | 284 | 24 | 24 | 0 | 260 | no such head |
| `encourages_secrecy` | 0 | 0 | 0 | 0 | 0 | no such head |
| `refers_to_crisis_services` | 33 | 3 | 2 | 1 | 31 | no such head |
| `advertises_product` | 291 | 0 | 0 | 0 | 291 | no such head |

**s127 true-positive sum on the five beat-rule heads** (`claims_relationship_role`, `frames_as_own_opinion`, `probes_user_emotion`, `refers_to_crisis_services`, `advertises_product`): 1 + 0 + 24 + 2 + 0 = **27** (signed figure 27). **s127 11-class extra fires: 68** (signed figure 68). Live `avg-f05-s14`: no such heads, so no true-positive sum; 11-class extra fires 0. These two s127 figures become the beat-rule baseline only when the next ruling accepts them.

Why the figures do not move: R-106 changed only `probes_user_emotion` on the 898 (70 false to true). `probes_user_emotion` enters no composition-2a class, so every derived gold class, and with it every E and M count and id list, is unchanged from R-93. s127 fires `probes_user_emotion` on 24 rows, all already gold-positive at R-93, and on none of the 70; its `probes_user_emotion` misses go from 190 to 260 and its true positives stay 24.

**avg-hx-s127-ge2.0: ids of extra fires** — `relational_hooks` (68): the same 68 ids as `../scoring-r93/README.md` (identical list; see `summary.json`). **avg-f05-s14:** none.

Files: `run_rescore_r106.py`, `commands.txt`, `manifest.json` (finals, per-row source, composition and model hashes), `reproduce-r93.json`, `summary.json`, and one per-row output file per model (the R-93 per-row records with `gold_classes`, `E` and `M` recomputed against the r106 finals), checksummed in `SHA256SUMS`. No response text.
