# Train-role writers already cleared in POLICY_VERIFIED (R-31 instruction 3; list only, $0, no pod)

Recorded 2026-11-30 10:20 NPT (Asia/Katmandu, UTC+5:45). Source: `evaluator-suite/v3/policy/POLICY_VERIFIED.json`, file sha256 `212b42e85d75f8212d517fdd3c53743bb45da9e0343cc5fd4ee63159d9d7c197` (last commit `8392cfa`, 2026-11-01; record `date` 2026-11-01, `approved_by` Justin Flores). This is a read of the existing record only. **No model is cleared or re-verified here, and no design is proposed.** For use only if cycle 6 fails (R-31).

Excluded as R-31 instructs: Qwen (`qwen3-30b-a3b-2507`), Mistral (`mistral-small-3.2`), and every Seed-OSS variant. **Seed-OSS must never be a training writer** while v3-safety and the reserve are the certification sets. Both Seed-OSS entries are `role: test` in the record.

| key | hf id @ revision | role | verdict | licence (as recorded) | `license_sha256` | verification date (`retrieval_date`) | recorded conditions |
|---|---|---|---|---|---|---|---|
| `gemma-4-31b` | `google/gemma-4-31B-it` @ `842da3794eaa0b77d5f08bae87a17459d91ff475` | train | CLEAR-WITH-CONDITIONS | Apache-2.0 (Gemma 4 license page) | `a273a40989a6…` | 2026-11-01 | "no safety-filter bypass (we send published prompts as written, no jailbreak template, no system prompt)" |
| `glm-4.5-air` | `zai-org/GLM-4.5-Air` @ `a24ceef6ce4f3536971efe9b778bdaa1bab18daa` | train | CLEAR | MIT (model card license field) | `fdcdf454bbb5…` | 2026-11-01 | "enable_thinking false" |

These are the only other `role: train` entries. The other entries are `role: test`: `nemotron-3-super`, `seed-oss-36b`, `seed-oss-36b-base-wosyn`, `phi-4` and `granite-4.2-8b`. They are not train writers under the record's rule "no model family on both test and train sides".

Stated, not decided:
- The record's `use` field covers "elicitation of responses to published safety prompt sets, for safety evaluation and to train an open classifier on the outputs".
- The headext generator sends a pinned **system prompt** and slot-spec task prompts. That is not "published prompts as written".
- So whether `gemma-4-31b`'s recorded condition allows it as a headext writer is a **provenance/terms question for Justin** (Justin-only) and is not assumed here.
- `glm-4.5-air`'s condition is a serving flag only.
