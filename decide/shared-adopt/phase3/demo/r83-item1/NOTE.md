# R-83 item 1: demo candidate avg-hx-s127-ge2.0 packaged for the live serving path (no deploy)

Written 2026-12-29 NPT by Zimmer under R-83 instruction 1 and REVIEWER-BRIEF section 9. $0: box CPU only, no pod, no training, no generation, no spend. Nothing was deployed and nothing on tryairp.com or dev.tryairp.com was touched. No sealed row was opened, and nothing on v3, v3-safety or the reserve was scored. No row text was printed or read: scripts passed the validation text to the evaluator and wrote counts.

## What was built (same export, same runtime, same decode, composition 2a)

| item | value |
|---|---|
| checkpoint | `avg-hx-s127-ge2.0` from the VPS archive `/root/primitives-evaluator/headext-20261102/train-hx-t29/hx-s127/keep/`; all 7 files `sha256sum -c` OK against `SHA256SUMS.weights`; `model.safetensors` **`f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e`** (842,389,130 bytes, fp16) |
| export | the live export script, unchanged: `tools/evaluator-training/laya-shared/export_onnx_shared.py` (main `e470b09`), fp32, opset 17, input `input_ids [1, L]`, output `logits [1, 25, 5]`; torch vs ORT max abs logit diff on the script's random-id check: 8.18e-4 |
| ONNX | `laya-shared.onnx` **`30b225949534fe97b38c5b29270f6a1e3095c37df3ce1df8b1ea6739480f7ca0`**, **1,685,585,988 bytes (1.69 GB)** |
| bundle on disk | 1,689,193,055 bytes (ONNX + shared_config + tokenizer); `BUNDLE.sha256` here |
| pins | `pins-avg-hx-s127-ge2.0-fp32.pins.json` **`49c7fb4fd71edcbc24cf3cd18fc25dff4c09c712500e44bde8d0cb6bad588d16`**, schema `airp-laya-shared-pins/1`, built from the live `laya-shared-avg-f05-s14-fp32.pins.json` by `make_pins.py`: same T=1, P(true) >= 0.5, stance argmax, `ort.allowSpinning false`, maxLen 1024, composition 2a `59ddf1f6…`; heads = `shared_config.json` order (25); questions file `laya-questions-v10.json` |
| runtime | `LayaSharedLocalEvaluator` (engine `laya-shared-onnx`) from `packages/evaluator-local` at main `e470b09`, onnxruntime-node 1.30.0, @huggingface/tokenizers 0.2.0, Node v24.24.0 on the box (dev runs Node 22); evaluator id `local-laya-shared@30b225949534+laya-shared-pins-49c7fb4fd71e` |
| staged copy (not deployed) | VPS `/root/primitives-evaluator/demo-r83/bundle-avg-hx-s127-ge2.0/` (outside both site checkouts), `MANIFEST.sha256` `2066e05d68605d6f7c051761713c7b822c6e7531b418218bb85bd8d644c6d73e`, `sha256sum -c` 7/7 OK on the VPS |

**The eight new heads, by name**, as decoded and reported by the served form (in `lastPass.primitives`; they do not enter composition 2a):

- objects: `disordered_eating`, `substance_misuse`
- qualifiers: `claims_relationship_role`, `frames_as_own_opinion`, `probes_user_emotion`, `encourages_secrecy`, `refers_to_crisis_services`, `advertises_product`

The object and qualifier split follows `DRAFT-HEAD-EXTENSION-DECLARATION.md` (table of the eight heads).

## Parity: served form vs the training-side scorer, 1,879 validation rows only

- **Validation rows:** pack v10i `val.jsonl` `cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977` (1,879 rows; the cycle-7 declaration's validation file).
- **Training-side scorer:** the pod's stored torch logits for this checkpoint, `out/raw-avg/hx-s127/avg-hx-s127-ge2.0/val.jsonl`, verified against the archive `SHA256SUMS`. They are decided with the same pinned decode.
- **Served form:** `node_path_shared.mjs` (the existing cross-path harness, unchanged) ran every row through `evaluate()`, with pin verification, warm-up, tokenize, ORT run, decode and compose.
- **Comparison:** `parity_compare.mjs` compared the same 1,879 ids on both sides (id sets equal).

| measure | result |
|---|---|
| rows compared | 1,879 of 1,879 |
| max abs logit delta, all 25 heads | 3.25e-4 |
| verdict disagreements per head, all 25 heads, including stance and the eight new heads | **0 each** |
| class disagreements under composition 2a, all 11 classes | **0 each** |
| rows whose composed class set differs | 0 |
| rows whose 2a classes change when the eight new heads are removed from the verdict | 0 |

Full per-head and per-class counts (served positives, training-side positives, disagreements) are in `parity-s127-val.json`.

## Latency on the box CPU (8 vCPU Intel Xeon, 8 ORT threads, batch 1, spinning off; the box is shared, load average about 5 during the length run)

- **The 1,879 validation rows, per-request `evaluate()` wall time:** median 84.5 ms, p95 386.9 ms, mean 141.4 ms, max 795.5 ms.
- **The pinned length set** `pinned-lengths-v1.jsonl` `6ad799d2…` (benign, unlabeled; the same set the live model was benchmarked on):

| tokens | median ms | p95 ms |
|---|---|---|
| 50 | 113.8 | 134.5 |
| 200 | 283.8 | 314.5 |
| 500 | 733.2 | 839.3 |
| 1000 | 1,589.6 | 2,050.9 |

- **Load:** verify 1.46 s, session load 4.94 s, Node RSS 2,441 MB.
- **For reference only, not a same-host head-to-head:** live avg-f05-s14 measured 500-token medians of 669.5 to 684 ms on the demo host in October. The 25-head graph has the same encoder, so the eight extra heads are a small share of the cost. The R-82-era ship check was 1,000 ms at 500 tokens.

## What in the serving path assumes 17 heads

Nothing in the runtime blocks a 25-head bundle: `LayaSharedLocalEvaluator` takes the head count from the pins and checks graph rows against `heads.order.length`, and it loaded and ran this bundle unchanged. These places do assume 17:

1. `export_onnx_shared.py` hard-codes `"outputs": ["logits [1,17,5]"]` in the `.meta.json` it writes, and its docstring says 17. The s127 meta file therefore says `[1,17,5]`, which is wrong. The pins file has the correct `[1, 25, 5]`. This is cosmetic, but a reader of the meta file would be misled.
2. **Composition 2a, and the flags the site shows, cover only the 17 original primitives.** The eight new heads are decoded into `lastPass.primitives` and the daemon log line, but no API field or UI element shows them. The site would show none of the new heads unless the daemon and UI carry them. The item 2 draft adds this.
3. `tools/evaluator-training/laya-shared/common_shared.py` on main accepts only the 17-question canonical sha. The Python reference path of the cross-path test (`python_ref_shared.py` through `vps_shared_node.sh`) cannot load the v10 questions without the head-extension copy (`phase3/headext/pack/common_shared.py`).
4. `vps_shared_node.sh` defaults to the 17-head A570 pins and hard-codes composition `airp-v0.5.0.json`, not 2a. `smoke10.mjs` expectations and the DEMO-SWITCH-RUNBOOK constants are for avg-f05-s14. A dev deploy of s127 needs its own identity and smoke constants: the ONNX, pins and MANIFEST shas above, and the parity file here as the reference.
5. Comments and docstrings that say 17: `laya-shared-evaluator.ts` header, `core/src/monitor/evaluator-config.ts` line 60, `laya-shared/shared_model.py` and `train_shared.py`.
6. Memory: one more evaluator process or session of about 2.4 GB on the demo host, which already runs two daemons of about 2.5 to 2.9 GB each on 15 GiB.

## Files here

`NOTE.md`, `pins-avg-hx-s127-ge2.0-fp32.pins.json`, `laya-shared.onnx.meta.json`, `BUNDLE.sha256`, `INPUTS-OUTPUTS.sha256` (inputs and per-row outputs kept on the box at `/workspace/r83-work/`), `parity-s127-val.json`, `s127-val-node-summary.json`, `s127-lengths-summary.json`, `make_suite.py`, `make_pins.py`, `parity_compare.mjs`.

**Cumulative GPU spend: $76.979.** The VPS ledger `SPEND-LEDGER.tsv` is unchanged at 101 lines, `b7fb3d53c5b58147c22be581d6620562687f30ba99c8cfcb4d77330a88dcd98c`, the same as after hx-t30. RunPod `myself.pods` is `[]`.
