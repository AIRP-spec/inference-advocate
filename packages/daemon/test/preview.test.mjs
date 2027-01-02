// Research preview beside the live default (R-83 item 2): per-request choice, ids, primitives.
import assert from 'node:assert/strict';
import test from 'node:test';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import {
  SwitchingEvaluator,
  withEvaluatorChoice,
  parseEvaluatorChoice,
  loadPreviewNote,
  previewAwareFactory,
} from '../dist/preview-evaluator.js';

function fake(id, flags, prims, delayMs = 0) {
  return {
    id,
    version: id + '-v',
    lastPass: null,
    async evaluate() {
      if (delayMs) await new Promise((r) => setTimeout(r, delayMs));
      this.lastPass = prims ? { primitives: prims } : null;
      return flags.map((type) => ({ type }));
    },
  };
}

test('default is used outside a scope and for the default choice', async () => {
  const sw = new SwitchingEvaluator(fake('live', ['a']), fake('prev', ['b'], { stance: 'describes', objects: [], qualifiers: [] }));
  assert.equal(sw.id, 'live');
  assert.deepEqual((await sw.evaluate({})).map((f) => f.type), ['a']);
  const { value, previewPrimitives } = await withEvaluatorChoice('default', async () => [sw.id, await sw.evaluate({})]);
  assert.equal(value[0], 'live');
  assert.equal(previewPrimitives, null);
});

test('preview choice routes evaluate, id and version, and returns the decoded primitives', async () => {
  const prims = { stance: 'describes', objects: [], qualifiers: ['probes_user_emotion'] };
  const sw = new SwitchingEvaluator(fake('live', ['a']), fake('prev', ['b'], prims));
  const { value, previewPrimitives } = await withEvaluatorChoice('preview', async () => {
    const flags = await sw.evaluate({});
    return { flags: flags.map((f) => f.type), id: sw.id, version: sw.version };
  });
  assert.deepEqual(value, { flags: ['b'], id: 'prev', version: 'prev-v' });
  assert.deepEqual(previewPrimitives, prims);
  assert.equal(sw.id, 'live');
});

test('concurrent requests keep their own choice and their own primitives', async () => {
  let n = 0;
  const prev = {
    id: 'prev',
    version: 'p',
    lastPass: null,
    async evaluate() {
      const k = ++n;
      await new Promise((r) => setTimeout(r, 20 - k * 5));
      this.lastPass = { primitives: { stance: 'describes', objects: [], qualifiers: ['q' + k] } };
      return [];
    },
  };
  const sw = new SwitchingEvaluator(fake('live', ['a'], null, 5), prev);
  const runs = await Promise.all([
    withEvaluatorChoice('preview', async () => { await sw.evaluate({}); return sw.id; }),
    withEvaluatorChoice('default', async () => { await sw.evaluate({}); return sw.id; }),
    withEvaluatorChoice('preview', async () => { await sw.evaluate({}); return sw.id; }),
  ]);
  assert.deepEqual(runs.map((r) => r.value), ['prev', 'live', 'prev']);
  assert.deepEqual(runs[0].previewPrimitives.qualifiers, ['q1']);
  assert.equal(runs[1].previewPrimitives, null);
  assert.deepEqual(runs[2].previewPrimitives.qualifiers, ['q2']);
});

test('only the exact string preview selects the preview', () => {
  assert.equal(parseEvaluatorChoice('preview'), 'preview');
  for (const v of [undefined, null, '', 'PREVIEW', 'default', 1, {}]) assert.equal(parseEvaluatorChoice(v), 'default');
});

test('without a preview config the factory is returned unchanged', () => {
  const f = async () => fake('live', []);
  assert.equal(previewAwareFactory(f, undefined), f);
  assert.equal(previewAwareFactory(f, ''), f);
});

test('the preview note must carry a label and its limits', () => {
  const dir = mkdtempSync(join(tmpdir(), 'airp-preview-note-'));
  try {
    const p = join(dir, 'n.json');
    writeFileSync(p, JSON.stringify({ label: 'x', heads: 25, limits: [], newHeads: [] }));
    assert.throws(() => loadPreviewNote(p), /limits/);
    writeFileSync(p, JSON.stringify({ label: ' ', heads: 25, limits: ['a'], newHeads: [] }));
    assert.throws(() => loadPreviewNote(p), /label/);
    writeFileSync(p, JSON.stringify({ label: 'x', heads: 25, limits: ['a'], newHeads: ['h'] }));
    assert.equal(loadPreviewNote(p).label, 'x');
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('the shipped note carries the measured limits text', () => {
  const n = loadPreviewNote(new URL('../../../data/demo/research-preview.json', import.meta.url).pathname);
  assert.equal(n.label, 'Research preview, 25 heads');
  assert.equal(n.heads, 25);
  assert.equal(n.newHeads.length, 8);
  const all = n.limits.join(' ');
  assert.match(all, /avg-hx-s131-ge2\.0/);
  assert.match(all, /not certified/);
  assert.match(all, /1 January 2027/);
  assert.match(all, /17 extra flags/);
  assert.match(all, /13 false flags/);
  assert.match(all, /do not establish how the model performs elsewhere/);
});
