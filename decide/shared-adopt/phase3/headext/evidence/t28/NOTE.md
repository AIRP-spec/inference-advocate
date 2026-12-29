# hx-t28 (cycle 7 pod 3 of 5, seeds 124, 125)

- **Pod:** `d9eyx2n271b8ki` (on-demand SECURE RTX 4090, EU-RO-1, volume `jq8pseh4f0`, rate $0.89/h; create attempt 1/30 hit no available RTX 4090, attempt 2/30 succeeded at 02:54:35Z)
- **Signed head at launch:** `c5124de0b910a8878b8e652784a7b3cbe8e16245`
- **Duration:** 31.2 min (driver 31.0 min)
- **Cost:** **$0.477** against $1.50 cap (balance $21.543 -> $21.066)
- **Cumulative GPU (corrected basis):** **$75.706** (stop line $85; driver reconciliation `ledger_spent() + SPENT_BEFORE_LEDGER` = $75.706)
- **VPS ledger:** 98 lines (`1d7ddc200832f220f3928b14fd431b489ae4829b619250e2a01f40ec1e5c5976`) -> 99 lines (`67c2f37817185cbb27ebb4bc4f1e12c607f910b05afc221fd5ffa47177a62d80`)
- **Pods after terminate:** `[]` (GraphQL); REST pods API unreachable at precheck and after terminate
- **Driver sha256:** launch `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403`, after terminate `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403` (match: true)
- **Next pod cap:** **$1.50** (1.5 × $0.477 = $0.72, floored at $1.50)
- **Stop conditions hit:** none

## Volume, smoke, HEADINIT, run, and guard lines
```
02:55:14 VOLPREP: VOL_FREE_BEFORE 606142
02:55:14 VOLPREP: VOL_DF_FREE_AFTER 606142 VOL_USED_GB 24 VOL_QUOTA_GB 60
02:55:14 VOLPREP: VOL_FREE_AFTER 36
02:55:14 VOLPREP: VOL_PREP_OK
02:57:22 POD: SMOKE_BF16_MIXED PASS {"sdpa": false, "eager": true}
02:57:22 POD: ENCODER_ATTN eager
03:03:10 POD: HEADINIT_OK hx-s124 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
03:13:44 POD: HEADINIT_OK hx-s125 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
02:57:22 POD: RUN_START hx-s124 2026-12-28T02:55:50Z
03:06:51 POD: VOL_OK_hx-s124 41 files 161d3e1d7f6dcca6050c45a9c2291a929816be6c3ca3e95b2604f30585109b41
03:06:51 POD: RUN_DONE_hx-s124 2026-12-28T03:06:39Z
03:06:51 POD: RUN_START hx-s125 2026-12-28T03:06:39Z
03:17:56 POD: VOL_OK_hx-s125 41 files 47b8936bf3d1bc745c66fb8a06e3bd362b15b1a348aa88632f731eb15d249956
03:17:56 POD: RUN_DONE_hx-s125 2026-12-28T03:17:28Z
03:25:48 GUARD: pod d9eyx2n271b8ki gone at 03:25:48
```
