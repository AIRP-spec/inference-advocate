# s113 copy pod (R-52 instruction 2), 2026-12-16

Pod `pab7urodalsuf6`, name `hx-t22-s113-copy`, RTX 4090, on-demand SECURE (A32: `podType=RESERVED secureCloud=True`), EU-RO-1, `jq8pseh4f0` at `/vol` (fuse). $0.89/h.
Create attempt 1 at 18:30:44Z failed on supply ("no longer any instances available", nothing created, nothing billed); attempt 2 created the pod at 18:31:45Z. Terminated, gone at 18:34:34Z. **2.8 min**. Cap $1.50 (deadline 20:12:53Z).
Balance $28.7197 before and $28.7197 at the post-terminate read (charge not yet posted); $28.6793 at 18:44Z. Cost recorded **$0.042** (rate x 2.8 min) against $1.50. Pods by GraphQL after terminate: `[]`.
Signed `6c975a85`. Box watchdog `/workspace/v3collect/watchdog.py` sha256 `c2478f67…`. Controller `copy_s113.py` (here, committed before the pod at `6c975a8`), on-disk sha256 `c6f05f01…`; diff against the inspection controller: `controller-vs-inspect.diff`.

## (a) Listing
Recursive listing of `/vol/hx-t22`: 133 entries, identical to the inspection `a-listing.txt` (`a-listing.txt`).

## (b) Criteria for `/vol/hx-t22/hx-s113`
| criterion | result |
|---|---|
| `MANIFEST.sha256` present and passing | PRESENT; 41 lines; 0 failures; MANIFEST_PASS (`c48bffd5…`) |
| `out/hx-s113.sha256` passing | OUT_SHA_PASS (26 lines) |
| `keep/hx-s113-final.sha256` passing | KEEP_SHA_PASS (13 lines) |
| `out/raw-avg/hx-s113/.done` present | DONE_PRESENT |
| training meta `global_steps` 1208 | 1208 |
| training meta `skipped_nonfinite` 0 | 0 |
| avg-meta five members | 5 (steps 604, 755, 906, 1057, 1208) |
| file-name set equal to s112's 41 VOL_OK names, seed id normalised to `sNNN` | TRUE (41 names; literal comparison False, as expected) |

All eight hold.

## (c) Copy
`tar cf - --exclude=./MANIFEST.sha256 --exclude=MANIFEST.sha256 .` of `/vol/hx-t22/hx-s113` to box `/workspace/headext-train/hx-t22/out/hx-s113/`, rc 0: 41 files, `MANIFEST.sha256` not in the seed directory. `MANIFEST.sha256` copied to this directory as `MANIFEST-hx-s113.sha256` (41 lines, sha `c48bffd5…`).

## (d) Box checks
Manifest check from inside the seed directory: 41 of 41 OK, 0 not OK (`d-box-manifest-check.txt`). `sha256sum -c --quiet out/hx-s113.sha256` PASS (26 lines); `keep/hx-s113-final.sha256` PASS (13 lines). `box-checks.txt`.

## (e) Sums
`SHA256SUMS` 27 lines, `SHA256SUMS.weights` 14 lines, written by the driver's rule (`SHA256SUMS.hx-s113`, `SHA256SUMS.weights.hx-s113`). Name sets equal to the committed `SHA256SUMS.hx-s112` and `SHA256SUMS.weights.hx-s112` after seed-id normalisation: both true.

## (f) Re-listing
`a2-listing-after.txt`: 133 entries, identical to (a). No write or deletion under `/vol`.

## (g) Terminate and ledger
Terminate by GraphQL; `pods []`. Ledger row (VPS `SPEND-LEDGER.tsv`, own row), `ledger-row.tsv`:
```
hx-t22-s113-copy	pab7urodalsuf6	NVIDIA GeForce RTX 4090	0.89	2026-12-16T18:31:45+0000	2026-12-16T18:34:38+0000	28.720	28.720	0.042	headext s113 copy pod (R-52 instruction 2; read-only on vol jq8pseh4f0); s113_copied_box_verified:True; error:False
```
Recorded cumulative after this row: $79.088 + $0.042 = **$79.130**.

## VPS archive ($0, from the box copy, 18:36:36Z to 18:44:14Z)
VPS `/root/primitives-evaluator/headext-20261102/train-hx-t22/hx-s113` created with `mkdir -p`; everything except `keep/` with `SHA256SUMS`, then `keep/` with `SHA256SUMS.weights`. On the VPS: `SHA256SUMS` 27 of 27 OK, `SHA256SUMS.weights` 14 of 14 OK, manifest check from the VPS copy against `MANIFEST-hx-s113.sha256` (placed at VPS `/tmp/r52-MANIFEST-hx-s113.sha256`, left there) 41 of 41 OK; 43 files, 1,740,842,330 bytes. `vps-archive-check.txt`, script `vps_archive_s113.sh`.

**s113 archived clean on volume, box and VPS.** No stop condition hit.

Cap note for this pod kind (record only; no further pod of this kind planned): observed $0.042; 1.5 x $0.042 = $0.06, so the $1.50 floor would bind.
