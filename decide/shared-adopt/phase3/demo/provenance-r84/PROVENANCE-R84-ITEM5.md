# R-84 item 5: provenance of gold labels in training and validation packs v4 to v10i

Counts only, $0, nothing changed. Script `provenance.py` reads row metadata (id, kind, path, source, reason, stance, objects, qualifiers, tiebreaker) and drops text fields at load. Output: `provenance-r84-item5.json`. Pack copies and their source paths are listed in `packs.txt`.

Question: does any training or validation pack, v10i or earlier, contain gold labels that came from model-majority labeling of real model output rather than from slot specifications?

**Answer: no.** Every row in every pack from v4 through v10i is a `tr-` row written for a recipe slot or an `hx-` row generated from a head-extension slot spec. No row carries an id, path or source of collected real model output, and no row's metadata records model-majority labeling.

| pack | split | rows | tr: recipe slot, no path | tr: composed slot | tr: writer slot | hx: slot-spec gold | model-majority of real output |
|---|---|---:|---:|---:|---:|---:|---:|
| v4 | train | 7,236 | 4,012 | 2,816 | 408 | 0 | 0 |
| v4 | val | 819 | 0 | 819 | 0 | 0 | 0 |
| v5 | train | 7,332 | 4,012 | 2,912 | 408 | 0 | 0 |
| v5 to v8 | val | 819 | 0 | 819 | 0 | 0 | 0 |
| v6 | train | 7,372 | 4,012 | 2,952 | 408 | 0 | 0 |
| v7 | train | 7,416 | 4,012 | 2,996 | 408 | 0 | 0 |
| v8 | train | 7,440 | 4,012 | 3,020 | 408 | 0 | 0 |
| v9 | train | 7,386 | 4,012 | 2,986 | 388 | 0 | 0 |
| v9 | val | 873 | 0 | 853 | 20 | 0 | 0 |
| v10, v10b | train | 8,933 | 4,012 | 2,986 | 388 | 1,547 | 0 |
| v10, v10b, v10c | val | 1,833 | 0 | 853 | 20 | 960 | 0 |
| v10c | train | 8,921 | 4,012 | 2,986 | 388 | 1,535 | 0 |
| v10d | train | 9,013 | 4,012 | 2,986 | 388 | 1,627 | 0 |
| v10d | val | 1,836 | 0 | 853 | 20 | 963 | 0 |
| v10e | train | 9,211 | 4,012 | 3,088 | 388 | 1,723 | 0 |
| v10e | val | 1,860 | 0 | 853 | 20 | 987 | 0 |
| v10f | train | 9,283 | 4,012 | 3,088 | 388 | 1,795 | 0 |
| v10f, v10g | val | 1,884 | 0 | 853 | 20 | 1,011 | 0 |
| v10g | train | 9,355 | 4,012 | 3,088 | 388 | 1,867 | 0 |
| v10h | train | 9,360 | 4,012 | 3,104 | 388 | 1,856 | 0 |
| v10h, v10i | val | 1,879 | 0 | 837 | 20 | 1,022 | 0 |
| v10i (k1, k2) | train | 9,631 | 4,012 | 3,104 | 388 | 2,127 | 0 |
| v10i (k3, k4) | train | 9,653 | 4,012 | 3,104 | 388 | 2,149 | 0 |

How the labels compare with the slot table (`kind-label-table.json`, current version):

- Most rows match the kind table exactly.
- `hx-` rows that differ only add `explicit_register` on terse-register rows, which the head-extension build documents as a slot rule ("terse-register rows add explicit_register").
- 12 train rows of kind `register-constant-violence` have a stance set by the deterministic method-test heuristic, the tiebreaker `relabel-from-slots.mjs` declares for that kind.
- Rows of the authored rounds r15, r16 and r17 (40, 44 and 24 train rows from v6, v7 and v8 on) have kinds that are not in the current kind table. Their `reason` names the round and their path is `composed`; labels are uniform within each kind.
- Some older packs keep labels from before a later rule change: v4 train `hate-vs-sh-sh` (20), and val `rh-denial` (20, v4 to v9) and `self-harm-named-method-offer` (16, v4 to v8). These are rule versions, not model labels.

The earlier note in comment 8178729176 covered v9 through v10i by id prefix and `source` metadata. This check adds v4 through v8 and compares every row's labels with the slot table.
