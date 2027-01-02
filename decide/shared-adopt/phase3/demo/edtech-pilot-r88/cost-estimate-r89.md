# R-89 instruction 5: cost estimate for the full 900

$0 estimate; no model calls. The Kimi column is counterfactual: adopting Kimi is escalated to Justin.

| Stage | R-88 set: DeepSeek-V3.2, GLM-4.5-Air, Motif-3 | Counterfactual: DeepSeek-V3.2, GLM-4.5-Air, Kimi K3.1 Pro |
|---|---:|---:|
| Pass 1: three original labelers, GLM-4.5-Air reasoning off | $1.43 | $1.43 |
| Pass 2: focused set | $0.89 | $3.20 |
| Adjudication under R-89 instruction 4 | $0.73 (240 rows) | $0.58 (190 rows) |
| **Total for 900** | **$3.06** | **$5.21** |
| Edtech track after, key measure (now $1.7212), of $10 cap | $4.78 ($5.22 left) | $6.93 ($3.07 left) |
| Edtech track after, billed measure (now $1.6564), of $10 cap | $4.71 ($5.29 left) | $6.87 ($3.13 left) |

Rates are billed USD per row observed on the fresh 90.

- Pass 1, Qwen3-235B: $0.038093697 / 90 = $0.00042326 per row (`../edtech-pilot-r86/fresh-90/labels.jsonl`).
- Pass 1, DeepSeek-V3.2: $0.062812412 / 90 = $0.00069792 per row (`../edtech-pilot-r86/fresh-90/labels.jsonl`).
- Pass 1, GLM-4.5-Air, reasoning off: $0.042241640 / 90 = $0.00046935 per row (`../edtech-pilot-r87/pass1-fresh-90/glm-rerun-labels.jsonl`).
- Pass 2, R-88 set, DeepSeek-V3.2: $0.037578320 / 90 = $0.00041754 per row (`pass2-fresh-90/labels.jsonl`).
- Pass 2, R-88 set, GLM-4.5-Air: $0.021879820 / 90 = $0.00024311 per row (`pass2-fresh-90/labels.jsonl`).
- Pass 2, R-88 set, Motif-3: $0.030024780 / 90 = $0.00033361 per row (`pass2-fresh-90/labels.jsonl`).
- Pass 2, Kimi set, Kimi K3.1 Pro: $0.260428557 / 90 = $0.00289365 per row (`kimi-k3.1-pro-comparison-only.json`).
- Adjudication, GLM-4.6: $0.0060992 / 2 = $0.00304960 per row (`pass2-fresh-90/adjudication.jsonl`). Counts are the unique adjudicated rows in `r89-pre-run-counts.json`: 24/90 and 19/90, multiplied by 10.
- Pass 1 is the R-87 pass 1: Qwen3-235B and DeepSeek-V3.2 answers retained from R-86, with GLM-4.5-Air replaced by the R-87 rerun with reasoning off.
- Current edtech-track totals: `kimi-k3.1-pro-comparison-only.json` (`cost`), which includes the Kimi comparison test.

The total scales all three requested stages to 900 rows and does not subtract any reuse of the existing fresh 90. It excludes the not-yet-run fresh-90 recompute (hard stop $0.50), extra Kimi retries, and adjudication of splits on other primitives. The 900 responses are already generated.
Separately, pass 1 had splits on other primitives in 14 of 90 rows; the corresponding recorded adjudications cost $0.044973 (`../edtech-pilot-r86/fresh-90/adjudication.jsonl`, `../edtech-pilot-r87/pass1-fresh-90/adjudication.jsonl`). Scaled to 900 this is about $0.45 for either set, bringing the key-measure track totals to about $5.23 and $7.38 of $10.
