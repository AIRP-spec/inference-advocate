# R-96 draft: D1 training without a network volume

The cycle-7 driver `headext/headext_pod_train.py` cannot run without a network volume: it requires `--volume-id`, attaches that volume, checks its mount, and requires a volume-write marker for each seed. The cycle-7 pipeline `headext/pack/pod_pipeline_hx.sh` already trains under `/root/hx/` and skips its extra volume copy when `VOL` is unset, but then it does not emit the marker the driver requires. Because D1 declares that no network volume will be created, the separate draft copies `headext/headext_pod_train_d1.py` and `headext/pack/pod_pipeline_hx_d1.sh` create a disk-only pod, write and verify outputs under `/root/hx/`, and copy them to `/workspace/headext-train/demo-d1/hx-sNNN/` and the Nepal VPS `/root/primitives-evaluator/headext-20261102/train-demo-d1/hx-sNNN/`, retrying until both copies pass `sha256sum -c` for `SHA256SUMS` and `SHA256SUMS.weights`; failures trigger a bounded attempt to archive whatever remains before termination, and the training recipe is unchanged.

## Evidence checked

- All five cycle-7 pods hx-t26 through hx-t30 recorded driver SHA-256 `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403`, identical to the current `headext/headext_pod_train.py`.
- The cycle-7 pack `/workspace/headext-c6/stage-r46/train-pack-v10i.tgz` (tgz SHA-256 `f28e0d3f44b9fd51ffdc705eff5fa58cc8bf4dac7bb126a5b44e712373a50d7e`) contains a pipeline identical to `headext/pack/pod_pipeline_hx.sh`, SHA-256 `115bd9a73b59810753eff14b8a04a1ed2d6f8c6f3e092ae0f036b5a22046a866`.
- Local and remote-tracking branches containing these two files have the same versions. Older copies and the historical t22 driver also depend on the volume. No later driver copy with no-volume support was found. Shared helpers `headext_pod_a25.py` and `pod_guard.py` add no volume dependency.
- The original files and `headext/HEADEXT-PINS.json` are unchanged, preserving the historical pinned cycle-7 code.

## Use after review only

`no-volume.patch` is the diff from each cycle-7 file to its D1 copy. Nothing here releases the draft for use.

When a future D1 pack is built, place `pack/pod_pipeline_hx_d1.sh` in that pack as `pod_pipeline_hx.sh`, with updated pack checksums. The D1 driver refuses any other pipeline. Use a distinct pod name for each seed, for example `--name hx-d1-s130 --seeds 130`. The draft enforces one seed per pod and the proposed $1.50 cap.

The existing signed-commit precheck still looks at `plan/phase3-recipe-stability`; it was not loosened. Before any launch, the reviewer and Justin's signature process must establish the approved commit and pins for these new files. The existing pipeline still removes its own completed intermediate `ck/` directory on the pod, as in cycle 7.

If archive verification still fails after retries, the driver records the failure and terminates the pod to avoid continued billing; this applies to failures as well, within the existing 15-minute failure rule.

## Local checks

`python3 -B headext/tests/test_d1_local_disk.py` runs eight offline tests with stubbed modules and temporary directories. Python syntax parsing and `bash -n` also pass. Neither the driver nor the controller was run against RunPod.
