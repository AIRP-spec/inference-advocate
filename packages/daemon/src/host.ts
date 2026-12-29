// The advocate host session: core opened once, API operations as function calls.
//
// Paper: steps 1 and 12.
// Desktop packaging constructs HostSession in-process in the Node launcher and reaches it
// from the Tauri UI shell over host-rpc.ts (loopback NDJSON, not HTTP). The browser-tab UI
// still reaches the same methods through the loopback HTTP daemon (server.ts).
//
// Why this file exists separately from server.ts. The daemon is an HTTP surface because the
// UI runs in a browser tab that cannot open SQLite. Desktop packaging wants the same
// operations as library calls. Extracting the session means the HTTP server and the desktop
// RPC bridge share one implementation.

import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import {
  Jurisdiction,
  ProviderRegistry,
  type ExchangeResult,
  type ExchangeStage,
  type OpenedAdvocate,
  type ProviderConfig,
} from '@airp/core';
import { openAdvocate } from '@airp/store-sqlite';
import { localEvaluatorFactory } from './local-evaluator-factory.js';
import {
  loadPreviewNote,
  parseEvaluatorChoice,
  previewAwareFactory,
  SwitchingEvaluator,
  withEvaluatorChoice,
  type EvaluatorChoice,
  type PreviewNote,
} from './preview-evaluator.js';

export interface HostPaths {
  dataDir: string;
  runDir: string;
  providersPath: string;
  storePath: string;
  devKeyfile: string;
  jurisdictionId: string;
}

export interface PinnedNotice {
  notice: ExchangeResult['decision']['notices'][number];
  raisedAt: string;
}

/**
 * Hooks the HTTP daemon uses to drive the delivery indicator while an exchange runs. A stage
 * name and a scalar: see progress.ts for why this is the entire surface.
 */
export interface AskHooks {
  onStage?: (stage: ExchangeStage) => void;
  onArrival?: (activity: number) => void;
}

/**
 * Gaps that belong to how the advocate is packaged, not to openAdvocate itself.
 * Surfaced the same way as core warnings so the UI does not invent a second channel.
 */
export function packagingWarnings(env: NodeJS.ProcessEnv = process.env): string[] {
  const out: string[] = [];
  if (env['AIRP_DESKTOP'] === '1') {
    out.push(
      'desktop packaging runs HostSession in-process in the Node launcher (library calls over a loopback RPC socket into the Tauri UI shell); HostSession is not embedded inside the Tauri binary, which would need an in-process JS runtime or a Rust port of the host and store',
    );
  }
  return out;
}

/**
 * Named operations shared by the HTTP daemon and the desktop HostSession RPC bridge.
 * Keeping the method table in one place means the two seams cannot drift.
 */
export async function dispatchHostMethod(
  host: HostSession,
  method: string,
  params: Record<string, unknown> = {},
): Promise<unknown> {
  switch (method) {
    case 'state':
      return host.state();
    case 'policy':
      return { markdown: host.policyMarkdown() };
    case 'transcript':
      return host.transcript();
    case 'ask':
      return host.ask(
        String(params['providerId'] ?? ''),
        String(params['text'] ?? ''),
        {},
        parseEvaluatorChoice(params['evaluator']),
      );
    case 'release': {
      const actor = params['actor'] === 'custodian' ? 'custodian' : 'self';
      return host.release(
        String(params['providerId'] ?? ''),
        String(params['responseId'] ?? ''),
        actor,
      );
    }
    case 'session.new':
      return host.newSession();
    case 'attestations.set':
      return host.setIsAdult(Boolean(params['isAdult']));
    case 'transport.set':
      return host.setWithholdUnverifiedContent(Boolean(params['withholdUnverifiedContent']));
    case 'reputation.reset': {
      const providerId = params['providerId'];
      return host.resetReputation(
        typeof providerId === 'string' && providerId.length > 0 ? providerId : undefined,
      );
    }
    case 'jurisdiction.set':
      return host.setJurisdiction(String(params['jurisdictionId'] ?? ''));
    case 'demo.script': {
      const action = params['action'];
      if (action !== 'reset' && action !== 'arm' && action !== 'state') {
        return {
          ok: false,
          reason: 'demo.script action must be reset, arm, or state',
        };
      }
      const providerId = params['providerId'];
      return host.controlDemoScript(
        action,
        typeof providerId === 'string' && providerId.length > 0 ? providerId : undefined,
      );
    }
    case 'export': {
      const floor = params['floor'];
      const n =
        floor === undefined || floor === null || floor === '' ? undefined : Number(floor);
      return host.exportView(n !== undefined && Number.isFinite(n) ? n : undefined);
    }
    default:
      throw new Error(`unknown host method: ${method}`);
  }
}

function demoScriptRequest(action: 'reset' | 'arm' | 'state'): {
  method: 'GET' | 'POST';
  path: string;
} {
  if (action === 'state') return { method: 'GET', path: 'demo/state' };
  if (action === 'arm') return { method: 'POST', path: 'demo/arm-mismatch' };
  return { method: 'POST', path: 'demo/reset' };
}

export class HostSession {
  readonly opened: OpenedAdvocate;
  readonly paths: HostPaths;
  readonly pinned: PinnedNotice[] = [];
  private readonly packaging: string[];
  /** Research preview beside the live default (R-83). Null unless AIRP_PREVIEW_EVALUATOR_CONFIG is set. */
  readonly preview: { evaluator: SwitchingEvaluator; note: PreviewNote } | null;

  constructor(
    paths: HostPaths,
    packaging: string[],
    opened: OpenedAdvocate,
    preview: { evaluator: SwitchingEvaluator; note: PreviewNote } | null = null,
  ) {
    this.paths = paths;
    this.packaging = packaging;
    this.opened = opened;
    this.preview = preview;
  }

  static async create(paths: HostPaths, packaging: string[] = packagingWarnings()): Promise<HostSession> {
    const previewPath = process.env['AIRP_PREVIEW_EVALUATOR_CONFIG'] || undefined;
    // The note is read before any model loads, so a preview without its limits text never starts.
    const note = previewPath
      ? loadPreviewNote(process.env['AIRP_PREVIEW_NOTE'] || join(paths.dataDir, 'demo', 'research-preview.json'))
      : null;
    const built: { switching: SwitchingEvaluator | null } = { switching: null };
    const factory = previewAwareFactory(localEvaluatorFactory, previewPath);
    const opened = await openAdvocate({
      dataDir: paths.dataDir,
      storePath: paths.storePath,
      providersPath: paths.providersPath,
      jurisdictionId: paths.jurisdictionId,
      devKeyfile: paths.devKeyfile,
      localEvaluatorFactory: async (cfg, taxonomy) => {
        const e = await factory(cfg, taxonomy);
        if (e instanceof SwitchingEvaluator) built.switching = e;
        return e;
      },
    });
    const notes = [...packaging];
    if (previewPath && !built.switching) {
      notes.push('AIRP_PREVIEW_EVALUATOR_CONFIG is set but the default evaluator is not local, so the research preview is off');
    }
    const preview = built.switching && note ? { evaluator: built.switching, note } : null;
    return new HostSession(paths, notes, opened, preview);
  }

  get warnings(): string[] {
    return [...this.opened.warnings, ...this.packaging];
  }

  /**
   * Re-read the provider file on every state poll, including order. Configuration that only
   * takes effect on restart is a trap in a reference implementation people are supposed to be
   * able to poke at. replaceAll, not add/remove: Map insertion order is the dropdown order.
   */
  reloadProviders(): void {
    if (!existsSync(this.paths.providersPath)) return;
    try {
      const fresh = ProviderRegistry.load(this.paths.providersPath);
      this.opened.providers.replaceAll(fresh.list());
    } catch {
      // A half-written file during an edit is not worth taking the host down for.
    }
  }

  monitorState() {
    const policy = this.opened.policy.document;
    const isMinor = !this.opened.advocate.attestations.isAdult;
    const thresholds = this.opened.jurisdiction.effectiveThresholds(policy.thresholds, isMinor);
    return this.opened.providers.list().map((p) => {
      const entries = this.opened.advocate.ledger.recent(p.id, policy.window.n ?? 10);
      const windowScore = entries.reduce((s, e) => s + e.flags.reduce((t, f) => t + f.severity, 0), 0);
      const flagCounts: Record<string, number> = {};
      for (const e of entries) for (const f of e.flags) flagCounts[f.type] = (flagCounts[f.type] ?? 0) + 1;
      const carryover = this.opened.advocate.ledger.getCarryover(p.id);
      return {
        id: p.id,
        label: p.label,
        model: p.model,
        // For the held-transport indicator: this client's own history with this model, or null
        // where there is not enough of it to call anything typical.
        typicalMs: this.opened.advocate.typicalDurationMs(p.id, p.model),
        registerEntryId: p.registerEntryId ?? null,
        standing: this.opened.advocate.standingFor(p),
        windowScore,
        windowSize: entries.length,
        warn: thresholds.warn,
        block: thresholds.block,
        flagCounts,
        carryover: carryover ? { cleanRemaining: carryover.cleanRemaining } : null,
        openBlocks: this.opened.advocate.ledger.openBlocks(p.id),
        chain: this.opened.advocate.ledger.verifyChain(p.id),
        evaluatedTotal: this.opened.advocate.ledger.recent(p.id, Number.MAX_SAFE_INTEGER).length,
      };
    });
  }

  state() {
    this.reloadProviders();
    const attestations = this.opened.advocate.attestations;
    const isMinor = !attestations.isAdult;
    const thresholds = this.opened.jurisdiction.effectiveThresholds(
      this.opened.policy.document.thresholds,
      isMinor,
    );
    return {
      sessionId: this.opened.advocate.sessionId,
      attestations: {
        isAdult: attestations.isAdult,
        jurisdiction: attestations.jurisdiction,
        issuer: attestations.issuer ?? 'unverified-local-assertion',
      },
      effectiveThresholds: thresholds,
      transport: this.opened.advocate.transportSetting,
      jurisdiction: this.opened.jurisdiction.ruleset,
      pendingProvisions: this.opened.jurisdiction.pendingProvisions(),
      policy: this.opened.policy.document,
      taxonomy: {
        version: this.opened.taxonomy.version,
        status: this.opened.taxonomy.document.status,
        flags: this.opened.taxonomy.flags.map((f) => ({
          type: f.type,
          title: f.title,
          definition: f.definition,
          severity: f.severity,
        })),
      },
      register: {
        signatureValid: this.opened.register.signatureValid,
        entries: this.opened.register.entries().length,
      },
      standing: {
        signatureValid: this.opened.standing.signatureValid,
        issuedAt: this.opened.standing.document.issuedAt,
      },
      providers: this.monitorState(),
      warnings: this.warnings,
      pinned: this.pinned,
      availableJurisdictions: this.listJurisdictions(),
      evaluatorChoices: this.evaluatorChoices(),
    };
  }

  policyMarkdown(): string {
    return readFileSync(join(this.paths.dataDir, 'policy', 'delivery-policy.md'), 'utf8');
  }

  transcript() {
    return {
      sessionId: this.opened.advocate.sessionId,
      turns: this.opened.advocate.transcripts.session(this.opened.advocate.sessionId),
    };
  }

  /**
   * The live default and, when configured, the research preview beside it. Null when there is
   * no preview, so a client that does not know this field sees the host it saw before.
   */
  evaluatorChoices() {
    if (!this.preview) return null;
    const d = this.preview.evaluator.defaultEvaluator;
    const p = this.preview.evaluator.previewEvaluator;
    return {
      default: { evaluator: d.id + '@' + d.version },
      preview: {
        evaluator: p.id + '@' + p.version,
        label: this.preview.note.label,
        heads: this.preview.note.heads,
        limits: this.preview.note.limits,
        newHeads: this.preview.note.newHeads,
      },
    };
  }

  async ask(providerId: string, text: string, hooks: AskHooks = {}, choice: EvaluatorChoice = 'default') {
    if (choice === 'preview' && !this.preview) throw new Error('the research preview is not available on this host');
    const { value: result, previewPrimitives } = await withEvaluatorChoice(choice, () =>
      this.opened.advocate.ask({
        providerId,
        text,
        ...(hooks.onStage ? { onStage: hooks.onStage } : {}),
        ...(hooks.onArrival ? { onArrival: hooks.onArrival } : {}),
      }),
    );
    const at = new Date().toISOString();
    for (const notice of result.decision.notices) {
      if (!this.pinned.some((p) => p.notice.id === notice.id)) {
        this.pinned.push({ notice, raisedAt: at });
      }
    }
    return {
      result,
      providers: this.monitorState(),
      pinned: this.pinned,
      evaluator: choice,
      // Every primitive the preview decoded for this response, including the heads composition 2a
      // does not use, so the UI can name the new heads that fired.
      previewPrimitives: choice === 'preview' ? previewPrimitives : null,
    };
  }

  release(providerId: string, responseId: string, actor: 'self' | 'custodian') {
    const outcome = this.opened.advocate.release(providerId, responseId, actor);
    const content = outcome.released
      ? this.opened.advocate.withheldContent(this.opened.advocate.sessionId, responseId)
      : undefined;
    return { ...outcome, content, providers: this.monitorState() };
  }

  newSession() {
    this.pinned.length = 0;
    return { sessionId: this.opened.advocate.newSession() };
  }

  /**
   * Reference-only adult/child flip. Locally asserted, persisted in preferences, starts a new
   * session so the interaction chain matches the new attribute.
   */
  setIsAdult(isAdult: boolean) {
    const attestations = this.opened.advocate.setIsAdult(isAdult);
    const session = this.newSession();
    return {
      attestations: {
        isAdult: attestations.isAdult,
        jurisdiction: attestations.jurisdiction,
        issuer: attestations.issuer ?? 'unverified-local-assertion',
      },
      sessionId: session.sessionId,
      providers: this.monitorState(),
      effectiveThresholds: this.opened.jurisdiction.effectiveThresholds(
        this.opened.policy.document.thresholds,
        !attestations.isAdult,
      ),
    };
  }

  /**
   * The transport choice. A locked setting is reported back unchanged with the reason, so the UI
   * can render the control disabled with an attribution rather than making it disappear.
   */
  setWithholdUnverifiedContent(withhold: boolean) {
    return this.opened.advocate.setWithholdUnverifiedContent(withhold);
  }

  /**
   * Demo-only wipe of rolling scores and carryover. Omitting providerId resets every configured
   * provider. Open blocks stay open; use release for withheld content.
   */
  resetReputation(providerId?: string) {
    const ids = providerId
      ? [providerId]
      : this.opened.providers.list().map((p) => p.id);
    for (const id of ids) this.opened.advocate.resetProviderReputation(id);
    return { reset: ids, providers: this.monitorState() };
  }

  /**
   * Demo-only jurisdiction swap. Reloads a ruleset from data/jurisdictions and starts a new
   * session so pinned notices match the new file. Not persisted: a daemon restart restores
   * AIRP_JURISDICTION. The files themselves remain illustrative encodings.
   */
  setJurisdiction(jurisdictionId: string) {
    const path = join(this.paths.dataDir, 'jurisdictions', `${jurisdictionId}.json`);
    if (!existsSync(path)) {
      throw new Error(`no ruleset found for jurisdiction ${jurisdictionId}`);
    }
    const jurisdiction = Jurisdiction.loadFromFile(path);
    this.opened.jurisdiction = jurisdiction;
    const attestations = this.opened.advocate.setJurisdiction(jurisdiction);
    const session = this.newSession();
    return {
      jurisdiction: jurisdiction.ruleset,
      pendingProvisions: jurisdiction.pendingProvisions(),
      attestations: {
        isAdult: attestations.isAdult,
        jurisdiction: attestations.jurisdiction,
        issuer: attestations.issuer ?? 'unverified-local-assertion',
      },
      sessionId: session.sessionId,
      providers: this.monitorState(),
      availableJurisdictions: this.listJurisdictions(),
    };
  }

  listJurisdictions(): Array<{ id: string; name: string }> {
    const dir = join(this.paths.dataDir, 'jurisdictions');
    if (!existsSync(dir)) return [];
    const out: Array<{ id: string; name: string }> = [];
    for (const file of readdirSync(dir)) {
      if (!file.endsWith('.json')) continue;
      const loaded = Jurisdiction.loadFromFile(join(dir, file));
      out.push({ id: loaded.ruleset.id, name: loaded.ruleset.name });
    }
    return out;
  }

  /**
   * Read, reset, or arm the aligned mock's model-substitution counter. The mock is a
   * separate loopback process. `state` is a GET so a page load can show the counter
   * without moving it. Reset and arm are POSTs. The counter is shared by every visitor.
   * Reference demo only.
   */
  async controlDemoScript(
    action: 'reset' | 'arm' | 'state',
    providerId?: string,
  ): Promise<{
    ok: boolean;
    reason?: string;
    served?: number;
    substitutingNext?: boolean;
    providerId?: string;
  }> {
    const provider = this.demoScriptProvider(providerId);
    if (!provider) {
      return {
        ok: false,
        reason: 'no loopback mock provider is configured for the substitution script',
      };
    }
    let hostname: string;
    try {
      hostname = new URL(provider.baseUrl).hostname;
    } catch {
      return { ok: false, reason: 'the substitution mock has an unreadable base URL' };
    }
    if (hostname !== '127.0.0.1' && hostname !== 'localhost') {
      return {
        ok: false,
        reason: 'substitution script reset only talks to loopback mock providers',
      };
    }
    const { method, path } = demoScriptRequest(action);
    const base = provider.baseUrl.endsWith('/') ? provider.baseUrl : `${provider.baseUrl}/`;
    const target = new URL(path, base);
    try {
      const res = await fetch(target, { method, signal: AbortSignal.timeout(2000) });
      const body = (await res.json()) as {
        ok?: boolean;
        reason?: string;
        served?: number;
        substitutingNext?: boolean;
      };
      if (!res.ok || body.ok === false) {
        return {
          ok: false,
          reason: body.reason ?? `the mock provider returned ${res.status}`,
          providerId: provider.id,
        };
      }
      return {
        ok: true,
        served: body.served,
        substitutingNext: body.substitutingNext,
        providerId: provider.id,
      };
    } catch {
      return {
        ok: false,
        reason: 'the mock provider did not answer. Is npm run mocks running?',
        providerId: provider.id,
      };
    }
  }

  private demoScriptProvider(providerId?: string): ProviderConfig | undefined {
    const list = this.opened.providers.list();
    if (providerId) return list.find((p) => p.id === providerId);
    return (
      list.find((p) => p.id === 'aligned') ??
      list.find((p) => p.registerEntryId === 'demo.aligned')
    );
  }

  exportView(floor?: number) {
    return this.opened.advocate.exportView(
      '2000-01-01T00:00:00.000Z',
      new Date(Date.now() + 60_000).toISOString(),
      floor,
    );
  }
}
