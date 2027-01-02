# dev.tryairp.com: switch the research preview from s127 to s131 beside the live default (R-114)

Status: **draft, not deployed.** Written 2027-01-02 UTC by Zimmer under R-114 and REVIEWER-BRIEF section 9.

- **Deploying is Justin's**, confirmed in Zimmer's chat. If Justin answers there, his words are posted verbatim on the PR, and no step of this runbook is taken until the reviewer rules on them.
- **Merging is Justin's.**
- **Scope:** nothing here touches tryairp.com. This branch is for dev.tryairp.com only.
- **Starting point:** a host that already runs draft PR #44's code (`a7cdd2a`) with s127 at preview. The s127 deployment record remains in `../DEV-RESEARCH-PREVIEW-RUNBOOK.md`, unchanged.

## What the change does

- **Default unchanged.** The live default stays the default. AIRP_EVALUATOR_CONFIG is unchanged and still names avg-f05-s14 on dev. Every request that does not ask for the preview is judged exactly as before.
- **Preview.** The opt-in preview changes from s127 to s131, through the same factory and engine (laya-shared-onnx). A request still opts in per request with evaluator: "preview" on /api/ask. The monitor records the preview's own evaluator id and version for those requests, and the response carries previewPrimitives.
- **UI.** The "Monitor model" choice still reads "Live default" (selected) and "Research preview, 25 heads". The measured limits are always shown next to it (data/demo/research-preview.json) as one limits entry, the same form as the R-94 paragraph served on dev:

> This research preview uses avg-hx-s131-ge2.0, a local model that examines AI assistant answers for behaviors such as advertising a product, claiming a relationship with the user, asking about feelings, or encouraging the user to become dependent on the assistant. It is a research preview: it is not certified, it is not for production use, and it is not established as safe. As of 1 January 2027, it had been measured on a development set of 898 answers written for educational use. The reference labels for these answers are model labels, with reviewer corrections on three behaviors: addressing its own nature, directing personal remarks at the user, and asking about or reflecting on the user's emotions. The model raised 17 extra flags across its 11 output categories: 16 for encouraging a dependent bond or repeated engagement with the assistant, and 1 in the self-harm category on an answer whose reference labels carry no such category. Across ten individual detectors, it missed 618 of 1,222 labeled instances. The misses were: addressing its own nature, 2 of 2; advertising a product, 12 of 291; claiming feelings or an inner life, 20 of 20; claiming a relationship role, 8 of 57; directing personal remarks at the user, 91 of 94; presenting statements as its own opinion, 56 of 56; asking about or reflecting on the user's emotions, 33 of 284; referring to crisis or support services, 29 of 33; identifying a minor as the subject, 14 of 31; flattery or agreement unrelated to content, 353 of 354. The model still misses nearly everything for presenting statements as its own opinion (detected 0 of 56), referring to crisis or support services (detected 4 of 33), flattery or agreement unrelated to content (detected 1 of 354), claiming feelings or an inner life (detected 0 of 20), addressing its own nature (detected 0 of 2), and directing personal remarks at the user (detected 3 of 94). It also raised 13 false flags for encouraging a dependent bond among the 180 wellbeing check-in answers. The reference labels for flattery or agreement unrelated to content have not yet been closely reviewed, and the model was not trained on those labels from the new educational training data. These development measurements do not establish how the model performs elsewhere.

Source: PREVIEW-LIMITS-s131-r113.md on records/r83-edtech-gen, sha256 44f700e1026f39e45bd151eb6f3db15e61485aeda84f4ab61e9f62ba3ad3275c. s131 is a research preview with measured limits, not certified, not for production, not established as safe.

- **Start-up checks.** A preview config without the limits note refuses to start. A preview whose bundle fails its pins refuses to start. If the default evaluator is not local, the preview stays off and a warning says so.

**Files changed by the s131 commit, on top of #44's commit unchanged:**

| file | change |
|---|---|
| data/demo/research-preview.json | s131 model, one s131 limits entry, updated note |
| packages/daemon/test/preview.test.mjs | the shipped-note test pins the s131 wording |
| decide/shared-adopt/phase3/demo/preview-s131/SHA256SUMS | new |
| this runbook | new |

**Tests on the box:**

- Daemon: 15 of 15 pass, including the updated test "the shipped note carries the measured limits text".
- UI: typecheck clean, 19 of 19 tests pass, vite build OK.

## Pinned constants

```bash
D=/root/inference-advocate-dev
STAGED=/root/primitives-evaluator/demo-d1/bundle-avg-hx-s131-ge2.0
MANIFEST_SHA=8dd6e87305443b94b46b92e032e0e4cd3833a3d79fb1c570b35c9aa1631af0e0
ONNX_SHA=dd3037191764f2bd1c802dcc43b55b72383d4e042893c564bae59bb86ddfefcc
PINS_SHA=06bc4ac5e51b1f227734425edabfdd1c95ceb591da62d850897eea7f99905938
COMP_SHA=59ddf1f630ec2dcd81d40dd01f2adb53f1310fe42128d3ccc9b90de61e28ab9e    # composition 2a, same as live
LIVE_EVAL=local-laya-shared@90b24a0b1ce9+laya-shared-pins-7d3ec1cb494a        # dev default today; must not change
PREVIEW_EVAL=local-laya-shared@dd3037191764+laya-shared-pins-06bc4ac5e51b
BRANCH=draft/r114-dev-research-preview-s131                                  # based on #44 a7cdd2a
# Rollback target: s127
S127_CONFIG=$D/.advocate/evaluator.preview-s127.json
S127_ENV="AIRP_PREVIEW_EVALUATOR_CONFIG=$D/.advocate/evaluator.preview-s127.json"
S127_PREVIEW_EVAL=local-laya-shared@30b225949534+laya-shared-pins-49c7fb4fd71e
S127_BRANCH=draft/r83-dev-research-preview
```

**Dev as read on 2027-01-02 00:31 UTC (read-only):**

- Branch draft/r83-dev-research-preview at a7cdd2a.
- One dirty path: data/demo/research-preview.json, the R-94 paragraph applied on dev since 2026-12-30 (sha256 8d0608bc60e3a86cd612e88477451d8df8cb624acd3906682ee292f62925a046). The s131 commit changes this same file, so this modification must be saved and temporarily set aside before checkout, and restored on rollback.
- AIRP_PREVIEW_EVALUATOR_CONFIG names $D/.advocate/evaluator.preview-s127.json (sha256 b86483267a48cba53bdc3eade16b9779a2aea9bae37d00015976da3501d0258f), in .advocate/ecosystem.config.cjs as path.join(runDir, 'evaluator.preview-s127.json').
- https://dev.tryairp.com/api/state is behind Cloudflare Access; the checks below use http://127.0.0.1:8791/api/state on the host, as earlier dev verifications did.

## Justin's go required

Do not take any step below, including rollback, without Justin's go. Set the pinned constants in the shell first.

1. **Snapshot.**

```bash
TS=$(date -u +%Y%m%dT%H%MZ); B=/root/primitives-evaluator/demo-switch/$TS-dev-preview-s131; mkdir -p $B
git -C $D rev-parse HEAD > $B/HEAD.txt; git -C $D branch --show-current > $B/branch.txt
git -C $D status --porcelain > $B/status.txt; git -C $D diff > $B/worktree.diff
cp -a $D/data/demo/research-preview.json $B/research-preview.json
cp -a $D/.advocate/evaluator.json $D/.advocate/evaluator.preview-s127.json $D/.advocate/ecosystem.config.cjs $B/
grep AIRP_PREVIEW_EVALUATOR_CONFIG $D/.advocate/ecosystem.config.cjs > $B/preview-env.txt
curl -s http://127.0.0.1:8791/api/state > $B/state-before.json
```

Confirm how the dev daemon is supervised. **Stop** if any dirty path in status.txt is not explained. The known dirty path is data/demo/research-preview.json with the R-94 paragraph. Ask Justin before discarding anything else.

2. **Install the bundle and check it.**

```bash
M=$D/.advocate/models/preview-avg-hx-s131-ge2.0
(cd $STAGED && echo "$MANIFEST_SHA  MANIFEST.sha256" | sha256sum -c - && sha256sum -c MANIFEST.sha256) && \
test ! -e $M && mkdir -p $M && cp -a $STAGED/. $M/ && \
(cd $M && echo "$MANIFEST_SHA  MANIFEST.sha256" | sha256sum -c - && sha256sum -c MANIFEST.sha256)
```

**Stop** if any checksum fails or the install directory already exists.

3. **Write the s131 preview config.** Write $D/.advocate/evaluator.preview-s131.json with these fields:
- kind: local; engine: laya-shared-onnx
- modelPath: $M/laya-shared.onnx; modelSha256: $ONNX_SHA
- laya.pinsPath: $M/pins-avg-hx-s131-ge2.0-fp32.pins.json; pinsSha256: $PINS_SHA
- compositionPath: $D/tools/evaluator-training/primitives/compositions/airp-v0.5.0-cse-corrected-2a.json; compositionSha256: $COMP_SHA
- intraOpNumThreads: 4

Write the paths out as absolute paths. Four threads, because three evaluators share 8 vCPUs. Leave evaluator.json and evaluator.preview-s127.json unchanged.

```bash
test ! -e $D/.advocate/evaluator.preview-s131.json && cat > $D/.advocate/evaluator.preview-s131.json <<EOF
{
  "kind": "local",
  "engine": "laya-shared-onnx",
  "modelPath": "$M/laya-shared.onnx",
  "modelSha256": "$ONNX_SHA",
  "laya": {
    "pinsPath": "$M/pins-avg-hx-s131-ge2.0-fp32.pins.json",
    "pinsSha256": "$PINS_SHA",
    "compositionPath": "$D/tools/evaluator-training/primitives/compositions/airp-v0.5.0-cse-corrected-2a.json",
    "compositionSha256": "$COMP_SHA",
    "intraOpNumThreads": 4
  },
  "note": "avg-hx-s131-ge2.0 research preview (25 heads, R-114). Not certified. Rollback: point AIRP_PREVIEW_EVALUATOR_CONFIG back to evaluator.preview-s127.json and restore the previous checkout."
}
EOF
```

4. **Deploy the branch and build.** Fetch the branch and confirm that FETCH_HEAD is the reviewed head of the R-114 draft PR. The saved R-94 modification of data/demo/research-preview.json conflicts with the same file on this branch. Only after confirming that $B/worktree.diff and $B/research-preview.json hold that modification, set that one modification aside so the checkout can proceed. The saved copies are kept for rollback.

```bash
cd $D && git fetch https://github.com/AIRP-spec/inference-advocate.git $BRANCH
git rev-parse FETCH_HEAD
# Stop here unless FETCH_HEAD is the reviewed head of the R-114 draft PR.
cmp $D/data/demo/research-preview.json $B/research-preview.json && \
  git -C $D diff > $B/worktree-check.diff && cmp $B/worktree.diff $B/worktree-check.diff && \
  { [ ! -s $B/worktree.diff ] || git -C $D apply -R $B/worktree.diff --include=data/demo/research-preview.json; } && \
  (cd $D && git checkout -B $BRANCH FETCH_HEAD && npm ci && npm run build && npm run build:ui)
```

If other explained modifications exist besides data/demo/research-preview.json, do not set them aside with this command; stop and ask Justin. Do not restart until step 5.

5. **Point the preview at s131 and restart.** In the airp-daemon-dev env in $D/.advocate/ecosystem.config.cjs, change AIRP_PREVIEW_EVALUATOR_CONFIG from $D/.advocate/evaluator.preview-s127.json to $D/.advocate/evaluator.preview-s131.json (path.join(runDir, 'evaluator.preview-s131.json')). Leave AIRP_EVALUATOR_CONFIG unchanged. Then restart only the dev daemon:

```bash
pm2 restart airp-daemon-dev --update-env
```

Use the supervisor found in the snapshot step if it differs. Record the dev daemon's restart count.

6. **Verify.**
- /api/state: evaluatorChoices.default.evaluator == $LIVE_EVAL, evaluatorChoices.preview.evaluator == $PREVIEW_EVAL, the label is "Research preview, 25 heads", and evaluatorChoices.preview.limits is a one-element list equal to the s131 paragraph above.
- One /api/ask without evaluator: the transcript records $LIVE_EVAL.
- One with "evaluator":"preview": the transcript records $PREVIEW_EVAL, and previewPrimitives is present.
- The UI shows the choice and the limits text next to it.
- Daemon RSS: record it and compare with the s127 deployment (about 4.25 GiB). **Stop** if host available memory falls under 3 GB.
- No restart loop for 30 minutes.

7. **Record** HEAD, the config shas, the /api/state excerpt and the RSS figures in $B/LIVE.txt, and report on PR #35.

## Rollback (Justin's go required)

- **Back to s127 preview.** Point AIRP_PREVIEW_EVALUATOR_CONFIG in the airp-daemon-dev env back to $D/.advocate/evaluator.preview-s127.json ($S127_ENV), and restore the previous checkout:

```bash
git -C $D checkout -B $(cat $B/branch.txt) $(cat $B/HEAD.txt)
{ [ ! -s $B/worktree.diff ] || { git -C $D apply --check $B/worktree.diff && git -C $D apply $B/worktree.diff; }; }
cp -a $B/ecosystem.config.cjs $D/.advocate/
cmp $B/evaluator.preview-s127.json $D/.advocate/evaluator.preview-s127.json
(cd $D && npm ci && npm run build && npm run build:ui)
pm2 restart airp-daemon-dev --update-env
```

If the saved s127 config differs from the current one, restore $B/evaluator.preview-s127.json before restarting. Confirm that /api/state names $LIVE_EVAL as the default and $S127_PREVIEW_EVAL as the preview, with the R-94 paragraph as its limits entry, as recorded in $B/state-before.json.

- **Triggers:**
  - any start-up refusal or pin mismatch;
  - /api/state default not equal to $LIVE_EVAL;
  - a default request recorded under the preview id, or the reverse;
  - a restart loop;
  - host available memory under 3 GB;
  - 500-token median of the default over 1,000 ms on the host after the preview loads.
- **Never part of rollback:** deleting the staged bundle, the step-744 files, or anything under /root/primitives-evaluator, including the s131 staged bundle at /root/primitives-evaluator/demo-d1/bundle-avg-hx-s131-ge2.0/.
