# G4 (Mistral): model downloads stalled; pod terminated before the cap; stop and report

- Pod `649wy5w0mcmye5` (hx-c6-g4): RTX PRO 6000 SECURE on-demand (RESERVED, secureCloud True), $2.69/h, signed `77568a9`, cap $1.50 (33.5 min). Created 07:32:34Z (13:17 NPT).
- Pre-pod check passed: pods (GraphQL) 0, balance $41.95, signed on the remote, code clean, pins OK, other_driver False.
- The vLLM install finished normally at t+2.8 (`INSTALL: 0.32.0 2.13.0+cu129 True`). Prefetch of all three models started at 07:35:22Z.
- No download finished. At 07:54:06Z (t+21.5) the in-pod reading (sizes only) showed no `.done` or `.fail` marker. The Mistral repo was at 31G, Seed-OSS 1.1G and Nemotron 5.0G, against about 70G for Nemotron alone. The driver was still waiting for the writer download.
- **Decision:** 12 minutes of cap were left, and Nemotron's load alone has taken 11.5–15.5 min after its download in every cycle-6 pod. No checked output could be produced under the cap; generated rows without both checkers would be quarantined. I terminated the pod at **07:54:12Z (13:39:12 NPT)** to stop spend, rather than let it run to the cap.
- The driver was then stuck polling a gone pod, so I stopped it and its box watchdog. `cycle6/hx_recover.py` ran with `t1_hint` = the terminate time: ledger row, result, archive `out-hx-c6-g4` (`sha256sum -c` 2/2 OK, log only). Pods after: [].
- **Cost $0.970** (21.6 min × $2.69/h). **Cumulative GPU $63.550.** Balance $40.96 (GraphQL, 07:57Z).
- No rows were generated.
- Declaration section 7: a pod failure is a stop and report. R-34: a rerun goes to a ruling (a cap-hit rerun is escalated to Justin). This was not a cap hit: the pod was terminated at 21.6 of 33.5 min. It is a failure of the same class as a host-start failure (nothing usable ran).
