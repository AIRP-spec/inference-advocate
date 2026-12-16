# R-50 instruction 2: training-metadata identity check (s110, s111 against s109). $0, no pod.

Recorded 2026-12-16 NPT. Values only; no text rows.

**Sources:**
- The box copies of s110, s111 and s112 were gone. They were copied back from the Nepal VPS on 2026-12-16, together with s109 (hx-t20), into `/workspace/headext-train/hx-t2{0,1,2}/out/`.
- All were verified with `sha256sum -c`:

  | seed | `SHA256SUMS` | `SHA256SUMS.weights` |
  |---|---|---|
  | s109 | 29/29 OK | 14/14 OK |
  | s110 | 27/27 OK | 14/14 OK |
  | s111 | 27/27 OK | 14/14 OK |
  | s112 | 27/27 OK | 14/14 OK |

- Each seed's `SHA256SUMS` files are byte-identical to the committed evidence copies in `evidence/t20`, `t21` and `t22`.
- The VPS was under heavy IO pressure (load 13–25), so the copy of about 6.6 GB took about 35 min.

| field | s109 | s110 | s111 | s112 (extra, hx-t22) |
|---|---|---|---|---|
| epochs | 4.0 | 4.0 | 4.0 | 4.0 |
| total steps (`global_steps`) | 1172 | 1208 | 1208 | 1208 |
| steps per epoch | 293 | 302 | 302 | 302 |
| batch size / grad accum | 8 / 4 | 8 / 4 | 8 / 4 | 8 / 4 |
| lr encoder / head | 2e-05 / 1e-4 | 2e-05 / 1e-4 | 2e-05 / 1e-4 | 2e-05 / 1e-4 |
| lr schedule (warmup, eta_min) | cosine (0.0, 0.0) | cosine (0.0, 0.0) | cosine (0.0, 0.0) | cosine (0.0, 0.0) |
| max sequence length | ABSENT from meta | ABSENT | ABSENT | ABSENT |
| attention | eager | eager | eager | eager |
| head count (base + ext) | 17 + 8 | 17 + 8 | 17 + 8 | 17 + 8 |
| base init sha (`init_head_sha256_base`) | 10a35c79… | 10a35c79… | 10a35c79… | 10a35c79… |
| head init seed | 7 | 7 | 7 | 7 |
| device / GPU name | ABSENT from meta | ABSENT | ABSENT | ABSENT |
| train items | 9360 | 9653 | 9653 | 9653 |
| skipped_nonfinite | 0 | 0 | 0 | 0 |
| seed | 109 | 110 | 111 | 112 |
| `loss_curve` lines | 4680 | 4828 | 4828 | 4828 |
| average members | 5 | 5 | 5 | 5 |
| average member steps | 584, 730, 876, 1022, 1168 (epochs 2.0–4.0) | 604, 755, 906, 1057, 1208 | 604, 755, 906, 1057, 1208 | 604, 755, 906, 1057, 1208 |

**`HEADINIT_OK` lines.** The per-seed `logs/train-hx-s1xx.log` files do not carry this line. It is written by the pipeline to `pipe.log`, and the driver logs it as `POD: HEADINIT_OK …`. The lines below come from the VPS `train-hx-t2x/logs/pipe.log` and the driver logs.
- s109: `HEADINIT_OK hx-s109 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429`
- s110: `HEADINIT_OK hx-s110 base17=10a35c79…06c5 head25=0a85cc3b…d429`, the same hashes.
- s111: `HEADINIT_OK hx-s111 base17=10a35c79…06c5 head25=0a85cc3b…d429`, the same hashes.
- s112: `HEADINIT_OK hx-s112 base17=10a35c79…06c5 head25=0a85cc3b…d429`, the same hashes (hx-t22 driver.log 12:40:54Z).

**Result: no stop condition.**
- Every recipe field equals s109's, except the step counts. Those are 1208 and 302 against 1172 and 293, as expected from 9653 against 9360 train rows.
- The loss-curve line count scales in proportion: 4828 / 4680 = 1.0316, and 1208 / 1172 = 1.0307.
- Each average has the five members at epochs 2.0, 2.5, 3.0, 3.5 and 4.0. s109 also has five, with no sixth member.
- The `HEADINIT_OK` hashes equal s109's.
- Max sequence length and device are absent from the meta. Absence is not a stop.
- s112, checked as an extra, matches s110 and s111 on every field.
