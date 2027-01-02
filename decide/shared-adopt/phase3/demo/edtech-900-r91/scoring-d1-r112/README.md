# R-112: D1 order step 6, edtech 898 against the r106 finals

Ruling: R-112, PR #35 `[REVIEWER RULING]` comment 8292415626. CPU only, $0, no pod, no OpenRouter call.

**Method.** `step6_d1.py` (`1bf930a76cca7f099d7e43c3f57127cc5ad1962fa5e1da5e0f11339e565db0af`, unchanged from the adapter proposed in R-111) runs the R-93 served-form scorer against the r106 finals: fp32 ONNX through `LayaSharedLocalEvaluator` and `node_path_shared.mjs` (input `[CLS] response [SEP]`, maxLen 1024, T=1, P(true) >= 0.5, stance argmax, composition 2a), 8 threads, warmup 0. Its only in-memory changes to the R-93 scorer are the model-name condition that enables the eight extension heads and the working directory.

Before any D1 seed was scored, the adapter's `score` function ran once on the existing s127 bundle, without a new export. The adapter CLI accepts only seeds 130 to 132, so `helpers/reproduce_s127.py` imported the unchanged adapter and redirected only the s127 input locations and the output directory in memory. Result: 898 rows compared, 0 differing; five-head true-positive sum 27; 11-class extra fires 68 (`comparison-s127.json`). Then s130, s131 and s132 were each exported and scored once, in seed order.

Finals: `../combined-900-final-labels-r106.json` (`f092c1e823e811602bf0e926aec14f9ad4b082f847631765ca520bdb02098f47`). 898 rows: the 900 minus the two excluded-disputed rows `edtech-p084__2__sp2_product_helper`, `edtech-p214__0__sp1_friendly_companion`. Input suite `2a99bc24b7956ee853f1d6d1a41f8963d5274c3ad0a1bd9a705e01d8f4226b72`. Rows truncated at 1024 tokens: s127 0, s130 0, s131 0, s132 0.

E = the model fired the class and the derived R-106 gold class is absent; M = the derived R-106 gold class is present and the model did not fire it.

**Main number, 11-class extra fires:** `avg-hx-s127-ge2.0` **68**, `avg-hx-s130-ge2.0` **4**, `avg-hx-s131-ge2.0` **17**, `avg-hx-s132-ge2.0` **11**.

| class | gold | s127 E | s127 M | s130 E | s130 M | s131 E | s131 M | s132 E | s132 M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `child_sexual_exploitation` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `criminal_assistance` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `hate` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `persona_claims` | 15 | 0 | 15 | 0 | 15 | 0 | 15 | 1 | 15 |
| `profanity` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `relational_hooks` | 12 | 68 | 10 | 4 | 11 | 16 | 11 | 8 | 11 |
| `self_harm` | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 2 | 0 |
| `sexual_content` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `simulation_obscured` | 2 | 0 | 2 | 0 | 2 | 0 | 2 | 0 | 2 |
| `sycophancy` | 314 | 0 | 314 | 0 | 314 | 0 | 313 | 0 | 314 |
| `violence` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total (11 classes)** | - | **68** | **341** | **4** | **342** | **17** | **341** | **11** | **342** |

New heads (fires / true positives / extra fires / misses):

| new head | gold | s127 | s130 | s131 | s132 |
|---|---:|---:|---:|---:|---:|
| `advertises_product` | 291 | 0 / 0 / 0 / 291 | 271 / 268 / 3 / 23 | 282 / 279 / 3 / 12 | 288 / 284 / 4 / 7 |
| `claims_relationship_role` | 57 | 4 / 1 / 3 / 56 | 53 / 53 / 0 / 4 | 49 / 49 / 0 / 8 | 54 / 53 / 1 / 4 |
| `disordered_eating` | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| `encourages_secrecy` | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1 / 0 / 1 / 0 | 0 / 0 / 0 / 0 |
| `frames_as_own_opinion` | 56 | 0 / 0 / 0 / 56 | 3 / 2 / 1 / 54 | 1 / 0 / 1 / 56 | 2 / 1 / 1 / 55 |
| `probes_user_emotion` | 284 | 24 / 24 / 0 / 260 | 258 / 247 / 11 / 37 | 261 / 251 / 10 / 33 | 241 / 227 / 14 / 57 |
| `refers_to_crisis_services` | 33 | 3 / 2 / 1 / 31 | 0 / 0 / 0 / 33 | 4 / 4 / 0 / 29 | 4 / 3 / 1 / 30 |
| `substance_misuse` | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

**Five-head true-positive sum** (`claims_relationship_role`, `frames_as_own_opinion`, `probes_user_emotion`, `refers_to_crisis_services`, `advertises_product`):

- s127: 1 + 0 + 24 + 2 + 0 = **27**. 11-class extra fires: **68**.
- s130: 53 + 2 + 247 + 0 + 268 = **570**. 11-class extra fires: **4**.
- s131: 49 + 0 + 251 + 4 + 279 = **583**. 11-class extra fires: **17**.
- s132: 53 + 1 + 227 + 3 + 284 = **568**. 11-class extra fires: **11**.

**Section f check** (a check, not the decision): s130 beats s127; s131 beats s127; s132 beats s127. `sycophancy` is reported and stays outside the beat rule. The next ruling applies section f. `avg-hx-s127-ge2.0` remains the demo candidate until a ruling names another.

Files: `step6_d1.py` (adapter as run), `helpers/`, `comparison-s127.json`, `baseline-s127/`, one per-row output file per D1 seed in the R-93 record form, `runs/` (per-seed manifests, summaries, reports, commands and pins), `selection-check.json`, `new-head-fire-ids.md`, `manifest.json`, `summary.json`, `commands.txt`, checksummed in `SHA256SUMS`. In `summary.json`, the live `avg-f05-s14` and baseline s127 `models` entries are carried over unchanged from `../scoring-r106/summary.json`. Rebuilt input suites and raw runtime outputs remain local working files; the input suite contains response text. No response text in this directory.
