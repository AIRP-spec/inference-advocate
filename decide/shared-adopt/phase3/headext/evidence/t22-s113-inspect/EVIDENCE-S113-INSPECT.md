# s113 inspection pod (R-51 instruction 2), 2026-12-16

Pod `qz2zh4dfk8zm61`, name `hx-t22-s113-inspect`, RTX 4090, on-demand SECURE (A32: `podType=RESERVED secureCloud=True`), EU-RO-1, `jq8pseh4f0` at `/vol` (`mfs#euro.runpod.net:9421[/networkvolumes/jq8pseh4f0] fuse`, mount options `rw`), $0.89/h.
Created 17:36:11Z; terminated, gone at 17:37:24Z; 1.2 min. Cap $1.50 (deadline 19:17:18Z). Balance 28.7489 -> 28.7489 (the charge had not posted at the read). Cost recorded $0.018 (rate x 1.2 min). Pods by GraphQL after terminate: `[]`.
Signed `43877e67`. Box watchdog `/workspace/v3collect/watchdog.py` sha256 `c2478f67…` (prepared fix). Controller `inspect_s113.py` (here), outside the repo.

## (a) Listing
`/vol/hx-t22` holds `hx-s112` (mtime 2026-12-01 12:58 UTC) and `hx-s113` (mtime 2026-12-01 13:43 UTC). `/vol/hx-t22` itself mtime 13:39 UTC. s113: 42 files (41 + `MANIFEST.sha256`), 1,786,174,290 bytes. Latest s113 file mtimes 13:43 UTC (`MANIFEST.sha256`). Full listing with sizes and mtimes: `a-listing.txt`. Re-listing after the steps identical: `a2-listing-after.txt`.

## (b) Criteria for `/vol/hx-t22/hx-s113`
| criterion | result |
|---|---|
| `MANIFEST.sha256` present and passing | PRESENT; 41 lines; 0 failures; MANIFEST_PASS (`c48bffd5…`) |
| `out/hx-s113.sha256` passing | OUT_SHA_PASS (26 lines) |
| `keep/hx-s113-final.sha256` passing | KEEP_SHA_PASS (13 lines) |
| `out/raw-avg/hx-s113/.done` present | DONE_PRESENT |
| training meta `global_steps` 1208 | 1208 |
| training meta `skipped_nonfinite` 0 | 0 |
| avg-meta five members | 5 (epochs 2.0, 2.5, 3.0, 3.5, 4.0; steps 604..1208) |
| file-name set equal to s112's 41 VOL_OK names | **recorded FALSE by the controller; see below** |

Other meta: seed 113, epochs 4.0, batch 8, grad_accum 4, steps_per_epoch 302, lr 2e-05 / 1e-4, cosine, eager, 17 + 8 heads, head_init_seed 7, init_head_sha256_base `10a35c79…`, init_head_sha256 `0a85cc3b…`, n_train_items 9653, wall_time_sec 1616.2.

**Name-set criterion, controller miss.** The controller compared the literal paths, which carry the seed id (`hx-s113` against `hx-s112`), so all 41 names differed by that id alone and the criterion was recorded as false. With the seed id normalised (`s113`/`s112` -> `sNNN`), the two 41-name sets are identical (`name-set-normalized.diff` is empty; `s113-names.txt`, `s112-41-names.txt`). Because the controller recorded it false, (e) was skipped and s113 was not copied.

## (c) s112 cross-check
`MANIFEST.sha256` 41 lines, sha `0ad975d0…` (equals the hx-t22 `VOL_OK_hx-s112` line); S112_MANIFEST_PASS; S112_SHA_FILES_PASS.

## (d) Pod-side logs
None: no `pipe.log`, `wd.log` or other log under `/vol`, `/vol/hx-t22` or the seed dirs beyond the per-seed training logs; `/root/hx` does not exist on this pod.

## (e) Copy
Skipped (controller recorded the name-set criterion false). Nothing copied; no `SHA256SUMS` written; no VPS leg.

## (f) In-pod wd.log
`/root/wd.log` empty (0 bytes); `wd.sh` = `sleep 5993` then `runpodctl remove pod $RUNPOD_POD_ID`.

## Read-only
Recursive listing of `/vol/hx-t22` before and after the steps identical (names, sizes, mtimes). No write or deletion under `/vol` by the controller's commands (all reads, `sha256sum -c`, listings).

## (g) Ledger row (VPS `SPEND-LEDGER.tsv`, own row)
```
hx-t22-s113-inspect	qz2zh4dfk8zm61	NVIDIA GeForce RTX 4090	0.89	2026-12-16T17:36:11+0000	2026-12-16T17:37:27+0000	28.749	28.749	0.018	headext s113 inspection pod (R-51 instruction 2; read-only on vol jq8pseh4f0); s113_copied:False; error:False
```
Recorded cumulative after this row: $79.070 + $0.018 = $79.088.
