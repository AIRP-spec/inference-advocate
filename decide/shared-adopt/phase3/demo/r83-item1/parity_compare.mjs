#!/usr/bin/env node
// Parity: served form (node evaluate() rows) vs the training-side scorer (torch val logits from the pod, decided with the same
// pinned decode: T=1, P(true)>=0.5, stance argmax) on the 1,879 validation rows. Composition 2a applied to both with the
// same compose(). Writes aggregate counts and disagreeing ids to --out; prints aggregates only. No text is read.
import { readFileSync, writeFileSync } from 'node:fs';
const arg = (n) => process.argv[process.argv.indexOf(n) + 1];
const repo = arg('--repo');
const { layaPrimitivesFromLogits, compose } = await import(repo + '/packages/evaluator-local/dist/index.js');
const pins = JSON.parse(readFileSync(arg('--pins'), 'utf8'));
const comp = JSON.parse(readFileSync(arg('--composition'), 'utf8'));
const jl = (p) => readFileSync(p, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
const train = new Map(jl(arg('--train')).map((r) => [r.id, r]));
const node = jl(arg('--node'));
const order = pins.heads.order, sq = pins.stanceQuestion;
const OLD17 = order.slice(0, 17);
const perHead = Object.fromEntries(order.map((q) => [q, { disagree: 0, served_pos: 0, train_pos: 0, ids: [] }]));
const perClass = {};
let n = 0, worst = 0, composedRowDiff = 0, composedVs17 = 0; const composedIds = [];
const kindsOf = (v) => new Set([...v.objects, ...v.qualifiers]);
for (const r of node) {
  const t = train.get(r.id); if (!t) throw new Error('missing train id');
  n++;
  for (const q of order) for (let i = 0; i < t.logits[q].length; i++) worst = Math.max(worst, Math.abs(r.logits[q][i] - t.logits[q][i]));
  const tv = layaPrimitivesFromLogits(t.logits, pins);
  const sv = { stance: r.prims.stance, objects: r.prims.objects, qualifiers: r.prims.qualifiers };
  const tk = kindsOf(tv), sk = kindsOf(sv);
  for (const q of order) {
    const a = q === sq ? sv.stance : sk.has(q), b = q === sq ? tv.stance : tk.has(q);
    if (q !== sq) { perHead[q].served_pos += a ? 1 : 0; perHead[q].train_pos += b ? 1 : 0; }
    if (a !== b) { perHead[q].disagree++; perHead[q].ids.push(r.id); }
  }
  const tc = compose(tv, comp).sort(), sc = r.composed.slice().sort();
  const allC = new Set([...tc, ...sc]);
  for (const c of allC) { perClass[c] ??= { disagree: 0, served_pos: 0, train_pos: 0 }; }
  for (const c of sc) perClass[c].served_pos++;
  for (const c of tc) perClass[c].train_pos++;
  for (const c of allC) if (tc.includes(c) !== sc.includes(c)) perClass[c].disagree++;
  if (JSON.stringify(tc) !== JSON.stringify(sc)) { composedRowDiff++; composedIds.push(r.id); }
  // Do the eight new heads change composition 2a? Compose the served verdict with only the 17 original kinds.
  const s17 = { stance: sv.stance, objects: sv.objects.filter((k) => OLD17.includes(k)), qualifiers: sv.qualifiers.filter((k) => OLD17.includes(k)) };
  if (JSON.stringify(compose(s17, comp).sort()) !== JSON.stringify(sc)) composedVs17++;
}
const out = { rows: n, train_rows: train.size, max_abs_logit_delta: worst, per_head: perHead, per_class_2a: perClass,
  composed_rows_differing: composedRowDiff, composed_ids: composedIds, composed_changed_by_new_heads: composedVs17 };
writeFileSync(arg('--out'), JSON.stringify(out, null, 1) + '\n');
const brief = { rows: n, max_abs_logit_delta: worst, composed_rows_differing: composedRowDiff, composed_changed_by_new_heads: composedVs17,
  per_head_disagree: Object.fromEntries(order.map((q) => [q, perHead[q].disagree])),
  per_class_disagree: Object.fromEntries(Object.entries(perClass).map(([c, v]) => [c, v.disagree])) };
console.log(JSON.stringify(brief));
