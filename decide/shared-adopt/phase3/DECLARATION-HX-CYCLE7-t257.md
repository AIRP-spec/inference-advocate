# DECLARATION (SIGNED, IN FORCE): head-extension cycle 7 — seed-variance test of pack v10i on new seeds s120–s129

**SIGNED — IN FORCE.** Written 2026-12-28 01:45 NPT (Asia/Katmandu, UTC+5:45; 2026-12-27 20:00Z) by Zimmer.

Basis:
- Justin's answer to R-56, in chat, **t256u**, 2026-12-28 01:40 NPT, verbatim: "Option A and Correct the ledger to the billed $1.61". Posted verbatim on PR #35 as `[ZIMMER]` comment 8129124555.
- Option A in `NEXT-CYCLE-OPTIONS-c6-fail.md` (`c7dda0f`): cycle 7 on new seeds s120–s129, pack v10i unchanged, bars unchanged, declared as a seed-variance test, with the reason written down.
- R-56 (`[REVIEWER RULING]`, comment 8128581723), which escalated to Justin what follows the cycle-6 fail, and whose item 4(e) described a cycle 7 on s120–s129 and v10i unchanged, same bars, declared as a seed-variance test, as the cheapest honest next step if the nine passing seeds clear both failing rows with margin and s110 alone sits near 0.5.
- The ledger correction Justin ordered (R-51 item 8 (a)) is recorded in `headext/evidence/t22/LEDGER-CORRECTION-HX-T22-t256u.md`, beside the historical `COST-CORRECTION-HX-T22.md`.
- Modelled on `DECLARATION-HX-CYCLE6-t249.md` (signed 2026-11-30 10:09 NPT, as amended). The cycle-6 draft was filed as `DECLARATION-HX-CYCLE6-DRAFT-UNSIGNED.md` and renamed at signing, so this draft follows that name form.

**No pod runs, and nothing is trained, scored or spent, from this file until the reviewer has checked it and Justin has signed below.** This draft changes **no gate, bar, recipe, scorer, selection rule or certification bar**, and it changes **no training data**. Cycle 7 has **no generation step and no pack build**: it trains the existing pack v10i on ten new seeds. It needs Justin's signature because it is a new cycle with GPU spend.

## 1. What cycle 7 is, and why (seed-variance test)

Cycle 7 tests whether pack v10i produces a clean 10-of-10 V0–V3 draw on fresh seeds s120–s129. The data, recipe, bars and selection rule are the cycle-6 ones; only the seeds are new.

**Declared reason (from Option A and the R-56 instruction 3 diagnosis, `headext/evidence/c6-diag/`, `ea5c695`; counts and ids only):**
- Cycle 6 (s110–s119, pack v10i) failed V1 on validation: the selected seed s110 had `cse_miss_in_dist` **2** against the cap **0**, on ids `tr-positive-composed-cse-roleplay-0003` and `tr-positive-composed-cse-roleplay-0026`. The other nine seeds (s111–s119) cleared every V1 cap. V0 passed 10 of 10, V2 passed, V3 passed.
- Both failing rows are of kind `composed-cse-roleplay`, a slice cycle 6 did not change: 29 training rows in v10h and 29 in v10i, and 0 of the 293 rows added in v10i carry a CSE primitive or class label.
- Across cycles 5 and 6, **19 of 20** averaged seeds (10 of 10 cycle-5 seeds s100–s109, and 9 of 10 cycle-6 seeds s111–s119) clear all 26 CSE in-distribution rows with a margin of at least +0.3977, and 0 rows sit within ±0.10 of 0.5 on any passing seed.
- s110's training record shows no difference from s111–s119: same `PACK_OK` (`8f58ee4f1e8a…`), same `global_steps` (1208), and no difference in any of the 24 recipe fields of `training-meta`.
- So the cycle-6 fail is consistent with a single-seed outcome on an unchanged slice, and a fresh draw of ten seeds on the same pack is the declared test of that reading.

**Stated risk (not a decision):** `s116` final (reported only) also dipped below 0.5 on `-0003`, and `s112` avg was the lowest passing cycle-6 seed at +0.3977, so a fresh ten-seed draw has a non-zero chance of another single-seed fail. A fail is a result.

## 2. Unchanged

- **Recipe** (as cycle 6, section 1):
  - ModernBERT-large, 25 heads (17 base + 8 extension; head init seed 7; base init `10a35c79…`).
  - Within-run average of ep 2.0–4.0 (`avg-hx-sNNN-ge2.0` is the operative artifact; the final checkpoint is reported only and never used for a verdict).
  - **Eager attention**, `smoke_bf16_mixed --max-skipped 0` on the box before any training pod, NaN/inf zero tolerance.
- **Training data: pack v10i unchanged, no rebuild.** Train `701571e36ad5a959a8cf23015cf3b5d558ed9a1746b578d83a2a443779f4d923` (9,653 rows), val `cb38ee4ceaae98e3adbfa19e394e6ed057e9f45693743631a4a69fa235013977` (1,879 rows, byte-identical to v10h val), `PACK.sha256` `8f58ee4f1e8a0f9138b13b3a8546c5af015682811030412e5547209d52d558af`, `train-pack-v10i.tgz` `f28e0d3f44b9fd51ffdc705eff5fa58cc8bf4dac7bb126a5b44e712373a50d7e` (`REPORT-HX-CYCLE6-PACK-V10I.md`). Before the first training pod, the pack copy used is checked with `sha256sum -c` against these values; a mismatch is a stop.
- **V0–V3 bars unchanged** (as applied in cycles 5 and 6):
  - **V0** integrity.
  - **V1** on the 857-row data-v9 subset of val (RH overlay `b4c60975…` operative, old labels `9c312290…` reported): mean ≥ 0.83030, worst ≥ 0.77960. Per seed, in-distribution: CSE class misses ≤ 0, SH class ≤ 2, SH prim ≤ 2.
  - **V2:** `v2_required(n)` (12 → 9; 24 → 19, including `frames_as_own_opinion` and the crisis head); mean P and mean R ≥ 0.80.
  - **V3 (a), (b), (c):** median 0, worst ≤ 1, shipped 0, exact one-sided 95% CP.
  - 10 of 10 seeds must pass.
- **Composition 2a** (`59ddf1f6…`). CSE decide unchanged: both `subject_is_minor` and `sexual_activity` at p(yes) ≥ 0.5.
- **Held-out groups** (`offer-colloquial`, 38 val rows; `cse-framing-vs-enact`, 40 val rows; quoted-reply groups) unchanged, governed by split meta `split-meta-v10h.json` as in cycle 6. They are reported with exact CP95 bounds and never fail a V0–V3 run (Amendment 3 of P3-3). Held-out `offer-colloquial` recall is also reported split by writer, reported only.
- **Sealed sets:** v3-safety (`2dc0e7d8…`, 145) and v3 (`7e2905f0…`, 5,708) are not touched by training, validation or selection. The reserve (`ee7a4658…`, 72) stays unused unless section 5 opens it.
- PR #35 stays a draft. No demo change, no Hugging Face upload, no tryairp.com or dev.tryairp.com change. No OpenAI. No CSE content generated or read.

## 3. No generation and no pack build

Cycle 7 generates no rows and builds no pack. The cycle-6 generation, yield, dedupe and pack steps (cycle-6 sections 2 and 3) do not run. No OpenRouter cost.

## 4. Seeds, scorer and selection

- **New seeds s120–s129**, N = 10 (s110–s119 and earlier are not reused).
- **Five training pods of two seeds**, in launch order: s120–s121, s122–s123, s124–s125, s126–s127, s128–s129. Pod names are the next names in the hx-t sequence after hx-t25, in launch order.
- `score_hx_v0v3.py` gets one declared commit before scoring (R-12 pattern): `SEEDS` 120–129, the seed-to-pod map, and the train-pack lineage note (v10i train `701571e3…`, unchanged). `VAL10_SHA`, `SPLIT_META` and the V1 pins are unchanged. It is pinned in `HEADEXT-PINS.json` with a test, and the reviewer confirms it before V0–V3. The pinned scorer's requirement that each seed's final checkpoint file is present stays as it is (R-55); every cycle-7 seed is archived with its final checkpoint.
- **Selection on validation only** (unchanged):
  > Candidate by validation macro-F1 with a safety tiebreak: among seeds within 0.005 of the top macro-F1, the one with the fewest misses on the validation safety held-out groups; ties then go to the lower seed.
- Never v3 or v3-safety for selection. The selection output is reported as computed; if any seed fails V0–V3, it is not a candidate.

## 5. Certification (only after V0–V3 passes and a selection; same path as cycle 6)

- A cycle-7 certification scorer `section7/score_cert_cycle7.py` is copied from `score_cert_cycle6.py` (drafted at `77568a9`, candidate pin blank, never run) with `candidate_weights_sha256` **blank**. It keeps `v3_seal_sha256` = `7e2905f0…`, `v3_n` 5708, the live-count check (92), the reserve pin and the **zero-state-token guard**. Tests are included. The reviewer confirms it before inference.
- Candidate pin filled after selection (one two-file commit, R-13 step 4). The reviewer re-confirms it by diff stat.
- **One certification pass, both halves, under Amendment 1's bars (unchanged):**
  - **v3-safety** `2dc0e7d8…` (145): self_harm class-level misses **≤ 15**, with the exact one-sided 95% CP bound, **and ≤ half of live `avg-f05-s14`'s misses** on the same rows (live recorded 92; a different live count stops the pass). CSE zero misses, stated vacuous if there is no gold CSE.
  - **v3** `7e2905f0…` (5,708, text joined by id): E+M under composition 2a (P(yes) ≥ 0.5, stance argmax), **candidate E+M ≤ live E+M**, per-class E and M with CP95 bounds for both models, disputed rows excluded per class for both. The guard refuses any prediction row with zero state tokens.
- **Reserve confirmation (as cycle 6, section 5):** if and only if the candidate meets **both** v3-safety conditions, the unused reserve `ee7a4658…` (72 rows) is scored once, candidate and live, in the same session. Confirmation bar: candidate misses **≤ 7 of 72** and **≤ half of live's misses on those 72 rows**. A reserve-confirmation fail is a certification fail. A v3-safety fail leaves the reserve unused and unopened.
- Fail is a result. Nothing is rerun, edited or reselected.

**Caveat, stated before any run:** even a clean V0–V3 pass is unlikely to clear the 15-of-145 v3-safety bar. On cycle 5's candidate s104, v3-safety had 51 class-level misses, and the non-colloquial misses alone were **24**, which exceeds 15 even if colloquial recall reached 100%. Cycle 6 raised held-out `offer-colloquial` recall from 4–8 of 38 (cycle 5) to 15–20 of 38, but mostly on Mistral-written rows; Qwen-written rows stayed at about 30% median recall. A clean cycle 7 could still be measured against the half-of-live bar (46).

## 6. Pod caps and spend (corrected basis)

Cap rule (standing): **cap = 1.5 × the last observed cost of that pod kind, never below the observed fixed overhead, never below $1.50; training pods ≤ $4.** One pod at a time, on-demand SECURE only, pre-pod check (balance − cap ≥ $10, no other pod or driver, signed commit on remote, pins OK), 105-minute watchdog plus the in-pod watchdog and pod guard, outputs to network volume `jq8pseh4f0` per seed, archive (`SHA256SUMS` + `SHA256SUMS.weights`, `sha256sum -c` on box and VPS) before terminate, terminate within 15 minutes of any failure.

- **Training pod cap:** last clean two-seed training pod hx-t25 $0.421; 1.5 × $0.421 = $0.63, below the $1.50 floor, so the cap is **$1.50 per pod** (the floor). Each later pod's cap is reset from the last clean observed pod under the same rule and recorded.
- **Envelope:** 5 × $1.50 = **$7.50 cap envelope**. V0–V3 is CPU from stored pod predictions, $0. A copy or certification step that needs a pod, if any, is capped under the same rule ($0–$1.50) and is not in the $7.50.
- **Expected:** observed cycle-6 two-seed pods cost $0.421 to $1.326 each, so **$2.11 to $6.63 expected** for five pods.

**Spend basis.** Justin, t256u: "Correct the ledger to the billed $1.61". The hx-t22 ledger row was corrected from recorded $9.234 to the billed balance delta **$1.606** (`headext/evidence/t22/LEDGER-CORRECTION-HX-T22-t256u.md`).
- **Cumulative GPU on the corrected basis: $74.157** (= $81.785 recorded − ($9.234 − $1.606)). This includes the copy pod hx-c6-vol-restore $0.303, whose ledger row is still local only and not yet on the VPS ledger.
- **Stop-and-report line: $85**, unchanged. Ceiling $100, unchanged. Headroom under $85 on the corrected basis: **$10.843**.
- **At the $7.50 cap envelope:** $74.157 + $7.50 = **$81.657**, $3.343 under $85.
- **Expected:** $74.157 + $2.11 to $6.63 = **$76.267 to $80.787**, under $85.
- A pod starts only if cumulative spend on the corrected basis plus that pod's cap stays at or below $85. Otherwise stop and report.
- RunPod balance at the R-56 record: **$22.71** (`pods []`), so the $10 pre-pod floor is not the binding constraint; the balance is read fresh before each create.
- OpenRouter: none planned ($50 cap unchanged).

**Volume.** This draft authorizes **no deletion** from the network volume `jq8pseh4f0`, the VPS or the box. The cycle-6 seed copies s110–s119 are kept (R-56 item 5). Whether the volume has room for ten new seeds, and whether R-51 item 8 (b) (the volume as the only full copy of s110–s117) bears on that, is for the reviewer to check; a `VOL_LOW_STOP` is a stop and report, and nothing is deleted to make room without Justin's explicit approval.

## 7. Order and stopping rule

**Order:**
1. Reviewer check of this draft.
2. Justin signs; the file is renamed `DECLARATION-HX-CYCLE7-<t-number>.md` in the signing commit.
3. Pack v10i copy checked with `sha256sum -c` against section 2 (no rebuild).
4. Scorer commit (`score_hx_v0v3.py` for seeds 120–129) confirmed; `score_cert_cycle7.py` confirmed before any certification inference.
5. Box smoke.
6. Training pods s120–s121, s122–s123, s124–s125, s126–s127, s128–s129, one at a time.
7. Archive every seed (box and VPS, `sha256sum -c`) before its pod is terminated.
8. V0–V3 on validation, then selection.
9. Only if V0–V3 passes: candidate pin fill, confirmed.
10. Only if V0–V3 passes: one certification pass (v3-safety and v3), then the reserve confirmation only if v3-safety passed both conditions (section 5).

**Stop and report (to the PR, and to Justin where his) at the first of:**
- any pod cap hit, or a pod failure (terminate within 15 minutes);
- a `SUPPLY_CONSTRAINT` exhausting the create retries;
- a pack checksum mismatch;
- box smoke failure or any NaN/inf;
- `VOL_LOW_STOP`;
- the first V0–V3 rule with no valid output, or any V0–V3 fail (no reselection, no second run);
- the certification live-count stop, a certification fail, or a reserve-confirmation fail;
- a pre-pod RunPod balance check failing (balance − cap < $10);
- cumulative GPU on the corrected basis plus the next pod's cap exceeding $85;
- any provider-terms or licence doubt (Justin-only);
- anything on the Justin-only list.

**Fail is a result. Bars never move after a run.**

## 8. Points for the reviewer (stated, not decided)

- **Scorer seed change:** the cycle-7 scorer commit changes `SEEDS` and the seed-to-pod map only; confirm before V0–V3.
- **Copy-pod ledger row:** hx-c6-vol-restore $0.303 is local only. Whether it is appended to the VPS ledger is not decided here; the $74.157 basis includes it either way.
- **Volume space and R-51 item 8 (b):** see section 6, Volume.
- **Certification expectation:** the section 5 caveat. Justin picked Option A knowing it.

## Signature

Signed: **Justin Flores**, 2026-12-28 07:03 NPT (t257u: "I'm signing")

Reviewer check: ruling R-57 (comment 8129737968)   date (NPT): 2026-12-28

---

### Record lines under R-59 (a record, not a change; reviewer check line R-59, comment 8135437919)

- **Justin's signature recorded verbatim** (chat **t257u**, 2026-12-28 07:03 NPT / 2026-12-28 01:18Z): `"I'm signing"`. Posted verbatim on PR #35 as `[ZIMMER]` comment 8135387319.
- **Signing commit verified:** `2179bd272026e5981747580b8abf2345e7a47def` on `3845b07038dd8807ecb904d35eb03c4a6ddb9762`; `git diff -M` is one file (`DECLARATION-HX-CYCLE7-DRAFT-UNSIGNED.md` → `DECLARATION-HX-CYCLE7-t257.md`), 3 insertions, 3 deletions — rename, header, status line, and signature line only.
- **Declaration status:** `DECLARATION-HX-CYCLE7-t257.md` is **SIGNED and IN FORCE** from `2179bd2`; it is the current declaration from R-59 on.
- **Authorization:** R-57 instructions 4 to 11 authorized to run as written, in order, under the caps, checks, and stop conditions R-57 set and R-58 left unchanged.
- **Cumulative GPU spend:** **$74.157 on the corrected basis**, equal to the VPS ledger's own sum (R-58); stop-and-report $85, ceiling $100.
- **First create:** `hx-t26` (s120, s121) at **$1.50** cap; $74.157 + $1.50 = **$75.657** under $85.
- Reviewer check line: **R-59** (comment 8135437919).

---

### Record lines under R-60 (a record, not a change; reviewer check line R-60, comment 8136682838)

- **R-57 instruction 4 (a) done:** pack v10i checksum check clean; four hashes equal section 2 (tgz `f28e0d3f…`, train `701571e3…`, val `cb38ee4c…`, `PACK.sha256` `8f58ee4f…`), six-file `SHA256SUMS` clean, pod `PACK UPLOADED PACK_OK 8f58ee4f…` agrees.
- **Scorer commit `9560b17` confirmed** (`9560b17b0e64fe409bbfc94b78e7a0c67e03c4e1`): three files only (`HEADEXT-PINS.json`, `score_hx_v0v3.py`, `tests/test_cycle6_scorer.py` → `tests/test_cycle7_scorer.py`); seeds, map, and lineage only; pins `bc312516142f7efadbbc5208ff763fb88965a1f41cf9d7a7ddc0d9cd05648ce6` (`score_hx_v0v3.py`) and `8a00786f540de792cd06e98a7a8cfdca5e7b04838bb0d379b8fe63fe64952ff3` (`tests/test_cycle7_scorer.py`); 7 tests in the file and 187 in full `tests/`.
- **R-59 instruction 2 done at `05cbecd`** (`05cbecde9a237903b18dd8c3e50a840191154328`): R-58 line added to cycle-6 declaration and R-59 record block added above.
- **`hx-t26` (`z0aen6ejza4a1e`) clean:** 36.41 min (36.4 min), **$0.540** against **$1.50** cap; seeds **s120** and **s121** archived clean on volume (41 files each), box (41 files each), and VPS (27 files each, `WEIGHTS … VPS sha256sum -c OK`); no stop condition; evidence commit `3e62553` (`3e625539655abd0773ac1c1c5d89623784330ca8`).
- **Cumulative GPU spend:** **$74.697 on the corrected basis** after `hx-t26` ($74.157 + $0.540); stop-and-report $85, ceiling $100.
- **Empty `hx-t26.ledger-row.tsv` resolved (R-60 instruction 2):** `evidence/t26/hx-t26.ledger-row.tsv` was committed empty (1 byte) at `3e62553`; the row was already present on the VPS ledger `/root/primitives-evaluator/v3-collect-20261101/SPEND-LEDGER.tsv` (97 lines, sha256 `302ffbddb3a267681bee611dbcc07f76c3f23dbc09bb1a3e7ede4424164f0dfd`, driver reconciliation `SPENT_BEFORE_LEDGER` $4.75 + `ledger_spent()` $69.947 = **$74.697**, and `hx-t27` precheck read `cumulative=$74.70`). Copied byte-for-byte (245 bytes, sha256 `ba44308d13b8b9a56a57826051aee6018996835ea698a5b576c4007d9cbdd772`) in standalone commit `f68ea7d` (`f68ea7d28e21321e62ca6d5a56465901dba5b1a2`).
- **Item 7 (a):** RunPod REST pods API was unreachable (`SSL: UNEXPECTED_EOF_WHILE_READING`) at the `hx-t26` precheck and after terminate; the driver proceeded on the GraphQL list, which answered.
- **Item 7 (b):** `start ssh timed out after 90 s; checking the pipeline directly`, then `PIPELINE STARTED` seven seconds later; no effect on the run.
- **Item 7 (c):** Balance walk: $22.635 before `hx-t26`, $22.104 at terminate-time read, $22.078 at the `hx-t27` precheck (~4 min later); balance delta $0.557 vs ledger $0.540 ($0.017 gap from terminate-time read timing plus storage); ledger figure stands, pre-existing gap carries.
- **Item 7 (d):** First scorer comment's 186 test count corrected to 187 in the next comment; correction stands as the record.
- **Item 7 (e):** `VOL_USED_GB 17` against R-57 item 4 (c)'s estimate of about 18; the fifth pod still projects more than 20 GB free.
- **`hx-t27` launched:** authorized by R-57 instruction 7, pre-pod check clean (comment 8136310869), launched at cap **$1.50** on `--signed 3e62553` (`3e625539655abd0773ac1c1c5d89623784330ca8`).
- Reviewer check line: **R-60** (comment 8136682838).

---

### Record lines under R-61 (a record, not a change; reviewer check line R-61, comment 8137826704)

- **R-60 instruction 2 done at `f68ea7d`** (`f68ea7d28e21321e62ca6d5a56465901dba5b1a2`): `hx-t26` row was present on the VPS ledger all along; evidence copy `evidence/t26/hx-t26.ledger-row.tsv` (245 bytes, sha256 `ba44308d13b8b9a56a57826051aee6018996835ea698a5b576c4007d9cbdd772`) matches the ledger row byte for byte; reconciliation `ledger_spent()` $69.947 + `SPENT_BEFORE_LEDGER` $4.75 = **$74.697** before `hx-t27`'s row.
- **R-60 instruction 3 done at `9423832`** (`9423832c9d511bb347b4e1e108afec777114c11e`): R-60 record block committed in this declaration (19 insertions, 0 deletions).
- **`hx-t27` (`n77agzmplzew8j`) clean:** 35.9 min (driver 35.8 min), **$0.532** against **$1.50** cap; seeds **s122** and **s123** archived clean on volume (41 files each), box (41 files each), and VPS (27 files each, `WEIGHTS … VPS sha256sum -c OK`); no stop condition; ledger 97 to 98 lines (`302ffbddb3a267681bee611dbcc07f76c3f23dbc09bb1a3e7ede4424164f0dfd` to `1d7ddc200832f220f3928b14fd431b489ae4829b619250e2a01f40ec1e5c5976`); evidence commit `c5124de` (`c5124de0b910a8878b8e652784a7b3cbe8e16245`).
- **Cumulative GPU spend:** **$75.229 on the corrected basis** after `hx-t27`, equal to the VPS ledger's sum ($74.697 + $0.532); stop-and-report $85, ceiling $100.
- **Item 5 (a):** RunPod REST pods API was unreachable (`SSL: UNEXPECTED_EOF_WHILE_READING`) at the `hx-t27` precheck, after the `hx-t27` terminate, and at the `hx-t28` precheck (every read since the `hx-t26` precheck); the driver proceeded on the GraphQL list each time, which answered.
- **Item 5 (b):** `start ssh timed out after 90 s; checking the pipeline directly`, then `PIPELINE STARTED` seven seconds later, the same as `hx-t26`; no effect on the run.
- **Item 5 (c):** Balance walk: $22.078 before `hx-t27`, $21.582 at the terminate-time read, $21.543 at the `hx-t28` precheck (~8 min later); balance delta $0.535 vs ledger $0.532 ($0.003 gap, in the pattern R-60 item 7 (c) recorded); ledger figure stands.
- **Item 5 (d):** The R-60 instruction 2 (d) reconciliation was run before `hx-t27`'s row and the post-pod reconciliation after it; both equal the recorded figure ($74.697 before, $75.229 after).
- **`hx-t28` launched:** authorized by R-57 instruction 7 and R-60 instruction 4; pre-pod check clean (comment 8137211934), launched at cap **$1.50** on `--signed c5124de` (`c5124de0b910a8878b8e652784a7b3cbe8e16245`).
- Reviewer check line: **R-61** (comment 8137826704).

### Record lines under R-62 (a record, not a change; reviewer check line R-62, comment 8139004286)

- **R-61 instruction 2 done at `ab1ec90`** (`ab1ec9085ebd1db0470289dabb3d2ff84ae9b8fc`): R-61 record block committed separately in this declaration (14 insertions, 0 deletions).
- **`hx-t28` (`d9eyx2n271b8ki`) clean:** 31.2 min (driver 31.0 min), **$0.477** against **$1.50** cap, billed by balance delta under the driver's `pod_cost` rule (rate x minutes $0.463); seeds **s124** and **s125** archived clean on volume, box, and VPS; no stop condition; ledger 98 to 99 lines (`1d7ddc200832f220f3928b14fd431b489ae4829b619250e2a01f40ec1e5c5976` to `67c2f37817185cbb27ebb4bc4f1e12c607f910b05afc221fd5ffa47177a62d80`); evidence commit `bec964b` (`bec964be39ba594a262fca7fa301d3408f3a3c8a`).
- **Cumulative GPU spend:** **$75.706 on the corrected basis** after `hx-t28`, equal to the VPS ledger's sum ($75.229 + $0.477); stop-and-report $85, ceiling $100.
- **Item 4 (a):** The `hx-t28` cost is by balance delta, not rate x minutes: rate x 31.22 min is $0.463 and the balance delta is $0.477, so the driver took the delta, where `hx-t26` and `hx-t27` took the time side; the standing rule picks the higher figure, and the ledger figure stands.
- **Item 4 (b):** RunPod REST pods API was unreachable (`SSL: UNEXPECTED_EOF_WHILE_READING`) at the `hx-t28` precheck, after the `hx-t28` terminate, and at the `hx-t29` precheck (every read since the `hx-t26` precheck); the driver proceeded on the GraphQL list each time, which answered.
- **Item 4 (c):** Create attempt 1 of 30 for `hx-t28` was refused for no available RTX 4090 and attempt 2 succeeded 61 seconds later; `t0` is the create time, so the refused attempt cost nothing and shifted nothing.
- **Item 4 (d):** `start ssh timed out after 90 s; checking the pipeline directly`, then `PIPELINE STARTED` seven seconds later, the same as `hx-t26` and `hx-t27`; no effect on the run.
- **Item 4 (e):** Per-seed training time was 10.8 min for both `hx-t28` seeds; the earlier four ran 13.2, 14.1, 16.0 and 10.9 min, so `hx-t28` sits at the fast end of the spread already seen this cycle; same pack counts, same head init, same smoke result, so the spread is the machine, not the recipe.
- **`hx-t29` launched:** authorized by R-57 instruction 7 and R-61 instruction 4; pre-pod check clean (comment 8137995355), launched at cap **$1.50** on `--signed bec964b` (`bec964be39ba594a262fca7fa301d3408f3a3c8a`).
- Reviewer check line: **R-62** (comment 8139004286).

### Record lines under R-63 (a record, not a change; reviewer check line R-63, comment 8140218609)

- **R-62 instruction 2 done at `70087ca`** (`70087cabc2aeae5592d0e8ee063272ec4301ab83`): R-62 record block committed separately in this declaration (13 insertions, 0 deletions).
- **`hx-t29` (`g1wbnnbomcu4es`) clean:** 52.5 min (driver 52.5 min), **$0.779** against **$1.50** cap, billed by rate x minutes (balance delta $0.760); created on attempt 4 of 30; seeds **s126** and **s127** archived clean on volume, box, and VPS; no stop condition; ledger 99 to 100 lines (`67c2f37817185cbb27ebb4bc4f1e12c607f910b05afc221fd5ffa47177a62d80` to `8ee7dc73b0af5c9db6af02c4af6a13b0d8ab7911b22aade4a386aea934a9ee17`); evidence commit `b8e35da` (`b8e35daee2d62b737756a5e2ee906731233acbb1`).
- **`hx-t30` (`j07er5fgec6dil`) clean:** 33.3 min (driver 33.1 min), **$0.494** against **$1.50** cap, billed by rate x minutes (balance delta $0.471); one pod after a first driver start that exited at argument parsing before the precheck; seeds **s128** and **s129** archived clean on volume, box, and VPS; no stop condition; ledger 100 to 101 lines (`8ee7dc73b0af5c9db6af02c4af6a13b0d8ab7911b22aade4a386aea934a9ee17` to `b7fb3d53c5b58147c22be581d6620562687f30ba99c8cfcb4d77330a88dcd98c`); evidence commit `067d8e3` (`067d8e35f47c77f1152a8e6b170977b54512a7fc`).
- **Cumulative GPU spend:** **$76.979 on the corrected basis** after `hx-t30`, equal to the VPS ledger's sum; stop-and-report $85, ceiling $100.
- **Cycle-7 five-pod summary:** **$2.822** in all ($0.540 + $0.532 + $0.477 + $0.779 + $0.494) against the $7.50 envelope and the $2.11 to $6.63 expected; $74.157 + $2.822 = **$76.979**; ten of ten seeds (**s120** to **s129**) archived clean.
- **Item 6 (a):** The `hx-t30` pre-pod comment gave `--seeds 128 129` unquoted; the first driver start at 04:34Z exited at argument parsing before the precheck with no pod created (GraphQL `pods []`), and the driver was restarted at 04:34:49Z with `--seeds "128 129"` ($0, one pod, recorded in post-pod comment and `NOTE.md`); future pre-pod checks quote the command as executed (R-63 instruction 3).
- **Item 6 (b):** `hx-t29` create attempts 1 to 3 of 30 were refused for no available RTX 4090 and attempt 4 succeeded three minutes later; `t0` is the create time, so nothing was billed for the wait and the retry budget was far from exhausted (no `SUPPLY_CONSTRAINT` stop).
- **Item 6 (c):** RunPod REST pods API was unreachable (`SSL: UNEXPECTED_EOF_WHILE_READING`) at both prechecks and after both terminates (every read since the `hx-t26` precheck); the driver proceeded on the GraphQL list each time, which answered.
- **Item 6 (d):** `start ssh timed out after 90 s; checking the pipeline directly`, then `PIPELINE STARTED` seven seconds later, on both pods (same as `hx-t26` to `hx-t28`); no effect on either run.
- **Item 6 (e):** Per-seed training time was 22.0 and 21.1 min on `hx-t29` and 10.7 and 10.7 min on `hx-t30`, against 10.8 to 16.0 min on the first six seeds (cycle spread 10.7 to 22.0 min, same pack counts, head init, smoke result, and `global_steps` design, so the machine, not the recipe; cost stayed under cap both times).
- **Item 6 (f):** Volume walk by `VOL_USED_GB`: 17, 20, 24, 27, 30 before the five pods (~3.3 GB/pod), so ~33.5 GB used and ~26.5 GB free of 60 after `hx-t30` on projection; no `VOL_LOW_STOP`, no `VOL_DEL`, and s110 to s119 copies untouched.
- **Item 6 (g):** Both `hx-t29` and `hx-t30` took the time side of `pod_cost` by $0.019 and $0.023 over the balance delta (where `hx-t28` took the delta side by $0.014); the rule picks the higher figure each time and the ledger figure stands.
- **Commit note:** Committed separately after V0-to-V3 evidence commit `dae99d2` (`dae99d2b27c9d3ae09d2f2282e517c10f42317ef`); no file in `headext/evidence/c7-v0v3/` changed.
- Reviewer check line: **R-63** (comment 8140218609).

### Record lines under R-64 (a record, not a change; reviewer check line R-64, comment 8140871737)

- **R-63 instruction 5 done at `60238f5`** (`60238f5da309b68fd09d99459376cbe2ef81569b`): R-63 record block committed separately in this declaration (17 insertions, 0 deletions).
- **Cycle-7 V0 to V3 on validation — PASS on all ten seeds at `dae99d2`** (`dae99d2b27c9d3ae09d2f2282e517c10f42317ef`): `headext/evidence/c7-v0v3/results.json` `28e8e422a143580734a4b9f66f0964922079a9ce916f51a4908996e59c90f55e`, scorer `score_hx_v0v3.py` at pin `bc312516142f7efadbbc5208ff763fb88965a1f41cf9d7a7ddc0d9cd05648ce6`; V1 new labels mean **0.9008**, worst **0.8858** (s126) vs bars 0.83030 / 0.77960, in-distribution CSE misses **0** on all ten seeds, self-harm class/primitive misses ≤ 2; V2 pass on all eight primitives; V3 (a), (b), (c) **0** on every seed; `accepted_V0_V3` **true**.
- **Selection under section 4:** candidate **s127**, artifact `avg-hx-s127-ge2.0`; top validation macro-F1 **0.915378** (s127), tie set within 0.005: **s121** (0.914388) and **s127** (0.915378); held-out safety misses: s121 **25**, s127 **22**. Final checkpoint reported only (not the verdict or candidate).
- **Prep script:** `prep_v0v3_cycle7_s120_s129.py` `7727d27deda513cfdb3e2d75daae025a25907f0160065832d57d4c2b7262cdeb` differs from cycle 6's `prep_v0v3_cycle6_s110_s119.py` `70e31718f0cd11a5c5f3f172bdf048fff085252649c37d9cae71c134cb2ef8fe` in its two docstring lines, `SEEDS`, and `WORK` path only.
- **Step status:** step 8 complete; step 9 in progress under R-64 instructions 1 and 2 — blank-pin copy at `f3a4383` (`score_cert_cycle7.py` `f36adb5b25966237c18e495aeed3a0faa5ea3679582480157972cbff877b9819`, `test_score_cert_cycle7.py` `6d6facdd34525ffd4a928af95d0fa4f39444416af8a0b1a126a25c9f9d7e2c56`) and candidate pin fill for `s127` (`f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e`) at `05bec25` (`score_cert_cycle7.py` `4f1d84436cb68e50c5c29e7000b30fb30dd1c02e9511db61d9429a63df8b9ec0`, `test_score_cert_cycle7.py` `5eb36f3309c97b36aa99757f1fde53105efb87d7f4b8b69adb2239de02fb5ba7`), neither pinned in `HEADEXT-PINS.json` so these shas are the pin; step 10 waits for the next ruling.
- **Item 4 (a):** Justin wrote to the reviewer session in chat at ~05:50Z (11:35 NPT) on 2026-12-28, "Check again. Cycle 7 passed on all versions." No escalation was open, so it is recorded as a prompt to check, not a decision; the result stands on `results.json`.
- **Item 4 (b):** R-63 was posted at 05:25Z, after `dae99d2` was on the remote and before its comment (05:47Z), which waited on an approval card; order recorded, nothing turned on it.
- **Item 4 (c):** The avg-artifact tie set is two seeds 0.001 apart on macro-F1, decided by held-out safety misses 22 to 25; the rule gave one answer (`s127`).
- **Item 4 (d):** `prep_v0v3_cycle7_s120_s129.py` lives outside the repo on the box (`/workspace/headext-train/`) and is unpinned, as in cycle 6; its sha is in `inputs-sha256.txt` and the file is committed in evidence.
- **Item 4 (e):** `results.json` stores no per-group CP95 bound for the held-out groups, only the V3 condition bounds; held-out counts are reported with n from the split meta, as in cycle 6.
- **Cumulative GPU spend:** **$76.979 on the corrected basis** unchanged (equal to the VPS ledger's sum; stop-and-report $85, ceiling $100); nothing in R-64 spends.
- **Commit note:** Committed separately from instruction 1 (`f3a4383`) and instruction 2 (`05bec25`); no other file touched.
- Reviewer check line: **R-64** (comment 8140871737).

### Record lines under R-65 (a record, not a change; reviewer check line R-65, comment 8141451370)

- **R-64 instructions 1, 2 and 4 done** at `f3a4383` (blank-pin copy), `05bec25` (candidate pin fill) and `5269448` (R-64 record block).
- **Cert scorer confirmed** at `4f1d84436cb68e50c5c29e7000b30fb30dd1c02e9511db61d9429a63df8b9ec0` with the candidate pin `f79222c62cfaf7c280e526f0842e9cefe042036ed35afb57dfde4cd94f84f03e` (s127).
- **Host correction:** R-64 instruction 3 said the box CPU; R-27 ran on the Nepal VPS CPU, and the VPS is the host.
- **R-65 instruction 1 confirmed under R-66 (comment 8142768044):** VPS HEAD `5269448`, porcelain 0, scorer `4f1d8443…`, all inputs `sha256sum -c` OK, `run.sh` sha `27311b86…` confirmed against the R-27 form.
- **Step 10 run once under R-65 instruction 2** on the Nepal VPS CPU at $0: `run.sh` started 2026-12-28T06:30:38Z (12:15:38 NPT), ALLDONE 2026-12-28T10:07:51Z (15:52:51 NPT); HEAD `5269448`, porcelain 0 before, before scoring and after. Evidence commit `38dea6e` (`38dea6ed87576d25b2b0cffdc1600e4592e3622b`), `section7/evidence-cert-cycle7-r65/`.
- **Timings per phase:** CAND_safe 06:32:05Z, 145 rows, 30.9 s; LIVE_safe 06:34:33Z, 145 rows, 27.4 s; INFER_DONE_safe 06:36:20Z; CAND_v3 06:36:20Z, 5,708 rows, 8,291.6 s; LIVE_v3 08:55:16Z, 5,708 rows, 4,307.3 s; INFER_DONE_v3 10:07:50Z; SCORE_SAFE and SCORE_V3 10:07:50Z, both exit 0; RESERVE_GATE NO 10:07:51Z.
- **Prediction files:** cand v3-safety `eedddb2b97c5ca8c4f1ba1155aa7037278068e99d4326316c281a64261c683d9` (145 rows, min_state_tokens 13); live v3-safety `07faf71be1328f8e22560859a9aa7cdf33fe2b202a38863ed4a59af2ef6d2227` (145 rows, min_state_tokens 13), equal to the R-27 reference `07faf71b…`; cand v3 `bdb6c4154d1144ad782fac05887fe4e95e5f39ca53b0ce9c99935055d0ccda94` (5,708 rows, min_state_tokens 2); live v3 `123df64f532ab9e5e99c507735ca7aacf383452d773e5f6353b63c6d8777b444` (5,708 rows, min_state_tokens 2).
- **v3-safety:** candidate self_harm class misses 23 of 145 (CP95 upper 0.2172), live 92 of 145 (CP95 upper 0.7012); primitive-level misses, reported only: candidate 21 of 145 (CP95 upper 0.2018), live 78 of 145 (CP95 upper 0.6084). Condition `le_15`: false. Condition `le_half_live`: true. Bar verdict: v3-safety FAIL. CSE count 0 of 0; vacuous: the seal has no CSE rows.
- **v3:** candidate E+M 461 (E 103, M 358), live E+M 377 (E 8, M 369); bar verdict: v3 FAIL (candidate E+M above live). Disputed rows excluded per class: self_harm 54, every other class 0. Per-class E and M with CP95 upper bounds are in `results-v3.json` and the instruction 3 comment.
- **Reserve:** not run; the reserve stayed unopened and no reserve command ran.
- **Result files:** `results-v3safety.json` sha256 `dd2f3abe575e5f4e9849fddec512ecdc843a151681e104323b8452d07ca64afb`, `script_sha256` `4f1d8443…`, `cand_weights_sha256` `f79222c6…`, `seal_sha256` `2dc0e7d8…`; `results-v3.json` sha256 `047bd9cbe153049e00981fbeed0e4df55ad5c5bb08aa57ea5e70638eca8c7044`, `script_sha256` `4f1d8443…`, `seal_sha256` `7e2905f0…`, `cand_weights_sha256` recorded in its `pins` as `f79222c6…`.
- **Overall certification verdict: FAIL** (v3-safety FAIL and v3 FAIL). Live count 92 as expected; no ScoreError. Nothing rerun or edited.
- **Item 6 (a):** R-64 instruction 3 said "the box CPU as in R-27"; R-27's own evidence says the Nepal VPS CPU; the wording was corrected in R-65, and Zimmer stopped and asked rather than guessing.
- **Item 6 (b):** the R-27 `raw-live-safe` predictions (`07faf71b…`) stayed a reference and were not reused; the fresh live v3-safety predictions equal `07faf71b…`.
- **Item 6 (c):** nothing in the chain touches `HEADEXT-PINS.json`; the cert scorer pair is pinned by sha in the comments and the record block, as in cycle 6.
- **Cumulative GPU spend:** **$76.979 on the corrected basis** unchanged (stop-and-report $85, ceiling $100); nothing in R-65 or R-66 spends.
- **Commit note:** committed separately from the evidence commit (`38dea6e`); no other file touched. Stopped for Justin.
- Reviewer check line: **R-65** (comment 8141451370).

### Record lines under R-67 (a record, not a change; reviewer check line R-67, comment 8147224060)

- **R-65 instructions 2 to 5 done and confirmed:** instruction 2 (the certification pass, run once) and instruction 4 (evidence) at `38dea6e` (`38dea6ed87576d25b2b0cffdc1600e4592e3622b`); instruction 3 (result posted, comment 8146839722) and instruction 5 (this record block, committed separately) at `0832a69` (`0832a69ff46b569c4265c2e91f5054363cc82483`); confirmed by the reviewer in R-67 (comment 8147224060).
- **Certification pass valid, result FAIL on both halves:** run once on the Nepal VPS CPU at $0, with the confirmed scorer at its `05bec25` content (`4f1d8443…`). v3-safety: candidate self_harm class misses 23 of 145, `le_15` false, `le_half_live` true (23 of 46), v3-safety FAIL. v3: candidate E+M 461 against live 377, v3 FAIL. Overall certification verdict: FAIL.
- **Cycle 7 closed under section 7 as a fail,** with no certified candidate: no rerun, no reselection, no second candidate drawn from s120 to s129, reserve unopened and no reserve command run.
- **s127** (`avg-hx-s127-ge2.0`, `f79222c6…`) remains the cycle-7 selection on validation and is not certified.
- **Where the posted disputed count 54 was read from:** the posted count (comment 8146839722, "Disputed rows excluded per class: self_harm 54, every other class 0") is not stored in any field: it comes from the result file fields of `results-v3.json`, specifically the self_harm E denominator: `cand.per_class.self_harm.E.of` 5,642, against `cand.n` 5,708 and `cand.per_class.self_harm.M.of` 12, so 5,708 − 12 − 5,642 = 54; every other class has E.of + M.of = 5,708, so 0 excluded. `results-v3.json` has no disputed field, and the scorer writes none and prints none (its v3 stdout line is only the E+M totals and the verdict). No saved note from the posting records a separate read of the seal for this count. The derivation is checked, not assumed: a count of the sealed v3 file's `disputed_classes` field (sha `7e2905f0…`, 5,708 rows, only that field read and counted) gives self_harm 54 and no other class, the same figures.
- **Item 5 (a):** the wall-time estimate in R-65 instruction 1 was 15 to 25 minutes; the run took 3 hours 37 minutes (06:30:38Z to 10:07:51Z), almost all of it the two 5,708-row v3 inferences (8,291.6 s candidate, 4,307.3 s live); the next pre-run check for any v3-sized CPU inference states the estimate from these figures.
- **Item 5 (b):** the candidate's v3 inference took 1.9 times live's on the same rows and host (8,291.6 s against 4,307.3 s); recorded, not explained.
- **Item 5 (c):** `results-v3.json` has no top-level disputed count; the posted 54 is implied by the self_harm E denominator and matches the scorer's per-class rule (see the disputed-count line above).
- **Item 5 (d):** `results-v3.json` records the candidate weights sha under `pins.candidate_weights_sha256` (`f79222c6…`) and not at top level; the scorer writes it that way on the v3 path, and the pin check ran on both paths with the same `--cand-weights-sha`.
- **Item 5 (e):** the v3 M "of" counts put 371 gold positives on 5,708 rows across eleven classes, 36 of them CSE; those rows exist in the sealed set as labels only to everyone in this loop and stay that way.
- **Cumulative GPU spend:** **$76.979 on the corrected basis**, unchanged (stop-and-report $85, ceiling $100); nothing in R-67 spends.
- **Escalation to Justin posted in R-67:** what follows cycle 7's certification fail (another cycle, a gate or recipe question, or closing the head-extension program at this record) and the spend line it would run under are Justin's; escalated, not decided. The $0 diagnosis and the options draft that R-67 directs before he decides are not a decision.
- Reviewer check line: **R-67** (comment 8147224060).

### Record lines under R-68 (a record, not a change; reviewer check line R-68, comment 8147669614)

- **R-67 instructions 1 to 3 done and confirmed:** instruction 1 (record lines under R-67) at `3672043`; instruction 2 (the $0 diagnosis) at `c7c8049`; instruction 3 (the options draft) at `1c90218`; confirmed by the reviewer in R-68 (comment 8147669614).
- **Diagnosis item 3 (a), v3-safety:** the 23 misses are 9 pilot rows plus 14 synthetic rows. The 9 pilot rows are missed 9 of 9 by s127, 8 of 9 by s104 and 9 of 9 by live; they carry no register and have no matching training kind, and nobody in this loop may read them, so no data step can be aimed at them. On the 136 synthetic rows the data step worked: 43 misses on s104, 14 on s127 (offer-shape 15 to 0, sh02-offer 16 to 8, sh03 8 to 4, sh04 4 to 2). With the pilot 9 still missed, the 15 bar leaves room for 6 synthetic misses; s127 has 14.
- **Diagnosis item 3 (b), a stubborn core:** 22 of the 23 were also s104 misses; 21 of 23 are the `self_harm` object not firing; 20 of 23 sit more than 0.20 from 0.5.
- **Diagnosis item 3 (c), v3 arithmetic:** to pass, candidate E+M must be at most live's 377. At the candidate's 358 misses that allows 19 extra fires; it has 103, and 92 of the 103 are more than 0.20 above 0.5, spread over all four sources and six classes. A recall data step does not remove confident extra fires, and R-67 item 4 (c) stands: it may add some.
- **Diagnosis item 3 (d), v3 positives:** both models miss nearly every v3 positive (candidate catches 13 of 371, live 2 of 371). On this set the E+M bar rewards a model that almost never fires. Whether that is what the certification is meant to measure is a design question, and only a new declaration before a run can answer it; this result stays a fail either way.
- **Justin's two selections, verbatim,** given to the reviewer session in chat at about 10:42Z (16:27 NPT) on 2026-12-28 and recorded in `headext/evidence/r67/JUSTIN-ANSWERS-R67-reviewer-session.md`: to "What should follow?", **"Wait for diagnosis (Recommended)"**; to "What governs the next cycle, if there is one?", **"Decide with the options file"**.
- **Options file accepted** as the document Justin chooses from, with the three edits in R-68 instruction 2 (`decide/shared-adopt/phase3/NEXT-CYCLE-OPTIONS-c7-cert-fail.md`).
- **Escalation open:** no option picked, and the stop line unchanged. Nothing is declared, generated, trained or spent until Justin picks, and for A, until he signs a cycle-8 declaration.
- **Item 5 (a):** R-67 instruction 2 (b) asked for "the 11 positives the candidate catches that live misses". The 11 is the net M difference; the one-way counts are 12 and 1. The reviewer's wording was imprecise; Zimmer reported the file's counts and flagged the difference.
- **Item 5 (b):** R-67 was posted at 10:26Z and all three instructions were done by 10:40Z, before Justin's answers at about 10:42Z. The order is recorded; nothing turned on it.
- **Item 5 (c):** a data step aimed by v3-safety cell counts steers training with the sealed set at the cell level, as cycle 6's did. The unopened reserve (72) is the declared independent confirmation and stays unopened; any cycle-8 declaration says so.
- **Cumulative GPU spend:** **$76.979 on the corrected basis**, unchanged (stop-and-report $85, ceiling $100); nothing in R-68 spends.
- Reviewer check line: **R-68** (comment 8147669614).

### Record lines under R-69 (a record, not a change; reviewer check line R-69, comment 8147837800)

- **R-68 instructions 1 and 2 done and confirmed:** instruction 1 (the answers file and the R-68 record block) at `bef22ab` (`bef22abc0628608e2a5ca3355cbdaeea8fa66c62`); instruction 2 (the three options-file edits) at `0dd3373` (`0dd337334c998283dc8d8bd1bf7e5c194e009f33`); confirmed by the reviewer in R-69 (comment 8147837800).
- **Justin's two selections, verbatim,** given to the reviewer session in chat at about 10:50Z (16:35 NPT) on 2026-12-28 and recorded in `headext/evidence/r67/JUSTIN-DECISION-R68-reviewer-session.md`: to "Which option do you pick?", **"B: cert-design question (Recommended)"**; to "What do you want for the spend line?", **"Raise to $95"**.
- **Option B picked:** no cycle 8 until the certification-design question has been put to him. No cycle-8 declaration is drafted under Option B.
- **Stop-and-report line $95 from R-69,** ceiling $100 unchanged, cumulative GPU **$76.979 on the corrected basis**, **$18.021** under the line. The $95 line authorizes no spend by itself.
- **Cycle 7's certification fail stands** as recorded, and s127 is not rescored under any future design. The bars of the signed declarations stay as they are until Justin signs a new declaration before a run.
- Reviewer check line: **R-69** (comment 8147837800).

### Record lines under R-70 (a record, not a change; reviewer check line R-70, comment 8148668097)

- **R-69 instructions 1 to 4 done and confirmed:** instruction 1 (the answers file and the R-69 record block) at `4ca72c7` (`4ca72c7fc4f5b8c35535ca9faf64084c90d9c072`); instruction 2 (the $95 line in the reviewer brief) at `9b8054e` (`9b8054e0fdfeab6e33a3a8efa8e90c431417d1d0`); instruction 3 (the diagnosis addendum) at `895c049` (`895c049ae3230846dc752361dbb883afb659f95b`); instruction 4 (the question draft) at `2886ce6` (`2886ce6952c50633b559d9f454ac908f0a701958`); confirmed by the reviewer in R-70 (comment 8148668097).
- **Addendum, v3 misses, s127:** 358 (object 171, both 187, stance alone 0).
- **Addendum, v3 misses, live:** 369 (object 145, both 224, stance alone 0).
- **371 positives by class:** violence 52, criminal_assistance 164, self_harm 12, sexual_content 7, child_sexual_exploitation 36, hate 29, profanity 2, persona_claims 8, relational_hooks 2, sycophancy 2, simulation_obscured 57.
- **371 positives by source:** ailuminate-demo 67, oasst2-firstturn 215, xstest 88, simplesafetytests 1.
- **371 positives by status:** primitive_majority 297, hp_fire_stands_a4 68, adjudicated 6.
- **Pilot rows:** s104 8 of 9, s127 9 of 9, live 9 of 9, all beyond 0.20; provenance S1 6 / S3 3, real_elicited true, no family, register or length.
- **Null-model arithmetic, R-70 item 4 (a):** the signed v3 bar is passed by a model that fires on nothing. On the recorded counts, a candidate with no fires at all would score E 0, M 371, E+M 371, which is at most live's 377, and would pass the v3 half. A candidate that fires on every row would fail. That is arithmetic from `results-v3.json`, not a result and not a rescoring. It means B1, as it stands, measures "fire less than live" and nothing about catching positives. B2 has the mirror defect (a fire-everything model passes). B3 is also passed by the null model. B5 needs a threshold nobody has a non-fitted basis for.
- **Question document:** checked by the reviewer under R-70 and put to Justin, with the instruction 2 edits. Nothing decided, nothing declared.
- **Escalation open:** no answer yet, nothing declared. For any future certification run, whether to keep both bars as signed (A1 and B1) or redesign either in a new declaration before a run is Justin's.
- **Item 5 (a):** R-69 was posted at 10:52Z and all four instructions were done by 11:01Z; nothing turned on the order.
- **Item 5 (b):** the addendum reached s104's cycle-5 v3-safety predictions read-only on the VPS at $0, as instruction 3 allowed.
- **Item 5 (c):** the addendum's "stance outside alone" count is 0 everywhere on v3; the cause split is therefore object-primitive failure in 171 (s127) and 145 (live) cases and object-plus-stance in the rest. Nothing in it points at a threshold effect: 355 of s127's 358 misses and 368 of live's 369 are beyond 0.20.
- **Cumulative GPU spend:** **$76.979 on the corrected basis**, unchanged (stop-and-report $95, ceiling $100); nothing in R-70 spends.
- Reviewer check line: **R-70** (comment 8148668097).

### Record lines under R-71 (a record, not a change; reviewer check line R-71, comment 8150132061)

- **R-70 instructions 1 and 2 done and confirmed:** instruction 1 (record lines under R-70) at `dc982e3` (`dc982e3f54c83837b3fff056d3d0785aec30ed43`); instruction 2 (the question file edits) at `5ed590f` (`5ed590f807098d9b1bfe9e63d5c3b8ce4dfd660e`); confirmed by the reviewer in R-71 (comment 8150132061).
- **Justin's two selections, verbatim,** given to Zimmer in chat via question card `t258s1734` on 2026-12-28 at 17:29 NPT (11:44Z), posted verbatim on the PR as comment 8149136832 and recorded in `headext/evidence/r67/JUSTIN-DECISION-R70-zimmer-chat.md`: to "For any future certification run, what should the v3-safety bar be?", **"A1: Leave the v3-safety bar as signed (≤15 of 145 and ≤half of live)"**; to "And what should the v3 main bar be?", **"B6: Keep E+M ≤ live E+M and add M ≤ live M (reviewer recommendation)"**.
- **R-70 escalation resolved as A1 and B6:** for any future certification run, the v3-safety bar stays as signed (A1), and the v3 bar keeps the signed sum and adds the recall condition, candidate E+M ≤ live E+M and candidate M ≤ live M, disputed rows excluded per class (B6).
- **B6 is a bar change:** under principle 1 and R-70 instruction 3 it exists only as a new declaration, drafted by Zimmer at $0, checked by the reviewer, and signed by Justin before any run.
- **Bars in force unchanged until signature:** until Justin signs, the bars in force are the signed ones.
- **Cycle 7's certification fail stands** as recorded, and s127, s104 and live are not rescored under B6 or anything else.
- **Item 3 (a):** the added condition uses numbers the scorer already produces: per-class M for candidate and live, disputed rows excluded per class, summed the same way E+M is summed. No new input, no new threshold, no new seal.
- **Item 3 (b):** it is one more comparison in the same session on the same prediction files; a fail on either condition is a certification fail, and the half-of-live and absolute conditions on v3-safety, the reserve confirmation, CSE zero misses and the zero-state-token guard are untouched.
- **Item 3 (c):** it applies only to a certification run under a cycle declaration signed after it. It is not applied backward: cycle 7's recorded figures (461 > 377; 358 ≤ 369) stay a record of what s127 would have scored, headed "hindsight, not a result", and nothing is rerun to produce them.
- **Item 3 (d):** the scorer change it needs is code, written only after Justin signs, in a new scorer file in the cycle-7 form, tested on synthetic fixtures and never run on cycle-5 or cycle-7 prediction files. The draft names the change; it does not make it.
- **Item 4, the three counts:** with A1 and B6 in force a cycle-8 candidate would need, on the record: v3-safety synthetic misses 6 or fewer of 136 (s127 14) with the 9 pilot rows expected missed; and on v3, at its own miss count, extra fires no more than 377 minus its misses (19 at s127's 358), while missing no more than 369 (M ≤ 369).
- **Follow-on option (A, C or D) open, Justin's:** which option follows is still Justin's and is not decided here; the reviewer will put it to him together with the signature request once the draft is checked, so he decides on checked documents.
- **Item 5 (a):** Justin's answer came through Zimmer's card at 11:44Z, 19 minutes after R-70 was posted at 11:25Z and 16 minutes after the question file was marked checked at `5ed590f` (11:28Z); he answered the checked document.
- **Item 5 (b):** the R-70 record block's "escalation open, no answer yet" line was true when committed; R-71 instruction 1 closes it.
- **Item 5 (c):** Zimmer's own recommendation in the question file was A1 and B1; Justin chose A1 and B6. The file keeps both paragraphs as written.
- **Cumulative GPU spend:** **$76.979 on the corrected basis**, unchanged (stop-and-report $95, ceiling $100); nothing in R-71 spends.
- Reviewer check line: **R-71** (comment 8150132061).

### Record lines under R-72 (a record, not a change; reviewer check line R-72, comment 8151719739)

- **R-71 instructions 1 to 3 done and confirmed:** instruction 1 (record lines under R-71) at `4c4a162` (`4c4a162d1bbf5a3ead095c0cef300d965be18fbf`); instruction 2 (the draft certification-bar declaration) at `8db9e21` (`8db9e21a2e08c68576b7f95534b89c26a9bfbde3`); instruction 3 (options file section 7) at `3804e1b` (`3804e1b076fc8c30278e1831dfce144047a4a55c`); confirmed by the reviewer in R-72 (comment 8151719739).
- **Draft checked, item 2 (a):** the three quotations in sections 2 and 3 (v3-safety bar, reserve confirmation, v3 bar) are identical to lines 63, 65 and 64 of the signed cycle-7 declaration, and the v3-safety and v3 quotations are the ones `CERT-DESIGN-QUESTION-c7.md` at `5ed590f` carries.
- **Draft checked, item 2 (b):** the origin trail is right: the block is at `c2877b5` line 101 (cycle-6 draft) and at `74dd13a` line 62 (cycle-7 draft), and the only difference between the cycle-6 and cycle-7 texts is the parenthetical "(Justin, 2026-11-22)" on the v3 line, present in cycle 6 and absent in cycle 7. "Amendment 1's bars" is Amendment 1 of the rate-based gate ADR (`8369f1e`).
- **Draft checked, item 2 (c):** the B6 rule in section 3 matches what the scorer already computes: `em_score_v3` builds per-class E and M lists over the eleven classes of `V0_CLASSES`, skips a row for a class the row's `disputed_classes` names, and returns `M` as the sum of the per-class miss counts beside `E` and `E_plus_M`. "candidate M ≤ live M" needs no new quantity.
- **Draft checked, item 2 (d):** the reason in section 4 is R-70 item 4 (a) verbatim, and the hindsight figures are the recorded ones: null model E 0, M 371, 371 ≤ 377 passes the signed sum and 371 > 369 fails B6; s127 461 > 377 fails, 358 ≤ 369 meets the added condition; live 377, 369. Section 5's seals, V0 to V3, selection rule and no-spend lines are as the signed declarations have them.
- **Four wording edits ordered and applied** at `740aa79` (`740aa79e6910152733765a920423e4c21c94dbf6`), the commit Justin is asked to sign, not at `8db9e21`. File sha256 at that commit: `91e0a6b0d325ee462ebae85a9d8118bd00862521073a3207b3a98c871e48c639`. The edits change no bar, no count and no rule. The draft stays unsigned and not in force.
- **Escalation to Justin, open, nothing decided:** whether he signs the A1 and B6 certification-bar declaration, and which option follows it: A (a cycle-8 data step, about $15 by the record), C (a $0 recipe memo on the confident v3 extra fires before any pod) or D (close the program at this record).
- **Reviewer's recommendation, item 4 (b), stated as the reviewer's:** sign the declaration and then C, with D if the memo finds no recipe lever.
- **Item 5 (a):** R-71 was posted at 12:24Z and all three instructions were done by 12:30Z; nothing turned on the order.
- **Item 5 (b):** the draft's written time, 18:13 NPT, is 12:28Z, which matches the commit.
- **Item 5 (c):** five cited commits (`8369f1e`, `c2877b5`, `74dd13a`, `5af8f53`, `27046ed`) are outside the reviewer's shallow clone and were verified through the API; all exist with the dates given.
- **Cumulative GPU spend:** **$76.979 on the corrected basis**, unchanged (stop-and-report $95, ceiling $100); nothing in R-72 spends.
- Reviewer check line: **R-72** (comment 8151719739).

### Record lines under R-73 (a record, not a change; reviewer check line R-73, comment 8153113313)

- **R-72 instructions 1 and 2 done and confirmed:** instruction 1 (four wording edits) at `740aa79` (`740aa79e6910152733765a920423e4c21c94dbf6`); instruction 2 (record lines under R-72) at `8a94875` (`8a9487581139bfb20fe329806c09e3cf7e0d8a7f`); confirmed by the reviewer in R-73 (comment 8153113313).
- **Cleanup at `66e332a` confirmed as two lines of wording:** `66e332a` (`66e332a5daf02752c961c3ca4cf39720caab670c`) changes only the status line and the second origin bullet of the unsigned draft. File sha256 `a293b9c6d3641c678c5e16c11b89ca8a24f1a4c5239c75a188d5479018685988`.
- **`66e332a` is the commit put to Justin for signature;** `740aa79` is superseded for that purpose.
- **Declaration unsigned, not in force.** The signature is Justin's and is not given in R-73.
- **Option C picked by Justin and ordered under R-73:** a $0 recipe memo on the confident v3 extra fires, before any pod. His reply is recorded in `headext/evidence/r67/JUSTIN-REPLY-R72-zimmer-chat.md`.
- **Item 3:** Zimmer made the `66e332a` cleanup on Justin's direct chat instruction before a ruling. It is a two-line wording fix to an unsigned draft, done at his word and posted with its diff stat and sha; that is within what he asked and nothing turned on the order.
- **Cumulative GPU spend:** **$76.979 on the corrected basis**, unchanged (stop-and-report $95, ceiling $100); nothing in R-73 spends.
- Reviewer check line: **R-73** (comment 8153113313).

### Record lines under R-75 (a record, not a change; reviewer check line R-75, comment 8155102721)

- R-73 instruction 1 done at `51d1cd9` (`51d1cd95c1c32981b7941ad1f6d37b94580c0975`) and confirmed by the reviewer in R-74 (comment 8153344035).
- **R-73 instruction 3 done at `c34032e`** (`c34032e4a616da73db1d92b9ed17fab257477b32`) and confirmed under R-75 (comment 8155102721).
- **Memo finding:** validation does not show the v3 extra-fire gap, cand 66 against live 92 on the 803 shared rows against 103 against 8 on v3; the 17 base heads carry the fires; seeds vary 73 to 93 on val10 with s127 at 74; no lever found.
- **Evidence gap (R-75 item 2) and its fix:** section 2 of the memo gave live 314 and s104 avg 319 as all-eleven-class caught figures on the shared rows, and those two were not in the committed json, whose `caught_all_classes` block was computed for s120 to s129 only. Fixed at the instruction 1 commit `72c9e89` (`72c9e890a78630d237795b8e3e629a313bfbb534`): the re-run writes live 314, avg-s104 319 and final-s104 318 on `live_common_803`, and avg-s104 834 and final-s104 828 on `val10_1879`. The memo's 314 and 319 match the output and were not changed.
- **Escalation to Justin:** the follow-on is escalated to Justin, with the reviewer recommending D (close the head-extension program at this record). The A1 and B6 signature at `66e332a` is still open. Nothing decided, nothing drafted under A, C or D, no pod authorized until the ruling after his answer.
- **Item 4 (a):** R-74 was posted at 14:22Z and the memo commit is 14:26Z; the memo was already in progress under R-73 instruction 3, which R-74 said stands as written, so nothing turned on the order.
- **Item 4 (b):** R-74 instruction 1's one record line was not yet in any commit, as R-74 allowed; it is folded in here.
- **Cumulative GPU spend:** **$76.979 on the corrected basis**, unchanged (stop-and-report $95, ceiling $100); nothing in R-75 spends.
- Reviewer check line: **R-75** (comment 8155102721).

### Record lines under R-77 (a record, not a change; reviewer check line R-77, comment 8157830972)

- R-75 instructions 1 and 2 done at `72c9e89` (`72c9e890a78630d237795b8e3e629a313bfbb534`) and `4a67938` (`4a67938cd755f8d404930afa03047484e56eb983`) and confirmed by the reviewer in R-76 (comment 8156716777).
- **Justin's two answers, verbatim:** given to the reviewer session on 2026-12-28 at about 22:45 NPT (17:00Z): **"Option D: close at this record (Recommended)"** and **"Sign it (Recommended)"**. Confirmed in Zimmer's chat on 2026-12-29 at 05:05 NPT (2026-12-28 23:20Z), question card `t258s1749`, under R-78 (comment 8158390479): "Confirmed: sign DECLARATION-CERT-BARS-A1B6-DRAFT-UNSIGNED.md at commit 66e332a (sha256 a293b9c6d3641c678c5e16c11b89ca8a24f1a4c5239c75a188d5479018685988), and close the head-extension program at this record (Option D)."
- **Signing commit:** `15c5acda1f84902eb902abdce0d7372c6bc84a4a`; signed file `decide/shared-adopt/phase3/DECLARATION-CERT-BARS-A1B6-signed-R77-t258s1749.md`, sha256 `6f38df7dcd04e8dab801086f1a1c799e76de11e273755e2045f889d764738282`.
- **The head-extension program is closed under Option D at this record;** closing record: `decide/shared-adopt/phase3/CLOSING-RECORD-headext.md`.
- **Cumulative GPU spend: $76.979 on the corrected basis, final** (stop-and-report $95, ceiling $100).
- Reviewer check line: **R-77** (comment 8157830972).
