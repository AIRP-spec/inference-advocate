# G3 attempt 1: host never started (stop and report)

- Pod `sd5mrdidr8eq7g` (hx-c6-g3): RTX PRO 6000 Blackwell SECURE on-demand (podType RESERVED, secureCloud True), $2.69/h, signed `c18b0b6`, cap $3.53 (Amendment 2).
- Created at 06:30:32Z (12:15:32 NPT). The pre-pod check passed: pods 0, balance $43.93, cumulative $60.64 + cap, signed on the remote, code clean, pins OK, no other driver.
- At 06:38:49Z a GraphQL status read showed `desiredStatus` RUNNING, runtime null, no ports.
- 06:38:52Z: driver `FAILURE: RuntimeError('no ssh port after 8 min')`. Nothing ran in the pod (no ssh, no in-pod watchdog, no download, no generation).
- Archive `out-hx-c6-g3`: `sha256sum -c` 1/1 OK, log only. The pod was terminated at 06:40:08Z (12:25:08 NPT), 1.3 min after the failure; pods after: [].
- **Cost $0.388** (8.7 min at $2.69/h; balance $43.927 → $43.665). Ledger row written by the driver. **Cumulative GPU $61.029.**
- No rows were generated, so there is nothing to decide or screen.
- Declaration section 7: "any pod cap hit, or a pod failure (terminate within 15 minutes)" is a stop and report. The run stops here.
