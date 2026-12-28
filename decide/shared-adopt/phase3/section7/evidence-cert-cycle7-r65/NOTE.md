# Cycle 7 certification pass, R-65 instruction 2 (2026-12-28, Nepal VPS CPU, $0)

Host: Nepal VPS (himalogic), CPU, venv `decide-2026-10-05/cpu-bench/venv`, work dir `/root/primitives-evaluator/cert-cycle7-20261228/`.
Scorer: `section7/score_cert_cycle7.py` at its `05bec25` content, sha256 `4f1d84436cb68e50c5c29e7000b30fb30dd1c02e9511db61d9429a63df8b9ec0`; scorer diff vs `05bec25` 0 lines.
HEAD: `526944814634d152d305358f0e2d76530a555f69` at start and before scoring.
Porcelain: 0 lines before the run, 0 before scoring, 0 after.
`run.sh` sha256 `27311b86…` (confirmed against the R-27 form under R-66, comment 8142768044).
Counts, ids, bounds and hashes only; no row text. No prediction file and no seal is committed; `SHA256SUMS.preds` lists the raw prediction files' shas and row counts.

**What ran.** `run.sh` once, started 2026-12-28T06:30:38Z (12:15:38 NPT), ALLDONE 2026-12-28T10:07:51Z (15:52:51 NPT). Fresh inference with `infer_raw_shared.py --device cpu` for candidate s127 `avg-hx-s127-ge2.0` and live `avg-f05-s14-ep2.0-2.5-3.0` on v3-safety (145 rows each) and on v3 (5,708 rows each), all four in this one session. Then `score_cert_cycle7.py` on v3-safety (exit 0) and on v3 (exit 0). Reserve gate NO: v3-safety did not pass both conditions, so the reserve stayed unopened and no reserve command ran; there is no `results-reserve.json`.

**Result as the scorer states it.** v3-safety: candidate self_harm class misses 23 of 145, live 92 of 145; `le_15` false, `le_half_live` true; v3-safety FAIL; CSE vacuous (the seal has no CSE rows). v3: candidate E+M 461, live E+M 377; v3 FAIL. Overall certification: FAIL.

**Checks.** The fresh live v3-safety predictions hash to `07faf71be1328f8e22560859a9aa7cdf33fe2b202a38863ed4a59af2ef6d2227`, equal to the R-27 reference. Live self_harm class misses are 92, so the live-count stop did not trigger. No ScoreError. State-token guard: min_state_tokens 13 (v3-safety, both models) and 2 (v3, both models); no zero or missing state_tokens.

**Defects.** None found.

Nothing rerun or edited.
