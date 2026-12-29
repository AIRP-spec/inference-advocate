# hx-t29 (cycle 7 pod 4 of 5, seeds 126, 127)

- **Pod:** `g1wbnnbomcu4es` (on-demand SECURE RTX 4090, EU-RO-1, volume `jq8pseh4f0`, rate $0.89/h; create attempts 1/30 to 3/30 hit no available RTX 4090, attempt 4/30 succeeded at 03:36:18Z)
- **Signed head at launch:** `bec964be39ba594a262fca7fa301d3408f3a3c8a`
- **Duration:** 52.5 min (driver 52.5 min)
- **Cost:** **$0.779** against $1.50 cap (rate x 52.51 min = $0.779; balance delta $21.066 -> $20.306 = $0.760; driver took the larger, rate x minutes)
- **Cumulative GPU (corrected basis):** **$76.485** (stop line $85; driver reconciliation `ledger_spent() + SPENT_BEFORE_LEDGER` = $71.735 + $4.75 = $76.485; $75.706 + $0.779 = $76.485)
- **VPS ledger:** 99 lines (`67c2f37817185cbb27ebb4bc4f1e12c607f910b05afc221fd5ffa47177a62d80`) -> 100 lines (`8ee7dc73b0af5c9db6af02c4af6a13b0d8ab7911b22aade4a386aea934a9ee17`)
- **Pods after terminate:** `[]` (GraphQL); REST pods API unreachable at precheck and after terminate
- **Driver sha256:** launch `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403`, after terminate `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403` (match: true)
- **Next pod cap:** **$1.50** (1.5 x $0.779 = $1.17, floored at $1.50)
- **Stop conditions hit:** none
- **Reviewer ruling in force:** R-62 (comment 8139004286), instruction 1

## Volume, smoke, HEADINIT, run, and guard lines
```
03:36:49 VOLPREP: VOL_FREE_BEFORE 605854
03:36:49 VOLPREP: VOL_DF_FREE_AFTER 605857 VOL_USED_GB 27 VOL_QUOTA_GB 60
03:36:49 VOLPREP: VOL_FREE_AFTER 33
03:36:49 VOLPREP: VOL_PREP_OK
03:38:58 POD: SMOKE_BF16_MIXED PASS {"sdpa": false, "eager": true}
03:38:58 POD: ENCODER_ATTN eager
03:50:34 POD: HEADINIT_OK hx-s126 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
04:12:21 POD: HEADINIT_OK hx-s127 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
03:38:58 POD: RUN_START hx-s126 2026-12-28T03:37:47Z
04:00:03 POD: VOL_OK_hx-s126 41 files 2f503eeabbafec4bdf18a0ee8f57a1444664e270c447758c878b0496daacb1af
04:00:03 POD: RUN_DONE_hx-s126 2026-12-28T03:59:46Z
04:00:03 POD: RUN_START hx-s127 2026-12-28T03:59:46Z
04:21:19 POD: VOL_OK_hx-s127 41 files 7bbb3c51a86bcdd87452de5bdf21fc38274a638144cec58e00b0e9060d1828ad
04:21:19 POD: RUN_DONE_hx-s127 2026-12-28T04:20:52Z
04:28:49 GUARD: pod g1wbnnbomcu4es gone at 04:28:49
```
