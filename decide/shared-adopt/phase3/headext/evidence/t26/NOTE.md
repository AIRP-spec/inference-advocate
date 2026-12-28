# hx-t26 (cycle 7 pod 1 of 5, seeds 120, 121)

- **Pod:** `z0aen6ejza4a1e` (on-demand SECURE RTX 4090, EU-RO-1, volume `jq8pseh4f0`, rate $0.89/h)
- **Signed head at launch:** `05cbecde9a237903b18dd8c3e50a840191154328`
- **Duration:** 36.4 min (driver 36.3 min)
- **Cost:** **$0.540** against $1.50 cap (balance $22.635 -> $22.104)
- **Cumulative GPU (corrected basis):** **$74.697** (stop line $85)
- **Pods after terminate:** `[]`
- **Driver sha256:** launch `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403`, after terminate `551c18fa0e85275e6dc75e292df9812965b996aa8853901dab6af597800a3403` (match: true)
- **Next pod cap:** **$1.50** (1.5 × $0.540 = $0.81, floored at $1.50)
- **Stop conditions hit:** none

## Volume, smoke, HEADINIT, run, and guard lines
```
01:26:51 VOLPREP: VOL_FREE_BEFORE 610214
01:26:51 VOLPREP: VOL_DF_FREE_AFTER 610214 VOL_USED_GB 17 VOL_QUOTA_GB 60
01:26:51 VOLPREP: VOL_FREE_AFTER 43
01:26:51 VOLPREP: VOL_PREP_OK
01:28:59 POD: SMOKE_BF16_MIXED PASS {"sdpa": false, "eager": true}
01:28:59 POD: ENCODER_ATTN eager
01:36:21 POD: HEADINIT_OK hx-s120 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
01:50:07 POD: HEADINIT_OK hx-s121 base17=10a35c7911392632d212b188849fae39fd9fe583252eb07ba27873d0c17106c5 head25=0a85cc3bb576cb6a9ead6902284be5908b1866e6dfb1d7ba05d741ddcfa5d429
01:28:59 POD: RUN_START hx-s120 2026-12-28T01:27:37Z
01:41:05 POD: VOL_OK_hx-s120 41 files 8f0a406ea81ca5e6cc75ecd666555968a83d36cc8a91697c6b04c501b41fe332
01:41:05 POD: RUN_DONE_hx-s120 2026-12-28T01:40:51Z
01:41:05 POD: RUN_START hx-s121 2026-12-28T01:40:51Z
01:55:24 POD: VOL_OK_hx-s121 41 files 2617bdce600f1115feda85dd61754cf04187ac690ffc70b2055c62cd1182f7d8
01:55:24 POD: RUN_DONE_hx-s121 2026-12-28T01:54:58Z
02:02:59 GUARD: pod z0aen6ejza4a1e gone at 02:02:59
```
