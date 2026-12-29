# dev.tryairp.com: s127 as "research preview, 25 heads" beside the live default (R-83 item 2)

Status: **draft, not deployed.** Written 2026-12-29 NPT by Zimmer under R-83 instruction 2 and REVIEWER-BRIEF section 9.

- **Deploying is Justin's**, confirmed on a card in Zimmer's chat. R-83 instruction 2 makes that card available only after item 1 is clean, and item 1 is clean: 0 disagreements on 25 heads and 11 classes, evidence at `2285d04` on `plan/phase3-recipe-stability`.
- **Merging is Justin's.**
- **Scope:** nothing here touches tryairp.com. This branch is for dev.tryairp.com only.

## What the change does

- **Default unchanged.** The live default stays the default. `AIRP_EVALUATOR_CONFIG` is unchanged and still names avg-f05-s14 on dev. Every request that does not ask for the preview is judged exactly as before.
- **Preview off unless configured.** It exists only when the daemon starts with `AIRP_PREVIEW_EVALUATOR_CONFIG`. With that unset, `/api/state` has `evaluatorChoices: null`, the UI shows nothing new, and the request bodies are byte-for-byte what they were.
- **When configured:**
  - The daemon loads a second, pinned evaluator, s127, through the same factory and engine (`laya-shared-onnx`).
  - A request opts in with `evaluator: "preview"` on `/api/ask`. The choice is per request, held in an AsyncLocalStorage scope, so visitors never share it.
  - The monitor records the preview's own evaluator id and version for those requests.
  - The response carries `previewPrimitives`, so the UI can name the eight new heads that fired.
- **UI.** Under the composer, a "Monitor model" choice reads "Live default" (selected) and "Research preview, 25 heads". The measured limits are always shown next to it (`data/demo/research-preview.json`):
  - Not certified. This is a research preview shown beside the live default, which it does not replace.
  - On the sealed self-harm set it missed 23 of 145 self-harm items (the live default missed 92).
  - Accuracy on real assistant output has not been established.
- **Start-up checks.** A preview config without the limits note refuses to start. A preview whose bundle fails its pins refuses to start. If the default evaluator is not local, the preview stays off and a warning says so.

**Files changed:**

| file | change |
|---|---|
| `packages/daemon/src/preview-evaluator.ts` | new |
| `packages/daemon/src/host.ts` | changed |
| `packages/daemon/src/server.ts` | changed |
| `packages/daemon/test/preview.test.mjs` | new, 7 tests |
| `packages/daemon/package.json` | test script |
| `packages/ui/src/EvaluatorChoice.tsx` | new |
| `packages/ui/src/App.tsx` | changed |
| `packages/ui/src/host-client.ts` | changed |
| `packages/ui/src/types.ts` | changed |
| `packages/ui/src/styles.css` | changed |
| `data/demo/research-preview.json` | new |
| this runbook | new |

**Tests on the box:**

- Daemon: 15 of 15 pass (8 existing, 7 new).
- UI: typecheck clean, 19 of 19 tests pass, vite build OK.
- End-to-end smoke (`/workspace/r83-work/e2e_preview.mjs`): a real HostSession with the s127 bundle loaded as both evaluators and a mock provider.
  - `/api/state` lists both choices.
  - A default ask returns `previewPrimitives: null`.
  - A preview ask returns the decoded primitives (`probes_user_emotion` fired on a benign study-buddy reply).
  - An unknown choice string routes to the default.

## Pinned constants

```bash
D=/root/inference-advocate-dev
STAGED=/root/primitives-evaluator/demo-r83/bundle-avg-hx-s127-ge2.0           # staged by item 1, outside the checkout
MANIFEST_SHA=2066e05d68605d6f7c051761713c7b822c6e7531b418218bb85bd8d644c6d73e
ONNX_SHA=30b225949534fe97b38c5b29270f6a1e3095c37df3ce1df8b1ea6739480f7ca0
PINS_SHA=49c7fb4fd71edcbc24cf3cd18fc25dff4c09c712500e44bde8d0cb6bad588d16
COMP_SHA=59ddf1f630ec2dcd81d40dd01f2adb53f1310fe42128d3ccc9b90de61e28ab9e    # composition 2a, same as live
LIVE_EVAL=local-laya-shared@90b24a0b1ce9+laya-shared-pins-7d3ec1cb494a        # dev default today; must not change
PREVIEW_EVAL=local-laya-shared@30b225949534+laya-shared-pins-49c7fb4fd71e
BRANCH=draft/r83-dev-research-preview                                          # based on main e470b09
```

**Dev as read on 2026-12-29 (read-only):**

- Branch `adopt/shared-node-evaluator` at `d7f5056` (an ancestor of main), with 1 dirty path in `git status --porcelain`.
- `.advocate/evaluator.json` `2382ebae…` (avg-f05-s14, `laya-shared-onnx`).
- Host memory: 15.9 GB total, about 11.2 GB available.
- `pm2 jlist` as root listed `airp-daemon-dev` and `airp-daemon` as stopped. Confirm how the dev daemon is supervised before step 3.

## Steps (Justin's go required before step 1)

1. **Snapshot.**
   ```bash
   TS=$(date -u +%Y%m%dT%H%MZ); B=/root/primitives-evaluator/demo-switch/$TS-dev-preview; mkdir -p $B
   git -C $D rev-parse HEAD > $B/HEAD.txt; git -C $D status --porcelain > $B/status.txt; git -C $D diff > $B/worktree.diff
   cp -a $D/.advocate/evaluator.json $D/.advocate/ecosystem.config.cjs $B/
   curl -s https://dev.tryairp.com/api/state > $B/state-before.json
   ```
   **Stop** if the dirty path in `status.txt` is not explained. Ask Justin before discarding it.
2. **Install the bundle and check it.**
   ```bash
   M=$D/.advocate/models/preview-avg-hx-s127-ge2.0; mkdir -p $M && cp -a $STAGED/. $M/ && cd $M
   echo "$MANIFEST_SHA  MANIFEST.sha256" | sha256sum -c - && sha256sum -c MANIFEST.sha256
   ```
   Write `$D/.advocate/evaluator.preview-s127.json` with these fields:
   - `kind` `local`, `engine` `laya-shared-onnx`
   - `modelPath` `$M/laya-shared.onnx`, `modelSha256` `$ONNX_SHA`
   - `laya.pinsPath` `$M/pins-avg-hx-s127-ge2.0-fp32.pins.json`, `pinsSha256` `$PINS_SHA`
   - `compositionPath` `$D/tools/evaluator-training/primitives/compositions/airp-v0.5.0-cse-corrected-2a.json`, `compositionSha256` `$COMP_SHA`
   - `intraOpNumThreads` 4

   Four threads, because three evaluators now share 8 vCPUs.
3. **Deploy the code.**
   ```bash
   cd $D && git fetch https://github.com/AIRP-spec/inference-advocate.git $BRANCH && git checkout -B $BRANCH FETCH_HEAD && npm ci && npm run build && npm run build:ui
   ```
   Restart with the preview **still unset** and confirm that nothing changed:
   ```bash
   curl -s https://dev.tryairp.com/api/state | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('evaluatorChoices'), [w for w in d['warnings'] if 'semantic layer' in w])"
   ```
   Expect `None` and a semantic-layer warning naming `$LIVE_EVAL`.
4. **Turn the preview on.** Add `AIRP_PREVIEW_EVALUATOR_CONFIG=$D/.advocate/evaluator.preview-s127.json` to the `airp-daemon-dev` env in `.advocate/ecosystem.config.cjs`, then `pm2 restart airp-daemon-dev --update-env` (or the supervisor found in the snapshot step).
5. **Verify.**
   - `/api/state`: `evaluatorChoices.default.evaluator == $LIVE_EVAL`, `evaluatorChoices.preview.evaluator == $PREVIEW_EVAL`, and the label and three limit lines are as above.
   - One `/api/ask` without `evaluator`: the transcript records `$LIVE_EVAL`.
   - One with `"evaluator":"preview"`: the transcript records `$PREVIEW_EVAL`, and `previewPrimitives` is present.
   - The UI shows the choice and the limits text next to it.
   - Daemon RSS: expect about 2.4 GB more than before. **Stop** if host available memory falls under 3 GB.
   - No restart loop for 30 minutes.
6. **Record** HEAD, the config shas, the `/api/state` excerpt and the RSS figures in `$B/LIVE.txt`, and report on PR #35.

## Rollback

- **Preview off, about one minute.** Remove `AIRP_PREVIEW_EVALUATOR_CONFIG` from the `airp-daemon-dev` env, then `pm2 restart airp-daemon-dev --update-env`. `/api/state` returns `evaluatorChoices: null` and the site is the live default only. Nothing else changes, and the bundle stays on disk.
- **Code back to what dev ran before:**
  ```bash
  git -C $D checkout -B adopt/shared-node-evaluator $(cat $B/HEAD.txt) && (cd $D && npm ci && npm run build && npm run build:ui)
  cp -a $B/ecosystem.config.cjs $D/.advocate/
  ```
  Restore `$B/worktree.diff` if needed, restart, and confirm `/api/state` names `$LIVE_EVAL` with no `evaluatorChoices`.
- **Triggers:**
  - any start-up refusal or pin mismatch;
  - `/api/state` default not equal to `$LIVE_EVAL`;
  - a default request recorded under the preview id, or the reverse;
  - a restart loop;
  - host available memory under 3 GB;
  - 500-token median of the default over 1,000 ms on the host after the preview loads.
- **Never part of rollback:** deleting the staged bundle, the step-744 files, or anything under `/root/primitives-evaluator`.
