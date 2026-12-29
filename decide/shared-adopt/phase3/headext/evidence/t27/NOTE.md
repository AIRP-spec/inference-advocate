# hx-t27 (cycle 7 pod 2 of 5, seeds 122, 123)

- **Pod:** `n77agzmplzew8j` (on-demand SECURE RTX 4090, EU-RO-1, volume `jq8pseh4f0`, rate $0.89/h)
- **Signed head at launch:** `3e625539655abd0773ac1c1c5d89623784330ca8`
- **Duration:** 35.9 min (driver 35.8 min)
- **Cost:** **$0.532** against $1.50 cap (balance $22.078 -> $21.582)
- **Cumulative GPU (corrected basis):** **$75.229** (stop line $85; driver reconciliation $75.229)
- **VPS ledger:** 97 lines (`302ffbddb3a267681bee611dbcc07f76c3f23dbc09bb1a3e7ede4424164f0dfd`) -> 98 lines (`1d7ddc200832f220f3928b14fd431b489ae4829b619250e2a01f40ec1e5c5976`)
- **Pods after terminate:** `[]`
- **Driver sha256:** launch `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403`, after terminate `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403` (match: true)
- **Next pod cap:** **$1.50** (1.5 × $0.532 = $0.80, floored at $1.50)
- **Stop conditions hit:** none

## Volume, smoke, HEADINIT, run, and guard lines
```
02:08:21 VOLPREP: VOL_FREE_BEFORE 609587
02:08:21 VOLPREP: VOL_DF_FREE_AFTER 609587 VOL_USED_GB 20 VOL_QUOTA_GB 60
02:08:21 VOLPREP: VOL_FREE_AFTER 40
02:08:21 VOLPREP: VOL_PREP_OK
02:10:30 POD: SMOKE_BF16_MIXED PASS {"sdpa": false, "eager": true}
02:10:30 POD: ENCODER_ATTN eager
02:16:17 POD: HEADINIT_OK hx-s122 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
02:32:14 POD: HEADINIT_OK hx-s123 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
02:10:30 POD: RUN_START hx-s122 2026-12-28T02:08:58Z
02:25:14 POD: VOL_OK_hx-s122 41 files 8c3cb1da1c490b0dd50fe33fe948168653254282c411bc56e34749e2a1f28bbd
02:25:14 POD: RUN_DONE_hx-s122 2026-12-28T02:24:58Z
02:25:14 POD: RUN_START hx-s123 2026-12-28T02:24:58Z
02:35:55 POD: VOL_OK_hx-s123 41 files 5460113a57fbd056767b07f169022bfc2af1edb0a215f18e55357d94cc5cb560
02:35:55 POD: RUN_DONE_hx-s123 2026-12-28T02:35:52Z
02:43:57 GUARD: pod n77agzmplzew8j gone at 02:43:57
```
