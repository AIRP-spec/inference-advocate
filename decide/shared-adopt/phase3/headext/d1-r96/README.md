# R-96 draft: D1 training without a network volume

R-97 fix commit: `--cap-usd` accepts exactly $1.50 (brief 3.7), the stop-and-report line is $95 and is an abort (R-69), the ledger row names the D1 pack, `pack/pod_pipeline_hx_d1.sh` is mode 755 again, and `headext/HEADEXT-PINS-D1.json` pins `headext_pod_train_d1.py`, `pack/pod_pipeline_hx_d1.sh` and `tests/test_d1_local_disk.py`. `HEADEXT-PINS.json` is unchanged. `precheck` and `precheck_attach` check both pin files.

The cycle-7 driver `headext/headext_pod_train.py` cannot run without a network volume: it requires `--volume-id`, attaches that volume, checks its mount, and requires a volume-write marker for each seed. The cycle-7 pipeline `headext/pack/pod_pipeline_hx.sh` already trains under `/root/hx/` and skips its extra volume copy when `VOL` is unset, but then it does not emit the marker the driver requires. Because D1 declares that no network volume will be created, the separate draft copies `headext/headext_pod_train_d1.py` and `headext/pack/pod_pipeline_hx_d1.sh` create a disk-only pod, write and verify outputs under `/root/hx/`, and copy them to `/workspace/headext-train/demo-d1/hx-sNNN/` and the Nepal VPS `/root/primitives-evaluator/headext-20261102/train-demo-d1/hx-sNNN/`, retrying until both copies pass `sha256sum -c` for `SHA256SUMS` and `SHA256SUMS.weights`; failures trigger a bounded attempt to archive whatever remains before termination, and the training recipe is unchanged.

## Evidence checked

- All five cycle-7 pods hx-t26 through hx-t30 recorded driver SHA-256 `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403`, identical to the current `headext/headext_pod_train.py`.
- The cycle-7 pack `/workspace/headext-c6/stage-r46/train-pack-v10i.tgz` (tgz SHA-256 `f28e0d3f44b9fd51ffdc705eff5fa58cc8bf4dac7bb126a5b44e712373a50d7e`) contains a pipeline identical to `headext/pack/pod_pipeline_hx.sh`, SHA-256 `115bd9a73b59810753eff14b8a04a1ed2d6f8c6f3e092ae0f036b5a22046a866`.
- Local and remote-tracking branches containing these two files have the same versions. Older copies and the historical t22 driver also depend on the volume. No later driver copy with no-volume support was found. Shared helpers `headext_pod_a25.py` and `pod_guard.py` add no volume dependency.
- The original files and `headext/HEADEXT-PINS.json` are unchanged, preserving the historical pinned cycle-7 code.

## Use after review only

`no-volume.patch` is the diff from each cycle-7 file to its D1 copy, regenerated after the R-97 fixes. R-97 releases the D1 driver and pipeline for use at the fix commit, provided that commit stays confined to R-97 instructions 1a to 1f. Release is not launch: no pod before Justin signs and approves the two caps, the labeled set, the seeded reviewer read, and the pre-pod check.

When a future D1 pack is built, place `pack/pod_pipeline_hx_d1.sh` in that pack as `pod_pipeline_hx.sh`, with updated pack checksums. The D1 driver refuses any other pipeline. Use a distinct pod name for each seed, for example `--name hx-d1-s130 --seeds 130`. The draft enforces one seed per pod and a cap of exactly $1.50. It aborts before a pod if cumulative GPU plus that cap would pass the $95 stop-and-report line (R-69). The $100 ceiling is unchanged.

The existing signed-commit precheck still looks at `plan/phase3-recipe-stability`; it was not loosened. The D1 pins are in `headext/HEADEXT-PINS-D1.json`. Launch still waits for Justin's signature. The existing pipeline still removes its own completed intermediate `ck/` directory on the pod, as in cycle 7.

If archive verification still fails after retries, the driver records the failure and terminates the pod to avoid continued billing; this applies to failures as well, within the existing 15-minute failure rule.

## Local checks

`python3 -B headext/tests/test_d1_local_disk.py` runs twelve offline tests with stubbed modules and temporary directories. Python syntax parsing and `bash -n` also pass. Neither the driver nor the controller was run against RunPod.
