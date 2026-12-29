# Plan (NOT launched): one short pod to inspect s113 on volume jq8pseh4f0 and copy it if complete

Prepared 2026-12-16 NPT. $0 so far. **No pod created.** Needs the reviewer's ruling, and a spend approval if the reviewer treats it as outside the declared sequence.

## Goal
Find out whether s113 finished on the network volume, and if it did, archive it. That avoids retraining s113.

## Pod
- On-demand SECURE (`podFindAndDeployOnDemand`), EU-RO-1, network volume `jq8pseh4f0` mounted at `/vol`. The same create path and A32 on-demand check as the training driver.
- GPU: the RTX 4090 at $0.89/h, as in hx-t21/hx-t22. A CPU pod in EU-RO-1 would be cheaper, but the declared training path is the 4090, so the reviewer decides.
- **Read-only:** RunPod offers no read-only network-volume mount; the mount options are only volumeId and path. The read-only intent is enforced by the procedure instead:
  - the pod runs no pipeline and no training;
  - it writes nothing under `/vol`;
  - it only reads, lists and tars `/vol/hx-t22/hx-s113` to stdout;
  - nothing is deleted.
- Driver: **none of the pinned training driver is reused for writes.** Use a manual, logged sequence, or a small read-only script kept outside the pinned files, with the box watchdog and the in-pod `wd.sh` both set to the cap.

## Steps on the pod
1. `ls -la /vol /vol/hx-t22`; `df -h /vol`. Record the listing: which seed dirs exist, and sizes.
2. If `/vol/hx-t22/hx-s113` exists:
   - check for `MANIFEST.sha256`;
   - `(cd /vol/hx-t22/hx-s113 && sha256sum -c --quiet out/hx-s113.sha256 && cd keep && sha256sum -c --quiet hx-s113-final.sha256)`;
   - `sha256sum -c MANIFEST.sha256`;
   - check `logs/training-meta-hx-s113.json` exists and read `global_steps` 1208, `skipped_nonfinite` 0;
   - check `out/avg-meta/avg-hx-s113-ge2.0.average-meta.json` has 5 sources.
3. Also list `/vol/hx-t22/hx-s112` and verify its manifest, as a cross-check against the VPS copy.
4. If s113 is complete: `tar cf - -C /vol/hx-t22 hx-s113 | ssh box tar xf -` into `/workspace/headext-train/hx-t22/out/`, verify on the box with `sha256sum -c`, then push to the VPS `train-hx-t22/hx-s113` and verify with `sha256sum -c` for `SHA256SUMS` and `SHA256SUMS.weights`. The box-to-VPS leg can run after terminate, from the box copy.
5. Also pull the volume copy of any `pipe.log`, if one exists, to learn why s113 stopped.
6. Terminate. Archive the pod logs. Write the ledger row with the cost.

## Complete means
All of these hold: `MANIFEST.sha256` present and passing; both sha files pass; `keep/hx-s113-final` and `keep/avg-hx-s113-ge2.0` present; training meta present.
If s113 is absent or incomplete, nothing is copied, and s113 must be retrained (a separate ruling).

## Cost and cap
- Expected: 10–20 min including start, checks and a ~1.7 GB copy. At $0.89/h that is **$0.15–0.30**. The VPS leg is slow right now (~1 MB/s under VPS IO pressure), but it runs from the box after terminate.
- **Cap: $0.50** (~33 min at $0.89/h), set with `--cap-usd 0.5`. This is below the $1.50 floor, which applies to training pods two to five; this is not a training pod. If the reviewer wants the $1.50 floor applied anyway, the cap is $1.50 (~101 min).
- Watchdogs: the box watchdog, the in-pod `wd.sh`, and PodGuard, all at the cap. With the prepared fix, a late `gone_at` bills by the balance delta.
- Budget after this pod, at the cap: recorded basis $79.07 + $0.50 = $79.57, or balance basis ~$71.94. Both are under $85.

## Pre-pod check list
- [ ] Reviewer ruling allows this pod (and names the cap).
- [ ] No other session or driver is running in `/workspace/wt-p3`; pods by GraphQL `[]`.
- [ ] Fresh balance read; balance − cap ≥ $10.
- [ ] Cumulative + cap < $85 on the basis the reviewer names.
- [ ] Signed commit on the remote (`git ls-remote`); worktree clean apart from the known tracked `primitives/out` deletions.
- [ ] Pins OK.
- [ ] On-demand SECURE confirmed after create (`podType` RESERVED, `secureCloud` True); terminate at once if not.
- [ ] Volume `jq8pseh4f0` attached; `/vol` is a mountpoint.
- [ ] Box disk free ≥ 5 GB; VPS free space checked.
- [ ] Box watchdog started with the deadline; in-pod `wd.sh` running.
- [ ] Ledger row and evidence dir `headext/evidence/t22-s113-inspect/` planned.
