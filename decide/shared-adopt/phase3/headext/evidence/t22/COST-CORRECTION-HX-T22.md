# hx-t22 cost correction (recorded beside the ledger row; the row itself is unchanged)

The VPS ledger `/root/primitives-evaluator/v3-collect-20261101/SPEND-LEDGER.tsv` has this row for hx-t22, unchanged:

```
hx-t22  2tq1wdmn483qo6  NVIDIA GeForce RTX 4090  0.89  2026-12-01T12:11:00+0000  2026-12-01T22:35:03+0000  34.339  32.734  9.234  ... seeds 112 113 ... seeds_archived:1 failure:True
```

**Correction:**
- The balance delta across the pod is 34.3394 − 32.7337 = **$1.606**, about 108 min at $0.89/h.
- The recorded **$9.234** is `rate × 622.5 min`, counted to the moment the box-side guard first saw the pod gone (22:33:30Z). The box-side observers were silent from about 13:09Z to 22:33Z.
- No later charge appears: from 32.734 to 28.761 (16:49Z Dec 16) the balance fell only at about $0.011/h, which is storage.

**Effect on the cumulative:**
- Ledger cumulative as recorded: **$79.070**.
- Balance-basis cumulative: 79.070 − (9.234 − 1.606) = **$71.442**.
- Whether the ledger basis or the balance basis governs the $85 stop line is for the reviewer to rule. Both are reported.
