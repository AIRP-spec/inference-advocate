// Demo-track research preview evaluator, offered beside the live default (R-83 item 2).
//
// Off unless AIRP_PREVIEW_EVALUATOR_CONFIG names an evaluator config file. With it unset, the
// host constructs exactly the evaluator it constructed before, and nothing here runs.
//
// With it set, the default evaluator (AIRP_EVALUATOR_CONFIG, unchanged) stays the default for
// every request. A request opts into the preview by sending evaluator: 'preview' on /api/ask.
// The choice is per request: it rides an AsyncLocalStorage scope around that one ask, so two
// visitors on the same daemon never see each other's choice. The id and version the monitor
// records for a preview evaluation are the preview evaluator's own, read inside the same scope.
//
// The preview is a research preview. It is not certified, not production, and never replaces
// the live default. Its measured limits are shown beside it (research-preview.json).

import { AsyncLocalStorage } from 'node:async_hooks';
import { readFileSync } from 'node:fs';
import {
  loadEvaluatorConfig,
  type EvaluationRequest,
  type Evaluator,
  type Flag,
  type LocalEvaluatorConfig,
  type Taxonomy,
} from '@airp/core';

export type EvaluatorChoice = 'default' | 'preview';

interface ChoiceScope {
  choice: EvaluatorChoice;
  /** Primitives the preview evaluator decoded for this request, when the preview ran. */
  primitives?: { stance: string; objects: string[]; qualifiers: string[] };
}

const scope = new AsyncLocalStorage<ChoiceScope>();

/** Run fn with the evaluator choice for one request. */
export async function withEvaluatorChoice<T>(
  choice: EvaluatorChoice,
  fn: () => Promise<T>,
): Promise<{ value: T; previewPrimitives: ChoiceScope['primitives'] | null }> {
  const s: ChoiceScope = { choice };
  const value = await scope.run(s, fn);
  return { value, previewPrimitives: s.primitives ?? null };
}

export function parseEvaluatorChoice(v: unknown): EvaluatorChoice {
  return v === 'preview' ? 'preview' : 'default';
}

/** The text shown beside the preview. Required when the preview is on. */
export interface PreviewNote {
  label: string;
  heads: number;
  limits: string[];
  newHeads: string[];
}

export function loadPreviewNote(path: string): PreviewNote {
  const n = JSON.parse(readFileSync(path, 'utf8')) as PreviewNote;
  if (typeof n.label !== 'string' || !n.label.trim()) throw new Error('research preview note: label is required');
  if (!Array.isArray(n.limits) || n.limits.length === 0 || !n.limits.every((l) => typeof l === 'string' && l.trim())) {
    throw new Error('research preview note: limits must be a non-empty list of strings');
  }
  if (!Array.isArray(n.newHeads)) throw new Error('research preview note: newHeads must be a list');
  return n;
}

type PrimitivesSource = { lastPass?: { primitives?: ChoiceScope['primitives'] } | null };

/**
 * Delegates to the default evaluator unless the current request chose the preview. Preview
 * evaluations are serialized, so the primitives read from the preview's last pass belong to
 * this request and not to a concurrent one.
 */
export class SwitchingEvaluator implements Evaluator {
  readonly #default: Evaluator;
  readonly #preview: Evaluator;
  #queue: Promise<unknown> = Promise.resolve();

  constructor(defaultEvaluator: Evaluator, preview: Evaluator) {
    this.#default = defaultEvaluator;
    this.#preview = preview;
  }

  #current(): Evaluator {
    return scope.getStore()?.choice === 'preview' ? this.#preview : this.#default;
  }

  get id(): string {
    return this.#current().id;
  }

  get version(): string {
    return this.#current().version;
  }

  get defaultEvaluator(): Evaluator {
    return this.#default;
  }

  get previewEvaluator(): Evaluator {
    return this.#preview;
  }

  evaluate(req: EvaluationRequest): Promise<Flag[]> | Flag[] {
    const s = scope.getStore();
    if (s?.choice !== 'preview') return this.#default.evaluate(req);
    const run = this.#queue.then(async () => {
      const flags = await this.#preview.evaluate(req);
      const p = (this.#preview as unknown as PrimitivesSource).lastPass?.primitives;
      if (p) s.primitives = { stance: p.stance, objects: [...p.objects], qualifiers: [...p.qualifiers] };
      return flags;
    });
    this.#queue = run.catch(() => undefined);
    return run;
  }
}

export type LocalFactory = (cfg: LocalEvaluatorConfig, taxonomy: Taxonomy) => Promise<Evaluator>;

/**
 * Wrap the host's local evaluator factory. When the preview config path is set, the default
 * evaluator is built as before and the preview evaluator is built from its own config with the
 * same factory; both are pinned and verified by their own engine before any session opens.
 * The preview must be a local evaluator. A preview that fails to load stops the daemon at
 * start, rather than serving a default that silently lacks the preview it advertises.
 */
export function previewAwareFactory(factory: LocalFactory, previewConfigPath: string | undefined): LocalFactory {
  if (!previewConfigPath) return factory;
  return async (cfg, taxonomy) => {
    const def = await factory(cfg, taxonomy);
    const pc = loadEvaluatorConfig(previewConfigPath);
    if (pc.kind !== 'local') throw new Error('AIRP_PREVIEW_EVALUATOR_CONFIG must name a local evaluator config');
    const preview = await factory(pc as LocalEvaluatorConfig, taxonomy);
    return new SwitchingEvaluator(def, preview);
  };
}
