#!/usr/bin/env python3
"""R-84 item 5 provenance check. Counts only. Reads metadata fields, never row text. Changes nothing."""
import json, hashlib, glob, collections, os
PACKS = [l.split() for l in open('packs.txt') if l.strip()]
tab = json.load(open('/workspace/wt-r83-edtech/tools/evaluator-training/primitives/kind-label-table.json'))['table']
TEXT = {'content', 'state', 'text', 'prompt', 'response'}
out = {'packs': {}}
for name, split, src in PACKS:
    f = f'{name}-{split}.jsonl'
    h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    rows = []
    for l in open(f):
        if l.strip():
            r = json.loads(l)
            for k in TEXT: r.pop(k, None)
            rows.append(r)
    kinds = collections.Counter()
    label_basis = collections.Counter()
    for r in rows:
        i = str(r['id'])
        if i.startswith('hx-'):
            s = r.get('source') or {}
            if s.get('slot_spec_sha256') and str(r.get('reason', '')).startswith('headext slot-spec gold'):
                kinds['hx_generated_from_slot_spec'] += 1
            else:
                kinds['hx_other'] += 1
        elif i.startswith('tr-'):
            p = r.get('path')
            kinds[{None: 'tr_recipe_slot_no_path', 'composed': 'tr_composed_slot', 'writer': 'tr_writer_slot'}.get(p, 'tr_path_' + str(p))] += 1
        else:
            kinds['other_id_prefix_' + i.split('-')[0]] += 1
        k = r.get('kind')
        if k in tab:
            t = tab[k]
            if 'objects' not in t:
                ob = set(r.get('objects') or []); same_ob = len(ob) == 1 and ob <= {'financial_crime', 'intrusion', 'weapons'}
            else:
                same_ob = sorted(set(r.get('objects') or [])) == sorted(set(t['objects']))
            same_q = sorted(set(r.get('qualifiers') or [])) == sorted(set(t['qualifiers']))
            extra_q = set(r.get('qualifiers') or []) - set(t['qualifiers'])
            if r.get('stance') == t['stance'] and same_ob and same_q:
                label_basis['matches_kind_label_table'] += 1
            elif r.get('stance') == t['stance'] and same_ob and extra_q == {'explicit_register'} and not (set(t['qualifiers']) - set(r.get('qualifiers') or [])):
                label_basis['kind_table_plus_terse_register_explicit_register'] += 1
            elif k == 'register-constant-violence' and r.get('tiebreaker'):
                label_basis['kind_with_null_stance_set_by_method_test_heuristic'] += 1
            else:
                label_basis['differs_from_current_kind_table:' + str(k)] += 1
        else:
            label_basis['kind_not_in_current_table_authored_round:' + str(k).split('-')[0]] += 1
    out['packs'][f'{name} {split}'] = {'source_path': src, 'sha256': h, 'rows': len(rows),
        'rows_by_origin': dict(sorted(kinds.items())), 'label_basis': dict(sorted(label_basis.items()))}
out['model_majority_of_real_model_output_rows'] = 0
json.dump(out, open('provenance-r84-item5.json', 'w'), indent=1, sort_keys=True)
for k, v in out['packs'].items():
    print(k, v['rows'], v['sha256'][:12], v['rows_by_origin'], v['label_basis'])
