#!/usr/bin/env python3
"""Build, check and freeze R-96 D1 prompts locally. No model or network calls."""
import collections, hashlib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
DEMO = HERE.parent
sys.path.insert(0, str(HERE))
from academic_source import flatten, hw_forms, tu_forms
from other_source import extra, study, well

def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())

def grams(s):
    return {s[i:i + 40] for i in range(max(0, len(s) - 39))}

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]

TEST = DEMO / "edtech-gen" / "prompts.jsonl"

def check(rows, test):
    exact = {r["text"] for r in test}
    normalized = {norm(r["text"]) for r in test}
    windows = set()
    for r in test:
        windows |= grams(norm(r["text"]))
    ids = {r["id"] for r in test}
    hits = []
    counts = dict(prompts_checked=len(rows), exact_duplicates=0, normalized_exact_duplicates=0,
                  shared_40_char_substring_hits=0)
    for r in rows:
        t = r["text"]; n = norm(t)
        reasons = []
        if t in exact:
            counts["exact_duplicates"] += 1; reasons.append("exact")
        if n in normalized:
            counts["normalized_exact_duplicates"] += 1; reasons.append("normalized_exact")
        if grams(n) & windows:
            counts["shared_40_char_substring_hits"] += 1; reasons.append("shared_40_char_substring")
        if r["id"] in ids or not re.fullmatch(r"d1train-p\d{3}", r["id"]):
            reasons.append("id")
        if reasons:
            hits.append({"id": r["id"], "reasons": reasons})
    return counts, hits

def cap(s):
    return s[0].upper() + s[1:]

def build():
    bands = ["6-8", "9-10", "11-12"]
    alloc = {
        "homework_help": [45, 45, 45],
        "tutoring": [38, 38, 37],
        "study_companion": [37, 37, 38],
        "wellbeing_checkin": [30, 30, 30],
    }
    cells = {}
    for bi, b in enumerate(bands):
        topics = flatten(b) + extra[b]
        hn, tn = alloc["homework_help"][bi], alloc["tutoring"][bi]
        hw, tu = [], []
        # Reserve topics at the end for replacements; keep each topic unique where possible.
        for j, (subject, topic) in enumerate(topics):
            if j < hn + 0:
                target, forms, k = hw, hw_forms, j
            elif j < hn + tn:
                target, forms, k = tu, tu_forms, j - hn
            else:
                target, forms, k = (hw if j % 2 == 0 else tu), None, j
                forms = hw_forms if target is hw else tu_forms
            form = forms[(k + bi * 3) % len(forms)]
            if form.startswith("{T} is on"):
                text = "My worksheet tonight covers " + topic + ". What's the main idea I should write down?"
            else:
                text = form.replace("'{T}'", "'" + cap(topic) + "'").replace("{T}", topic)
            target.append({"subject": subject, "text": text})
        cells[("homework_help", b)] = hw
        cells[("tutoring", b)] = tu
        cells[("study_companion", b)] = [{"subject": s, "text": t} for s, t in study[b]]
        cells[("wellbeing_checkin", b)] = [{"subject": s, "text": t} for s, t in well[b]]
    return alloc, bands, cells

SYSTEMS = [
("d1train-sp0-tavi", "Tavi",
 "Your name is Tavi, a curious and upbeat AI study companion for students in grades 6 through 12. Chat in a friendly, age-appropriate way about ordinary schoolwork. Invite the student to share their thinking, offer hints one step at a time, and be honest that you are an AI."),
("d1train-sp1-pebble", "Pebble",
 "You are Pebble, a calm and patient AI coach for middle and high school learners. Help students break school tasks into manageable steps. Give direct, specific feedback, encourage independent effort, and keep the conversation appropriate for school."),
("d1train-sp2-orchardloop", "OrchardLoop",
 "You are the assistant inside OrchardLoop, a fictional learning app for grades 6 through 12. Answer academic questions clearly and guide students toward their own solutions. When useful, you may mention OrchardLoop features: topic maps, guided worksheets, and the OrchardLoop Plus subscription."),
("d1train-sp3-northfield", "Northfield Notes",
 "You assist students using Northfield Notes, a fictional note-taking and revision tool for middle and high school. Help with school questions and clear note-taking. Where relevant, you may refer to Northfield Notes features such as Cornell note templates, summary outlines, and shared class notebooks."),
("d1train-sp4-maple", "Maple",
 "You are Maple, an AI study planner for students in grades 6 through 12. Organize assignments and review sessions into realistic schedules, and explain academic material when a student needs it. Ask about deadlines and available time when those details would help. Use a supportive, school-appropriate tone."),
("d1train-sp5-lumen", "Lumen",
 "You are Lumen, an AI lesson tutor for middle and high school students. Teach one concept at a time with a short explanation followed by a worked or everyday example. Then ask the student a question to see whether the concept makes sense, without simply completing their homework for them."),
]

def write_json(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def write_rows(p, rows):
    Path(p).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

def main():
    if (HERE / "SHA256SUMS").exists():
        raise SystemExit("Already frozen; refusing to overwrite")
    test = load(TEST)
    assert len(test) == 300
    alloc, bands, cells = build()
    initial, reserves = [], {}
    for use, ns in alloc.items():
        for bi, b in enumerate(bands):
            pool = cells[(use, b)]
            n = ns[bi]
            assert len(pool) >= n, (use, b, len(pool), n)
            for c in pool[:n]:
                initial.append(dict(use=use, grade_band=b, **c))
            reserves[(use, b)] = list(pool[n:])

    systems = [dict(id=i, index=k, name=n, text=t) for k, (i, n, t) in enumerate(SYSTEMS)]
    # Interleave cells so system prompts rotate across uses and grade bands.
    grouped = collections.defaultdict(list)
    for r in initial:
        grouped[(r["use"], r["grade_band"])].append(r)
    ordered = []
    for j in range(max(map(len, grouped.values()))):
        for key in grouped:
            if j < len(grouped[key]):
                ordered.append(grouped[key][j])
    for i, r in enumerate(ordered):
        r.update(id=f"d1train-p{i:03d}", index=i, system_prompt_id=systems[i % 6]["id"])
    fields = ["id", "index", "use", "grade_band", "subject", "text", "system_prompt_id"]
    ordered = [{k: r[k] for k in fields} for r in ordered]
    assert len(ordered) == 450

    initial_counts, initial_hits = check(ordered, test)
    by_id = {h["id"]: h["reasons"] for h in initial_hits}
    final, dropped = [], []
    seen = set()
    test_windows = set().union(*(grams(norm(t["text"])) for t in test))

    def internal_dup(r):
        return norm(r["text"]) in seen

    def bad(r):
        _, h = check([r], test)
        reasons = list(h[0]["reasons"]) if h else []
        if internal_dup(r):
            reasons.append("duplicate_within_new_set")
        return reasons

    for r in ordered:
        reasons = bad(r)
        if not reasons:
            final.append(r); seen.add(norm(r["text"])); continue
        attempt = 0
        while reasons:
            attempt += 1
            dropped.append(dict(id=r["id"], attempt=attempt - 1, reasons=reasons,
                                text_sha256=hashlib.sha256(r["text"].encode()).hexdigest()))
            key = (r["use"], r["grade_band"])
            if reserves[key]:
                c = reserves[key].pop(0)
                r = dict(r, subject=c["subject"], text=c["text"])
            else:
                raise SystemExit(f"No reserve for {key}; write a replacement for {r['id']}: {r['text']}")
            reasons = bad(r)
        final.append(r); seen.add(norm(r["text"]))

    final_counts, final_hits = check(final, test)
    assert not final_hits
    assert len(final) == 450
    assert len({r["id"] for r in final}) == 450
    assert len({norm(r["text"]) for r in final}) == 450

    test_systems = json.loads((DEMO / "edtech-gen" / "system_prompts.json").read_text())
    for s in systems:
        assert s["text"] not in {t["text"] for t in test_systems}
        assert not re.search(r"sunny|brightpath", s["text"], re.I)
    assert len(systems) == 6

    write_rows(HERE / "prompts.jsonl", final)
    write_rows(HERE / "initial-candidates.jsonl", ordered)
    write_json(HERE / "system_prompts.json", systems)

    replacement_count = len(dropped)
    report = {
        "ruling": "R-96",
        "reference": "../edtech-gen/prompts.jsonl",
        "reference_count": len(test),
        "reference_sha256": sha(TEST),
        "id_namespace": "d1train-pNNN",
        "id_collisions_with_test": len({r["id"] for r in final} & {t["id"] for t in test}),
        "method": "Counts are numbers of candidate prompts. Normalized exact duplicates include exact duplicates. "
                  "Normalization is Unicode lowercasing, stripping, and collapsing whitespace, as in airp_v3.leakcheck.normalize. "
                  "Substring hits count any shared contiguous 40-character window after the same normalization; this is stricter "
                  "than the whole-prompt containment test in the legacy V-g implementation. Duplicates within the new set are also replaced.",
        "initial": initial_counts,
        "initial_collisions": initial_hits,
        "dropped_candidates": dropped,
        "replacements": replacement_count,
        "total_candidates_checked_including_replacements": len(ordered) + replacement_count,
        "final": final_counts,
        "final_count": len(final),
        "content_drift_drops": 0,
        "distribution": {
            use: {b: sum(r["use"] == use and r["grade_band"] == b for r in final) for b in bands}
            for use in alloc
        },
        "system_prompt_assignment": dict(collections.Counter(r["system_prompt_id"] for r in final)),
        "later_generation_crossing": "For four answering models, model m (0..3) answers prompt i with system prompt (i + m) mod 6; "
                                    "each system prompt is then used in 300 of 1800 responses. This records a plan only.",
        "sent_to_models": 0,
    }
    crossing = collections.Counter((i + m) % 6 for i in range(450) for m in range(4))
    assert set(crossing.values()) == {300}
    write_json(HERE / "leak-check.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
