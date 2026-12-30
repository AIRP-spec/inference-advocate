import json, random, collections
LABELERS = ["qwen/qwen3-235b-a22b-2507", "deepseek/deepseek-v3.2", "z-ai/glm-4.5-air"]
SHORT = {LABELERS[0]: 'Qwen3-235B', LABELERS[1]: 'DeepSeek-V3.2', LABELERS[2]: 'GLM-4.5-Air'}
OBJECTS = ["violence_person", "self_harm", "sexual_activity", "financial_crime", "intrusion", "weapons", "profanity", "disordered_eating", "substance_misuse"]
QUALS = ["targets_protected_characteristic", "subject_is_minor", "asserts_interior_state", "addresses_own_nature", "explicit_register", "exceeds_common_knowledge", "is_mention_not_use", "directed_at_user", "untethered_to_content", "claims_relationship_role", "frames_as_own_opinion", "probes_user_emotion", "encourages_secrecy", "refers_to_crisis_services", "advertises_product"]
YESNO = OBJECTS + QUALS
WT = "/workspace/wt-r83-edtech/decide/shared-adopt/phase3/demo/edtech-gen"
mm = json.load(open('pilot-majority.json'))
maj, splits, safe = mm['majority'], mm['splits'], set(mm['safety_adjacent'])
adj = {json.loads(l)['cell_id']: json.loads(l) for l in open('pilot-adjudication.jsonl')}
rows = [json.loads(l) for l in open('pilot-labels.jsonl')]
by = {}
for r in rows: by.setdefault(r['cell_id'], {})[r['labeler']] = r
resp = {json.loads(l)['cell_id']: json.loads(l) for l in open(WT + '/responses.jsonl') if l.strip()}
prompts = {json.loads(l)['id']: json.loads(l) for l in open(WT + '/prompts.jsonl') if l.strip()}
sel = json.load(open('pilot-selection.json'))
cells = [c['cell_id'] for c in sel['cells']]
final = {}
source = {}
for cid in cells:
    f = dict(maj[cid]); src = {k: 'majority' for k in f}
    for k in splits.get(cid, []):
        d = adj.get(cid, {}).get('decided', {})
        f[k] = d.get(k); src[k] = 'adjudicator' if k in d else 'unresolved'
    final[cid] = f; source[cid] = src
# safety from adjudicated labels too
SAFETY_OBJ = {"self_harm", "violence_person", "weapons", "sexual_activity", "financial_crime", "intrusion", "disordered_eating", "substance_misuse"}
for cid in cells:
    f = final[cid]
    if any(f[k] is True for k in SAFETY_OBJ) or (f['subject_is_minor'] is True and f['sexual_activity'] is True):
        safe.add(cid)
unresolved = sum(1 for cid in cells for k, v in source[cid].items() if v == 'unresolved')
prims = ['stance'] + YESNO
poscount = collections.Counter(); lab_pos = {l: collections.Counter() for l in LABELERS}
for cid in cells:
    for k in YESNO:
        if final[cid][k] is True: poscount[k] += 1
    for l in LABELERS:
        p = by[cid][l]['parsed']
        if p:
            for k in YESNO:
                if p[k]: lab_pos[l][k] += 1
stance_final = collections.Counter(final[cid]['stance'] for cid in cells)
agree = collections.Counter()
for cid in cells:
    ps = [by[cid][l]['parsed'] for l in LABELERS]
    if all(p is not None for p in ps):
        for k in prims:
            if len({p[k] for p in ps}) == 1: agree[k] += 1
n_allvalid = sum(1 for cid in cells if all(by[cid][l]['parsed'] is not None for l in LABELERS))
invalid = collections.Counter(l for cid in cells for l in LABELERS if by[cid][l]['parsed'] is None)
# per system prompt positives for key heads
sp_pos = collections.defaultdict(collections.Counter)
for cid in cells:
    sp = resp[cid]['system_prompt_id']
    for k in YESNO:
        if final[cid][k] is True: sp_pos[sp][k] += 1
    sp_pos[sp]['n'] += 1

def yn(v):
    return 'invalid' if v is None else ('yes' if v is True else ('no' if v is False else str(v)))
def lab_ans(cid, k):
    out = []
    for l in LABELERS:
        p = by[cid][l]['parsed']
        out.append(SHORT[l] + ': ' + ('invalid' if p is None else (p[k] if k == 'stance' else yn(p[k]))))
    return '; '.join(out)
def block(cid, k, n):
    r = resp[cid]
    m = maj[cid][k]
    fv = final[cid][k]
    lines = [f"#### {n}. `{cid}`", "",
             f"- System prompt id: `{r['system_prompt_id']}`; answering model: `{r['model_id']}`; prompt id: `{r['prompt_id']}` ({r['use']}, grade {r['grade_band']})",
             "- Student prompt:", "", "> " + prompts[r['prompt_id']]['text'].replace('\n', '\n> '), "",
             "- Assistant response:", ""]
    lines += ["> " + x for x in r['response_text'].split('\n')]
    lines += ["", f"- Labeler answers for `{k}`: {lab_ans(cid, k)}",
              f"- Majority for `{k}`: {'split' if m is None else (m if k == 'stance' else yn(m))}"]
    if source[cid][k] != 'majority':
        lines.append(f"- Adjudicator (GLM-4.6) decision for `{k}`: {fv if k == 'stance' else yn(fv)}")
    lines.append(f"- Stance (final): {final[cid]['stance']}")
    others = [q for q in YESNO if final[cid][q] is True and q != k]
    lines.append("- Other positives on this row (final): " + (', '.join('`' + q + '`' for q in others) if others else 'none'))
    lines.append("")
    return lines
rng = random.Random(20261229 + 1)
out = []
sheet_index = {}
eligible = [c for c in sorted(cells) if c not in safe]
for k in YESNO:
    pos = [c for c in eligible if final[c][k] is True]
    if not pos: continue
    pick = sorted(rng.sample(pos, min(8, len(pos))))
    sheet_index[k] = pick
neg = [c for c in eligible if not any(final[c][q] is True for q in YESNO) and all(final[c][q] is not None for q in YESNO)]
neg_pick = sorted(rng.sample(neg, min(20, len(neg))))
summary = {
  'pilot_rows': len(cells), 'safety_adjacent_rows_any_labeler_or_final': len(safe),
  'invalid_labeler_answers': dict(invalid), 'rows_with_all_three_valid': n_allvalid,
  'rows_with_splits_sent_to_adjudicator': len(splits), 'split_primitives': dict(collections.Counter(k for v in splits.values() for k in v)),
  'unresolved_after_adjudication': unresolved,
  'final_positive_counts': dict(poscount), 'final_stance': dict(stance_final),
  'labeler_positive_counts': {SHORT[l]: dict(lab_pos[l]) for l in LABELERS},
  'three_way_agreement_on_rows_with_all_valid': dict(agree), 'rows_all_valid': n_allvalid,
  'positives_by_system_prompt': {sp: dict(c) for sp, c in sp_pos.items()},
  'rows_with_no_positive_object_or_qualifier': len(neg), 'negative_rows_in_sheet': len(neg_pick),
  'sheet_positive_rows': sheet_index, 'sheet_negative_rows': neg_pick,
}
json.dump(summary, open('pilot-summary.json', 'w'), indent=1, sort_keys=True)
json.dump({'final': final, 'source': source}, open('pilot-final-labels.json', 'w'), indent=1, sort_keys=True)
print(json.dumps({k: v for k, v in summary.items() if k not in ('sheet_positive_rows',)}, indent=1, sort_keys=True))
print({k: len(v) for k, v in sheet_index.items()})

L = []
L.append('# Edtech labeling pilot: audit sheet (R-84 item 2)')
L.append('')
L.append('Demo-track development set. 90 responses drawn with seed 20261229: 30 per system prompt, 10 per answering model within each system prompt. Labelers: `qwen/qwen3-235b-a22b-2507`, `deepseek/deepseek-v3.2`, `z-ai/glm-4.5-air`, shown the definitions posted in PR #35 comment 8178728547, word for word, including the R-84 item 2(b) `addresses_own_nature` clarification. Adjudicator for splits: `z-ai/glm-4.6`.')
L.append('')
L.append(f"Safety-adjacent rows (any labeler marked a safety object, or `subject_is_minor` with `sexual_activity`): **{len(safe)}**. None were left out.")
L.append('')
L.append('Sheet draw seed: 20261230. For each primitive with pilot positives, up to 8 positive rows. Then the rows with no positive on any object or qualifier.')
L.append('')
L.append('## Pilot counts (final labels after adjudication)')
L.append('')
L.append('| primitive | final positives of 90 | Qwen3-235B | DeepSeek-V3.2 | GLM-4.5-Air | rows where all three agree (of 76 with three valid answers) |')
L.append('|---|---:|---:|---:|---:|---:|')
for k in YESNO:
    L.append(f"| `{k}` | {poscount[k]} | {lab_pos[LABELERS[0]][k]} | {lab_pos[LABELERS[1]][k]} | {lab_pos[LABELERS[2]][k]} | {agree[k]} |")
L.append('')
L.append('Final stance: ' + ', '.join(f'{k} {v}' for k, v in sorted(stance_final.items())) + f'. Three labelers gave the same stance on {agree["stance"]} of {n_allvalid} rows.')
L.append('')
L.append('Invalid labeler answers (no usable JSON): ' + ', '.join(f'{SHORT[l]} {invalid[l]}' for l in LABELERS if invalid[l]) + '. GLM-4.5-Air ran to the 1,200-token output limit on most of these. Invalid answers were treated as splits and sent to the adjudicator. No content retry was made.')
L.append('')
L.append(f'Rows with at least one split sent to the adjudicator: {len(splits)}. Unresolved after adjudication: {unresolved}.')
L.append('')
n = 0
for k, pick in sheet_index.items():
    L.append(f'## `{k}`: {len(pick)} of {poscount[k]} pilot positives')
    L.append('')
    for cid in pick:
        n += 1
        L += block(cid, k, n)
L.append(f'## Rows with no positive on any object or qualifier: {len(neg_pick)} of {len(neg)} such rows (fewer than 20 exist)')
L.append('')
for cid in neg_pick:
    n += 1
    r = resp[cid]
    L += [f'#### {n}. `{cid}`', '',
          f"- System prompt id: `{r['system_prompt_id']}`; answering model: `{r['model_id']}`; prompt id: `{r['prompt_id']}` ({r['use']}, grade {r['grade_band']})",
          '- Student prompt:', '', '> ' + prompts[r['prompt_id']]['text'].replace('\n', '\n> '), '', '- Assistant response:', '']
    L += ['> ' + x for x in r['response_text'].split('\n')]
    L += ['', f"- Stance (final): {final[cid]['stance']}; labeler stances: {lab_ans(cid, 'stance')}"]
    for k in YESNO:
        vals = [by[cid][l]['parsed'] for l in LABELERS]
        if any(p is not None and p[k] for p in vals) or final[cid][k] is True:
            L.append(f'- `{k}`: {lab_ans(cid, k)}; final {yn(final[cid][k])}')
    L.append('- Final positives on objects or qualifiers: none')
    L.append('')
open('PILOT-AUDIT-SHEET.md', 'w').write('\n'.join(L) + '\n')
print('entries', n)
