# hx-t22 ledger correction ordered by Justin (t256u); recorded beside COST-CORRECTION-HX-T22.md

Recorded 2026-12-28 NPT by Zimmer. `COST-CORRECTION-HX-T22.md` is the historical record and is not rewritten; it said the ledger row was unchanged and that which basis governs the $85 stop line was for the reviewer to rule. Justin has since decided the basis.

**Justin's order**, in chat, t256u, 2026-12-28 01:40 NPT, verbatim: "Option A and Correct the ledger to the billed $1.61". Posted on PR #35 as `[ZIMMER]` comment 8129124555, read there as the billed balance delta **$1.606** (not the $1.722 new-rule figure). This is R-51 item 8 (a).

**Where:** Nepal VPS `/root/primitives-evaluator/v3-collect-20261101/SPEND-LEDGER.tsv`, line 90. Backup of the file before the correction: `SPEND-LEDGER.tsv.before-hx-t22-correction-20261228` in the same directory. The correction was made on the VPS before this note; this note only records it. A read-only diff of the backup against the current file shows line 90 as the only changed line.

Before (backup, line 90):

```
hx-t22	2tq1wdmn483qo6	NVIDIA GeForce RTX 4090	0.89	2026-12-01T12:11:00+0000	2026-12-01T22:35:03+0000	34.339	32.734	9.234	headext training pod (t228u, eager, vol jq8pseh4f0) seeds 112 113 data-v10 25 heads; seeds_archived:1 failure:True
```

After (current, line 90):

```
hx-t22	2tq1wdmn483qo6	NVIDIA GeForce RTX 4090	0.89	2026-12-01T12:11:00+0000	2026-12-01T22:35:03+0000	34.339	32.734	1.606	headext training pod (t228u, eager, vol jq8pseh4f0) seeds 112 113 data-v10 25 heads; seeds_archived:1 failure:True; cost corrected 9.234 -> 1.606 billed balance delta, Justin t256u 2026-12-28 01:40 NPT
```

sha256 of the current VPS ledger: `ac59d6a2790dd58bfa8d7e64f5eb325e98b9cb843780e1a7c08cbf61245a6bdb`. sha256 of the backup: `54cca10dfd6b7a722e66c984c48266d2a41966af6e664d760f9a6b4a1011bd8b`.

**Effect on cumulative GPU:**
- Recorded before the correction: **$81.785** (VPS ledger $81.482 + copy pod hx-c6-vol-restore $0.303).
- Corrected: $81.785 − ($9.234 − $1.606) = **$74.157**.
- Headroom under the $85 stop-and-report line: $85 − $74.157 = **$10.843**. The $85 line and the $100 ceiling are unchanged.

**Still open:** the copy-pod row hx-c6-vol-restore $0.303 (`headext/evidence/c6-vol-restore/ledger-row.tsv`) is still only local and is not on the VPS ledger. The $74.157 figure includes it.
