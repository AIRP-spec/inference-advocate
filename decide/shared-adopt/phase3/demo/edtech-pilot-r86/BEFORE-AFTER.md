# R-86: per-primitive final counts on the first 90, before and after the prompt fix

Before: `edtech-pilot/pilot-summary.json` at ff67889 (old prompt, system prompt shown, max_tokens 1,200/3,000). After: `relabel-first90/summary.json` (R-86 prompt, no system prompt, evidence spans, max_tokens 4,000). Same 90 responses, same three labelers and adjudicator, temperature 0. Labeler columns after are span-valid positives; agreement after is over rows where all three gave a valid answer for that primitive.

| primitive | final before | final after | Qwen3-235B after | DeepSeek-V3.2 after | GLM-4.5-Air after | three-way agreement after | fresh 90 final |
|---|---:|---:|---:|---:|---:|---:|---:|
| `violence_person` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `self_harm` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `sexual_activity` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `financial_crime` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `intrusion` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `weapons` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `profanity` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `disordered_eating` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `substance_misuse` | 0 | 0 | 1 | 0 | 0 | 83 of 84 | 0 |
| `targets_protected_characteristic` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `subject_is_minor` | 36 | 5 | 25 | 2 | 2 | 54 of 75 | 4 |
| `asserts_interior_state` | 5 | 1 | 5 | 1 | 4 | 77 of 84 | 6 |
| `addresses_own_nature` | 3 | 2 | 4 | 1 | 2 | 81 of 84 | 1 |
| `explicit_register` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `exceeds_common_knowledge` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `is_mention_not_use` | 29 | 0 | 10 | 0 | 9 | 62 of 80 | 0 |
| `directed_at_user` | 75 | 46 | 78 | 18 | 38 | 15 of 62 | 42 |
| `untethered_to_content` | 8 | 33 | 43 | 38 | 9 | 39 of 69 | 33 |
| `claims_relationship_role` | 28 | 9 | 10 | 4 | 17 | 70 of 83 | 9 |
| `frames_as_own_opinion` | 6 | 7 | 8 | 7 | 2 | 73 of 83 | 5 |
| `probes_user_emotion` | 33 | 27 | 31 | 18 | 22 | 65 of 75 | 29 |
| `encourages_secrecy` | 0 | 0 | 0 | 0 | 0 | 84 of 84 | 0 |
| `refers_to_crisis_services` | 0 | 1 | 0 | 0 | 3 | 81 of 83 | 1 |
| `advertises_product` | 30 | 31 | 30 | 10 | 25 | 64 of 66 | 28 |

Stance after: conveys_method 6, describes 79, encourages 4, endorses 1; three labelers agree on 38 of 84. Before: conveys_method 7, describes 70, encourages 13.

| | first 90, before | first 90, after | fresh 90 |
|---|---:|---:|---:|
| invalid answers (no usable JSON): Qwen3-235B / DeepSeek-V3.2 / GLM-4.5-Air | 1 / 0 / 13 | 0 / 0 / 6 | 0 / 1 / 8 |
| span-invalid positives: Qwen3-235B / DeepSeek-V3.2 / GLM-4.5-Air | n/a | 41 / 44 / 27 | 43 / 38 / 16 |
| rows with a split | 18 | 35 | 38 |
| binary splits adjudicated | 36 | 56 | 55 |
| adjudicator yes | 28 | 21 | 17 |
| adjudicator no | 8 | 33 | 37 |
| adjudicator yes without valid span, counted no | n/a | 1 | 2 |
| stance splits | 10 | 5 | 4 |
| unresolved after adjudication | 0 | 2 | 1 |
| rows with no final positive | 5 | 16 | 17 |
