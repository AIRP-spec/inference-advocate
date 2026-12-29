# Close-out storage record

Written under R-80 (PR #35 comment 8170405327). Both RunPod network volumes are deleted. The Nepal VPS archives, certification prediction files, sealed sets, reserve and live weights were not changed. No pod was started for these deletions. All times are NPT (Asia/Kathmandu, UTC+5:45).

## 1. Retained archives on the Nepal VPS

Checked on 2026-12-29 before deleting `jq8pseh4f0` and again at about 10:45 NPT before deleting `rmn62wuuzx`, with the same results.

| Seed | VPS archive | `SHA256SUMS` | `SHA256SUMS.weights` | Averaged artifact |
|---|---|---|---|---|
| s104 | `/root/primitives-evaluator/headext-20261102/train-hx-t18/hx-s104` | 29/29 OK | 8 OK, 6 missing | `keep/avg-hx-s104-ge2.0/model.safetensors`: `0817e4d7655c701c300d54783c0d74d5e15c18416a454b44926246cf7f04aec7` |
| s127 | `/root/primitives-evaluator/headext-20261102/train-hx-t29/hx-s127` | 27/27 OK | 14/14 OK | `keep/avg-hx-s127-ge2.0/model.safetensors`: `f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e` |

Both archives contain `keep/`, `logs/` and `out/` directories. Excluding the two checksum lists themselves, s104 has 37 files and s127 has all 41 listed files.

The six missing s104 files are permanently gone:

- `keep/hx-s104-final/encoder/config.json`
- `keep/hx-s104-final/model.safetensors`
- `keep/hx-s104-final/shared_config.json`
- `keep/hx-s104-final/tokenizer/special_tokens_map.json`
- `keep/hx-s104-final/tokenizer/tokenizer.json`
- `keep/hx-s104-final/tokenizer/tokenizer_config.json`

They were deleted from the VPS in the approved Tier 3 cleanup on 2026-12-23. The RunPod copies in `/vol/hx-t16/hx-s104` and `/vol/hx-t18/hx-s104` had been deleted in hx-t17 and hx-t21. After Justin asked on card t258s1757 at 07:17 NPT on 2026-12-29 to try to restore them (comment 8170563264), no copy was found on the box or the VPS (comment 8171521355).

Justin decided how to treat s104 at 08:11 NPT on 2026-12-29, card t258s1767 (comment 8171696584), verbatim:

> Count s104 as verified on the intact averaged artifact (0817e4d7…) and SHA256SUMS 29/29, noting the six final-checkpoint files are permanently gone; then ask me about deleting the volumes

## 2. Justin's deletion approvals

2026-12-29 09:01 NPT, message t260u (comment 8172769341), agreeing to delete `jq8pseh4f0` and to compare `rmn62wuuzx` against backups before any decision on it, verbatim:

> Agreed.

2026-12-29 10:44 NPT, card t260s1787, answering "Delete rmn62wuuzx too?" (comment 8174882384), verbatim:

> Delete rmn62wuuzx; the only unique files are regenerable preprocessing outputs and a cache

## 3. Deleted volumes

Before each deletion, RunPod reported no pods and no serverless endpoints. Both deletions used `DELETE https://api.runpod.io/v2/network-volumes/{id}`. The older REST v1 host had failed with TLS errors when checked before the first deletion.

| Volume | Name | Size | Datacenter | Deleted | API response |
|---|---|---:|---|---|---|
| `jq8pseh4f0` | `airp-hx-train` | 60 GB | EU-RO-1 | 2026-12-29 09:04:41 NPT | HTTP 204, empty body |
| `rmn62wuuzx` | `airp-f05` | 40 GB | EU-RO-1 | 2026-12-29 10:46:19 NPT | HTTP 204, empty body |

After the first deletion, only `rmn62wuuzx` remained. After the second, both GraphQL and REST v2 (HTTP 200) returned an empty volume list.

`jq8pseh4f0` held training copies from the failed head-extension cycles, seeds s110–s129. The last recorded pod on it, hx-t30, reported 30 GB used of 60 GB at its start, then verified 41 files each for hx-s128 and hx-s129. No complete final file count for that volume is recorded here. Before deletion, the box had two model-weight files for each seed s110–s129, and s127 was fully verified on the VPS.

### Balance and hourly draw

| Point | Balance | Reported draw |
|---|---|---|
| Before deleting `jq8pseh4f0` | $19.4847 | $0.013/h |
| After deleting `jq8pseh4f0` | $19.4847 | $0.005/h |
| Before deleting `rmn62wuuzx` | $19.4797 | $0.005/h |
| After deleting `rmn62wuuzx` | $19.4797 | $0/h |

The two deletions cost $0. Cumulative GPU spend remains **$76.979**; the stop-and-report line is $95 and the ceiling is $100.

## 4. Comparison of `rmn62wuuzx` before deletion

The volume was named `airp-f05`, but later runs reused it. f05–f07 were pruned from it on 2026-10-18 and f08–f10 on 2026-10-20. Its recorded remaining contents were from P3-1, P3-2 and P3-3. During P3-3, 475 of the 619 P3-1 files were pruned. The last recorded use was the labeler-comparison pod on 2026-11-01, which copied the P3-3 weights to the VPS.

There was no live listing of the volume. The comparison reconstructed its contents from the three per-run manifests minus recorded deletions: **1,049 files**, about 26.58 GB for the 1,046 files whose sizes were known from backups. Each entry was compared by sha256 against freshly hashed backups.

| Run | Recorded files | Matching on Nepal VPS |
|---|---:|---:|
| P3-1 | 144 | 144 |
| P3-2 | 444 | 444 |
| P3-3 | 461 | 458 |
| Total | 1,049 | 1,046 |

- Nepal VPS: 1,046/1,049, mainly under `/root/primitives-evaluator/decide-2026-10-13/shared-adopt/`; P3-3 weights are in `p33/volume-weights/`. This includes all 31 `model.safetensors` files. `p33/pod_pipeline.sh` is on the VPS inside `p33/declaration/pre-pod-a3/pack-p33v9.tgz`. The three manifest files themselves are also on the VPS and the box.
- Box: 747/1,049.
- Hugging Face `AIRP-spec/airp-shared-primitives-modernbert-large`: 158/1,049, only shared tokenizer, configuration and composition files.

The per-file comparison is on the box at `/workspace/airp-volume-closeout/comparison.tsv`. An identical copy is stored here as `closeout-storage/comparison.tsv` (sha256 `bb5d86465abce3dec3f4c40f1a78e5b9f7ac0dee448078ddb5a6afba38c758a9`). It contains only paths, hashes and sizes, and also lists the three manifest files. The result was posted before deletion in comment 8172917872.

### Files not found elsewhere

- `p33/preprocessed-p33v9/train_items.pt`: preprocessed training inputs; size not recorded.
- `p33/preprocessed-p33v9/val_items.pt`: preprocessed validation inputs; size not recorded.
- `p33/preprocessed-p33v9/preprocess-meta.json`: preprocessing metadata; size not recorded.

These were derived files generated by `preprocess_shared.py`. The source `data-v9` files and that script are on the VPS, so they can likely be regenerated. Byte-identical regeneration was not verified.

### Files outside the per-run manifests

- `hf-cache/`: the Laya base-model download cache, about 2.3 GB when recorded on 2026-10-20. There is no per-file manifest of this cache.
- `pack-f05.tgz`: recorded at the volume root on 2026-10-20. The VPS has a file with the same name, `/root/primitives-evaluator/box-leftovers-20261103/decide/shared-adopt/work/pack-f05.tgz` (2,351,653 bytes, sha256 `31bfa8dc4569b4bbcdb9a474514d5a873cac6026b12cb2ce4b2dccf900dbf39f`). No volume-side hash or size was found to confirm that the two were identical.

The P3-3 manifest excluded `__pycache__`. Confidence is high for the recorded manifest files and moderate for the volume as a whole, because the volume itself was not listed immediately before deletion.
