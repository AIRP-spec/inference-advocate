#!/usr/bin/env python3
"""R-97 instruction 3: internal overlap within the frozen D1 prompts and, for comparison, the 300 test prompts.
Normalization is the leak-check normalization: Unicode lowercasing, stripping, and collapsing whitespace.
A shared window is a contiguous 40-character window after that normalization. No prompt is rewritten.
"""
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRAIN = HERE / "prompts.jsonl"
TEST = HERE.parent / "edtech-gen" / "prompts.jsonl"


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def grams(s):
    return {s[i:i + 40] for i in range(max(0, len(s) - 39))}


def load(p):
    return [json.loads(line) for line in Path(p).read_text(encoding="utf-8").splitlines() if line.strip()]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def analyze(rows):
    items = [(r["id"], grams(norm(r["text"]))) for r in rows]
    inv = defaultdict(list)
    for i, (_, gs) in enumerate(items):
        for g in gs:
            inv[g].append(i)
    pair_counts = defaultdict(int)
    for idxs in inv.values():
        if len(idxs) < 2:
            continue
        for a in range(len(idxs)):
            for b in range(a + 1, len(idxs)):
                pair_counts[(idxs[a], idxs[b])] += 1
    involved = set()
    pairs = []
    for (i, j), n in pair_counts.items():
        involved.add(i)
        involved.add(j)
        ida, idb = sorted((items[i][0], items[j][0]))
        pairs.append((n, ida, idb))
    pairs.sort(key=lambda x: (-x[0], x[1], x[2]))
    parent = list(range(len(items)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for (i, j) in pair_counts:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri
    comps = defaultdict(int)
    for i in involved:
        comps[find(i)] += 1
    return {
        "prompts": len(rows),
        "prompts_sharing_at_least_one_normalized_40_char_window": len(involved),
        "distinct_pairs": len(pairs),
        "connected_components_among_those_prompts": len(comps),
        "top_five_pairs_by_shared_windows": [
            {"ids": [a, b], "shared_windows": n} for n, a, b in pairs[:5]
        ],
    }


def main():
    train = analyze(load(TRAIN))
    test = analyze(load(TEST))
    reviewer = {
        "train_prompts_sharing": 180,
        "train_distinct_pairs": 63,
        "test_prompts_sharing": 0,
    }
    match_prompts = train["prompts_sharing_at_least_one_normalized_40_char_window"] == 180
    match_pairs = train["distinct_pairs"] == 63
    match_test = test["prompts_sharing_at_least_one_normalized_40_char_window"] == 0 and test["distinct_pairs"] == 0
    note = (
        "D1 prompts sharing at least one normalized 40-character window with another D1 prompt: "
        + str(train["prompts_sharing_at_least_one_normalized_40_char_window"])
        + (" (matches the reviewer's 180). " if match_prompts else " (does not match the reviewer's 180). ")
        + "Distinct D1 pairs with at least one shared window: "
        + str(train["distinct_pairs"])
        + (" (matches the reviewer's 63). " if match_pairs else " (does not match the reviewer's 63). ")
        + "A pair is an unordered pair of prompt ids whose normalized 40-character windows intersect. "
        + "Those "
        + str(train["prompts_sharing_at_least_one_normalized_40_char_window"])
        + " prompts form "
        + str(train["connected_components_among_those_prompts"])
        + " connected components, so 63 is not that component count either. "
        + "Test set: "
        + str(test["prompts_sharing_at_least_one_normalized_40_char_window"])
        + " prompts and "
        + str(test["distinct_pairs"])
        + " pairs"
        + (" (matches the reviewer's 0). " if match_test else " (does not match the reviewer's 0). ")
        + "No prompt was rewritten."
    )
    out = {
        "ruling": "R-97",
        "normalization": "Unicode lowercasing, stripping, and collapsing whitespace, as in leak-check.json and freeze_prompts.norm.",
        "window": "contiguous 40-character window after normalization",
        "train": {"file": "prompts.jsonl", "sha256": sha(TRAIN), **train},
        "test": {"file": "../edtech-gen/prompts.jsonl", "sha256": sha(TEST), **test},
        "reviewer_figures": reviewer,
        "comparison": {
            "train_prompts_sharing_matches_180": match_prompts,
            "train_distinct_pairs_matches_63": match_pairs,
            "test_matches_0": match_test,
            "note": note,
        },
    }
    (HERE / "internal-overlap.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(note)
    print(json.dumps(train["top_five_pairs_by_shared_windows"], indent=2))


if __name__ == "__main__":
    main()
