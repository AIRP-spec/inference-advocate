# Mistral-Small-3.2 download stall: $0 diagnosis (t252s1627)

Justin, card t252s1627, 2026-11-30 21:03 NPT, verbatim:
> "Diagnose the Mistral download stall for $0 first (download-speed tests from the box and Nepal VPS, add byte-count logging at the bound), then report back before any pod."

No pod, no spend, nothing deleted. The only things removed were my own throwaway samples (/tmp/hfdiag on the box, /tmp/dl-diag on the VPS). Plan, spec, bounds and stages are unchanged. All times are NPT (UTC+5:45). Driver log times are UTC and have been converted.

## 1. What the driver downloads

| | Mistral-Small-3.2 (writer, G2/G4/G6) | Qwen3-30B-A3B-2507 (writer, G1/G3/G5) |
|---|---|---|
| repo @ rev | mistralai/Mistral-Small-3.2-24B-Instruct-2506 @ 95a6d26c | Qwen/Qwen3-30B-A3B-Instruct-2507 @ 0d7cf239 |
| selection | `--include consolidated.safetensors params.json tekken.json *.json *.md` | `--exclude original/* *.pth *.gguf consolidated*` |
| files / bytes | 7 files, 48.04 GB, of which **one file, consolidated.safetensors, is 48.02 GB** (xet; x-xet-hash 776cbf19…) | 27 files, 61.08 GB, 16 shards ≤ 4.0 GB each (xet) |
| gated / private | no / no (HEAD 302 → us.aws.cdn.hf.co xet-bridge; ranges 206; no 403) | no / no (same CDN) |
| method | `/opt/v/bin/hf download`, HF_HOME=/root/hf, HF_HUB_ENABLE_HF_TRANSFER=1, HF_XET_HIGH_PERFORMANCE=1, HF_TOKEN from pod env (present) | same |

The Mistral repo's 10 HF-format shards (model-0000X-of-00010, about 4.8 GB each) are not fetched, because the recipe serves the mistral format.

## 2. Measured throughput (2026-11-30 ~20:55–21:15 NPT)

| from | test | result |
|---|---|---|
| box | Mistral consolidated, range 0–1.5 GB, 1 stream | 241 MB/s |
| box | same, 1.6 GB over 8 parallel ranges | 861 MB/s |
| box | Mistral ranges of 1 GB at offsets 20 / 40 / 47 GB | 196 / 251 / 193 MB/s |
| box | Qwen shard 7, 1.5 GB, 1 stream / 8 streams | 312 / 1111 MB/s |
| box | **full `hf download` of consolidated.safetensors with xet (driver env)** | **48.02 GB in ~55 s (~870 MB/s)**, cache deleted after |
| Nepal VPS | Mistral 1.5 GB, 1 stream / 8 streams | 21.0 / 22.9 MB/s |
| Nepal VPS | Qwen 1.5 GB, 1 stream / 8 streams | 20.4 / 22.5 MB/s |

HF/xet serves this exact file at full speed: from any offset, single or parallel, with no gating or throttling. The VPS figure is its own uplink ceiling of about 180 Mbit/s, the same for Mistral and Qwen and for 1 or 8 streams, so it is not an HF effect. From the VPS the 48 GB would take ~36 min.

## 3. Pod history (driver logs)

| pod | created (NPT) | install done | Mistral outcome | download time / implied rate |
|---|---|---|---|---|
| G2 hl6x5kqnxupdaa | 11:45:52 | t+2.9 | served t+7.1 | ≤1.3 min, ≥600 MB/s |
| G4-1 649wy5w0mcmye5 | 13:17:34 | t+2.8 | no .done at t+21.5; cache 31 GB | 31 GB / 18.7 min, **~28 MB/s** |
| G4-2 i3xzy872hhqift | 14:18:13 | t+3.0 | served t+7.1 | ≤1.8 min, ≥450 MB/s |
| G6-1 51o3o6zf4ujufk | 16:20:06 | t+3.5 | served t+10.3 | ≤4.8 min, ≥170 MB/s |
| G6-2 pwoxw02fvj6dui | 17:09:25 | **t+11.9** | stalled at t+15.0 | only **3.1 min** of download window (would need ≥260 MB/s) |
| G6-3 ug582gw90stxw5 | 18:55:44 | t+4.5 | stalled at t+15.2 | 10.7 min window, so **<75 MB/s** |

There is no dl log, byte count or datacenter id from G6-2 or G6-3. The driver did not record them, which is the gap the logging in section 5 closes.

## 4. Diagnosis

- **Not the repo, the token, gating, xet or the CDN.** Box tests reach ~870 MB/s on the identical file and settings. Three earlier pods downloaded it in ≤5 min.
- **Likely cause: per-host network variance on RunPod.** Three of six pods were slow: one measured at ~28 MB/s, one at <75 MB/s, and one host so slow that the vLLM install took 12 min. That is a pattern of hosts with poor egress or HF reachability, not a file defect.
- **Two contributors make Mistral the one that trips:**
  - (a) It is a single 48 GB object, so a slow host cannot finish it piecemeal. Qwen's 61 GB is spread over 16 files, but a slow host would hurt Qwen too.
  - (b) The t+15 bound runs from pod create, not from prefetch start. A slow install eats the window: G6-2 got only 3.1 min of download time.
- **Not established:** which datacenter or host the slow pods were on, and whether the slowness was HF-specific or general. The logging below records bytes, rate and disk at the bound, so one more attempt would settle it.

## 5. Driver change (logging only)

`cycle6/headext_pod_g8.py`:
- While a writer or checker `.done` marker is pending, a `DL <k> …` line is logged every 60 s. It records hub bytes, `.incomplete` bytes, xet cache bytes, average and last-interval MB/s since prefetch, disk free, the `hf download` process count, and the last dl-log lines with token lines filtered out.
- At the stall bound, a `DL AT BOUND …` line and `logs/dl-<k>.log.tail` are written before the unchanged `RuntimeError("download stalled <k>")`.
- `DOWNLOAD_BOUND_MIN` / `WRITER_DOWNLOAD_BOUND_MIN` are unchanged; a test asserts this.

Tests: `tests/test_g8_download_progress.py` (5 tests); the whole suite passes. Re-pinned via pin_c6.py.

## 6. Options for Justin (none taken)

1. **Attempt 4 as declared plus the new logging.** Cost is like G6-3: ~$0.7 if it stalls, or a normal G6 run (cap = higher of $3.53 / $1.50) if it succeeds. Past hit rate is about 3/6 good hosts.
2. **Amendment: measure the bound from prefetch start, not pod create**, keeping 15 min, or add an install-time bound. G6-2 would have had a fair window. This changes a bound, so it is Justin's call.
3. **Amendment: pre-stage the Mistral weights on a RunPod network volume** in the pod's datacenter. The volume is created once and filled by a cheap CPU pod or the GPU pod's first good run. Storage for ~48 GB is about $0.07/GB-month, ~$3.4/month, or cents for a day, plus a one-off fill at pod rate. This removes the HF leg, but it pins the datacenter and so may limit GPU supply.
4. **Amendment: in-pod early probe.** Time a 1 GB range of consolidated.safetensors right after the pod starts. Below a threshold such as 100 MB/s, terminate at once and retry on a new host. The cost of a bad host drops from ~$0.7 to ~$0.2.
5. **Not recommended:** fetching the HF-format shards instead (a recipe/load-format change), or a box/VPS mirror (the VPS is limited to ~22 MB/s, and the box has no public serving path).

## Addendum (R-43 item 3, 2026-12-01)

Option 1 above gives the cap as "higher of $3.53 / $1.50". That is the superseded Amendment 2 line. **The G6 cap in force is $1.77** (the higher of Mistral $1.77 and Qwen $1.50; R-36/R-37, carried unchanged through R-43).
