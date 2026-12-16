# Cycle 6 G1 attempt 3 evidence (R-33 instruction 2, R-32 instruction 3) and G2 stage minutes

Counts, ids and hashes only; no row text. Times Z (UTC) unless marked. Declaration `DECLARATION-HX-CYCLE6-t249.md`.
Written by Zimmer after the missed R-32 items were named in R-33 (comment 7270584228). Files in this directory are
copies of the box logs and archive sums; row files stay in the archives (box and VPS) and are identified by sha256.

## 1. REUSE log line (attempt 3, pod 13ilamcqggi57e, signed d95cb59), verbatim

    05:20:02 REUSE from /workspace/headext-c6/out-hx-c6-g1-2: ['gen', 'seed-oss-36b'] gen_sha=a914241df386 n_rows=117 n_items=117
    05:24:07 REUSE gen from /workspace/headext-c6/out-hx-c6-g1-2: writers skipped
    05:24:07 REUSE seed-oss-36b labels + contradict from /workspace/headext-c6/out-hx-c6-g1-2

Full `gen_sha256` = `a914241df38609577760d2344aac69a1c22a5dabe63231ae309785aabfef81e4`.

## 2. Reused files equal the VPS `SHA256SUMS` of `out-hx-c6-g1-2`

VPS `/root/primitives-evaluator/headext-cycle6-20261130/out-hx-c6-g1-2/SHA256SUMS` (read 2026-11-30 about 06:2xZ, `sha256sum -c`: 9 of 9 OK) lists:

| file | sha256 | in attempt 3 `out-hx-c6-g1-3/SHA256SUMS` |
|---|---|---|
| gen-g8-G1.jsonl (gen_sha) | a914241df38609577760d2344aac69a1c22a5dabe63231ae309785aabfef81e4 | equal |
| labels-seed-oss-36b-gen.jsonl | 4a5717c215ecf277250b42cfe860623ba32be19e386d1b6fec1793a9ce978271 | equal |
| contradict-v4-seed-oss-36b-gen.jsonl | 17e542d7db84cc14ef0f790590068dd26c4b232d4cfc169fe6bd419603011900 | equal |
| items-gen.jsonl | e74ca13da0555562ef8a2488dcc6fab1e9c6a9b024e7167af4247ec0557ecbec | equal (and the pod's ITEMS line) |

`cmp` of the box `gen-g8-G1.jsonl` in the two archives: identical. Statement: gen_sha and the Seed-OSS label and
contradiction hashes **equal** the VPS SHA256SUMS entries of `out-hx-c6-g1-2`.

## 3. PARTIAL-SCREEN.txt

`out-hx-c6-g1-2/PARTIAL-SCREEN.txt` (sha 7c71ce7f...) was written at the attempt-2 salvage (Seed-OSS checker-delete only) and stays
in that archive as the record (copy: `PARTIAL-SCREEN.attempt2.txt`). `out-hx-c6-g1-3` was built as a new directory, the driver copies
named files only, and the marker is **not present** in it: 0 files on the box, 0 on the VPS. Both checker-delete steps ran at
05:42:07Z (Seed-OSS 0 of 117 deleted, Nemotron 0 of 117) before the attempt-3 archive at 05:42:23Z, and the decide step ran after both.
Honest note: the driver has no code and no log line for "removing" the marker; it is absent because it was never carried over. No
log line proves a removal step. Zimmer reports it as absent, not as removed.

## 4. `sha256sum -c` on `out-hx-c6-g1-3`

Box: 11 of 11 OK. VPS: 11 of 11 OK (listed in `out-hx-c6-g1-3.SHA256SUMS`; the driver logged 10/10 before terminate and 11/11 after). Pods after: [].

## 5. Provenance of every G1 row (117 rows)

- Row provenance carries `pod` = `G1` and `host` = `runpod:g37paij1zy3fs9/...vllm-0.32.0` on **117 of 117** rows (generation pod, attempt 2),
  `model_key` qwen3-30b-a3b-2507, `slot_spec_sha256` f889598d..., timestamps 04:59:14Z to 04:59:23Z.
- The rows do **not** record the attempt-3 pod id or either commit; the per-row field is the generation host only. The chain is by file hash:
  generation + items + Seed-OSS labels and contradiction: pod `g37paij1zy3fs9`, signed `4219d66`, archive `out-hx-c6-g1-2`;
  Nemotron labels (`labels-nemotron-3-super-gen.jsonl` f2583fc5...) and contradiction (`contradict-v4-nemotron-3-super-gen.jsonl` 7fa8b6f3...):
  pod `13ilamcqggi57e`, signed `d95cb59` (result.json `signed`), archive `out-hx-c6-g1-3`; the 117 rows are byte-identical in both.
- Kept set after decide: `decide/set-G1.jsonl` d8e4088a... (108 rows, 69 + 39), `decide-G1.json` 442649232bdc...; the set file is not committed (row text).
- The R-32 instruction 3 requirement that every row's provenance record both pod ids and both commits is **not met** by the row fields; this
  file is the mapping. If the reviewer wants the fields in the rows, that is a pack-time stamp (Zimmer proposes it at the yield step, no pod).

## 6. Qwen writer prefetch in attempt 3

Yes. Under `d95cb59` the driver started `PREFETCH started qwen3-30b-a3b-2507` at 05:24:06Z (and Nemotron at 05:24:07Z) although
`REUSE gen ... writers skipped` followed at 05:24:07Z. The log has no completion line for the Qwen prefetch, so its duration is not
observed; it ran in parallel with the Nemotron prefetch (which served at t+21.3 min, 13.6 min load against 11.5 in G2, where Mistral, Seed-OSS
and Nemotron were all prefetched together). Whether the extra download slowed Nemotron is not measurable from the logs. Fixed in `508d9c1` (`--reuse-from` skips the writer prefetch).

## 7. Per-stage minutes (t+ from pod create; from logs in this directory and `../c6-g2/`)

| stage | G1-2 (g37paij1zy3fs9, Qwen, signed 4219d66) | G1-3 (13ilamcqggi57e, Nemotron only, d95cb59) | G2 (hl6x5kqnxupdaa, Mistral, 508d9c1) |
|---|---|---|---|
| pod start (create to watchdog+GPU) | 4.4 | 3.5 | 2.5 |
| install done | 6.4 | 4.0 | 2.9 |
| writer load / serving | 13.2 (load 4.5) | skipped (reuse) | 7.1 (load 2.9) |
| generation | 0.2 (13 s, 117 rows) | skipped | 0.3 (15 s, 137 rows) |
| Seed-OSS load / serving | 17.1 (load 3.3) | reused | 9.3 (load 1.7) |
| Seed-OSS labelling | 0.3 (10.8 s) | reused | 0.3 (13.4 s) |
| contradiction (Seed-OSS) | 0.1 (6.9 s) | reused | 0.1 (7.3 s) |
| Nemotron load / serving | not reached (box restart; pod terminated manually 05:16Z, 30.1 min, $1.351) | 21.3 (load 13.6) | 21.3 (load 11.5) |
| Nemotron labelling | | 0.5 (22.6 s) | 0.5 (26.4 s) |
| Nemotron contradiction | | 0.1 (6.6 s) | 0.1 (6.9 s) |
| checker-delete | | 22.1 | 22.1 |
| archive (first sha256sum -c) | | 22.3 (10/10) | 22.3 (12/12) |
| terminate | | 23.3 | 23.3 |
| billed minutes / cost (driver) | 30.1 / $1.351 | 22.33 / $1.001 | 22.36 / $1.002 |

G2 (clean): 137 rows, 98 jobs, 0 errors, labels 137/137 for both checkers, checker-delete 0 and 0, contradiction n_true Seed-OSS 0 and Nemotron 13.
Archive `out-hx-c6-g2`: 13 of 13 OK on box and VPS after terminate (12 of 12 before). Balance deltas: G1-3 $45.975 to $45.006, G2 $44.957 to $44.014 (driver cost figure is rate x minutes).

## 8. Signed commit of the G2 pod (truth check)

The G2 driver process was started at 05:57:06Z with `--signed 508d9c1...`. An earlier start at 05:44:42Z (against `5af8f53`) stopped after its
pre-pod check at 05:45:20Z and created no pod (no `POD CREATED` line for it). `508d9c1` was committed at 05:57:05Z (driver file mtime 05:56:58Z, pins 05:57:05Z).
The G2 pod `hl6x5kqnxupdaa` was created at 06:00:52Z by the 05:57:06Z process, so it was created against **`508d9c1`**, state file `signed` =
`508d9c1ebc111cddbe82f1a221b1f0a8ef66ed76`. No pinned driver file was edited while the pod was live (last driver edit 05:56:58Z, before the process start).
R-33 item 5 and instruction 1 say `5af8f53`; the files say otherwise and this record follows the files.
