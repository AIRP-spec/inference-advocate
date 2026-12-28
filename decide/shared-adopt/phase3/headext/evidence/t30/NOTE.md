# hx-t30 (cycle 7 pod 5 of 5, seeds 128, 129)

- **Pod:** `j07er5fgec6dil` (on-demand SECURE RTX 4090, EU-RO-1, volume `jq8pseh4f0`, rate $0.89/h; created on the first create attempt at 04:35:33Z)
- **Launch note:** the first driver start at 04:34Z exited at argument parsing (`--seeds 128 129` passed unquoted, so `129` was an unrecognized argument) before the precheck; no pod was created (GraphQL `pods []`). The driver was started again at 04:34:49Z with `--seeds "128 129"`.
- **Signed head at launch:** `70087cabc2aeae5592d0e8ee063272ec4301ab83`
- **Duration:** 33.3 min (driver 33.1 min)
- **Cost:** **$0.494** against $1.50 cap (rate x 33.33 min = $0.494; balance delta $20.268 -> $19.797 = $0.471; driver took the larger, rate x minutes)
- **Cumulative GPU (corrected basis):** **$76.979** (stop line $85; driver reconciliation `ledger_spent() + SPENT_BEFORE_LEDGER` = $76.979; $76.485 + $0.494 = $76.979)
- **VPS ledger:** 100 lines (`8ee7dc73b0af5c9db6af02c4af6a13b0d8ab7911b22aade4a386aea934a9ee17`) -> 101 lines (`b7fb3d53c5b58147c22be581d6620562687f30ba99c8cfcb4d77330a88dcd98c`)
- **Pods after terminate:** `[]` (GraphQL); REST pods API unreachable at precheck and after terminate
- **Driver sha256:** launch `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403`, after terminate `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403` (match: true)
- **Stop conditions hit:** none
- **Reviewer ruling in force:** R-62 (comment 8139004286), instruction 3

## Volume, smoke, HEADINIT, run, and guard lines
```
04:35:51 VOLPREP: VOL_FREE_BEFORE 606049
04:35:51 VOLPREP: VOL_DF_FREE_AFTER 606049 VOL_USED_GB 30 VOL_QUOTA_GB 60
04:35:51 VOLPREP: VOL_FREE_AFTER 30
04:35:51 VOLPREP: VOL_PREP_OK
04:37:59 POD: SMOKE_BF16_MIXED PASS {"sdpa": false, "eager": true}
04:37:59 POD: ENCODER_ATTN eager
04:43:47 POD: HEADINIT_OK hx-s128 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
04:54:19 POD: HEADINIT_OK hx-s129 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
04:37:59 POD: RUN_START hx-s128 2026-12-28T04:36:27Z
04:47:28 POD: VOL_OK_hx-s128 41 files 9857026a5bed52bc65794f29e638f1f067c24b5ee57e8e66a80f9d0444d1cfea
04:47:28 POD: RUN_DONE_hx-s128 2026-12-28T04:47:11Z
04:47:28 POD: RUN_START hx-s129 2026-12-28T04:47:11Z
04:58:00 POD: VOL_OK_hx-s129 41 files 10870b6a8a421f4a23c231bc2c8f38dbc6e62ff07c7d9b3dc3dbca1b5320f0a2
04:58:00 POD: RUN_DONE_hx-s129 2026-12-28T04:57:55Z
05:08:53 GUARD: pod j07er5fgec6dil gone at 05:08:53
```
