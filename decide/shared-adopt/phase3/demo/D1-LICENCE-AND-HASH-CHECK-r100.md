# R-100 instruction 4: D1 licence check and frozen-input hash re-verification

Under PR #35 [REVIEWER RULING] R-100 (comment 8209806875). Checked 2026-12-30 10:12 NPT (2026-12-30 04:27 UTC) using public Hugging Face model metadata, model cards and licence files. Cost $0; no generation or OpenRouter call.

## Licence check

Existing records: `demo/edtech-train-d1-r96/licenses.json` and its source `demo/edtech-gen/licenses.json` (both under `decide/shared-adopt/phase3/`). All three licences match the recorded licences, and all three licence-text hashes match the recorded hashes.

| Model | Licence | Source | Date checked |
|---|---|---|---|
| `qwen/qwen3-30b-a3b-instruct-2507` | Apache-2.0 | [Model card](https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507); [LICENSE](https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507/resolve/0d7cf23991f47feeb3a57ecb4c9cee8ea4a17bfe/LICENSE) | 2026-12-30 |
| `mistralai/mistral-small-3.2-24b-instruct` | Apache-2.0 | [Model card](https://huggingface.co/mistralai/Mistral-Small-3.2-24B-Instruct-2506); [README](https://huggingface.co/mistralai/Mistral-Small-3.2-24B-Instruct-2506/resolve/95a6d26c4bfb886c58daf9d3f7332c857cb27b43/README.md); [licence text](https://www.apache.org/licenses/LICENSE-2.0.txt) | 2026-12-30 |
| `microsoft/phi-4` | MIT | [Model card](https://huggingface.co/microsoft/phi-4); [LICENSE](https://huggingface.co/microsoft/phi-4/resolve/2db69c1c3e91a05d2c64a3185acfbaf36f744e25/LICENSE) | 2026-12-30 |

Hugging Face revisions and licence-text SHA-256:

- `Qwen/Qwen3-30B-A3B-Instruct-2507` revision `0d7cf23991f47feeb3a57ecb4c9cee8ea4a17bfe`: model card declares `license: apache-2.0`; licence text `05cab46843576551502bfdf712f84e93e6e9590d9997306ed4f6635ef82811d9` (matches recorded).
- `mistralai/Mistral-Small-3.2-24B-Instruct-2506` revision `95a6d26c4bfb886c58daf9d3f7332c857cb27b43`: model card declares `license: apache-2.0`; licence text `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` (matches recorded). The model repository still has no separate LICENSE file; the licence text checked is the canonical Apache License 2.0.
- `microsoft/phi-4` revision `2db69c1c3e91a05d2c64a3185acfbaf36f744e25`: model card declares `license: mit`; licence text `c49419617a6070bcb197cfe272f7007fdec3e790dbb529cb995473bd69c0bd51` (matches recorded).

`google/gemma-4-31b-it` is excluded, as in the signed D1 declaration.

## Hash re-verification

Ran `sha256sum -c SHA256SUMS` in `decide/shared-adopt/phase3/demo/edtech-train-d1-r96/`: 11 of 11 OK, exit code 0. Nothing re-frozen.

```
prompts.jsonl: OK
system_prompts.json: OK
licenses.json: OK
leak-check.json: OK
initial-candidates.jsonl: OK
freeze_prompts.py: OK
academic_source.py: OK
other_source.py: OK
README.md: OK
internal_overlap.py: OK
internal-overlap.json: OK
```

```
ee2c6f86a3be885950f8948604f72cf43257b19a698daf9d801497fbfa619467  prompts.jsonl
2a650408ce9f3cda01e84cbce968e72b53e8c3769c18fb84e9fa63e1e7e53ed6  system_prompts.json
```

Signed D1 declaration `demo/DECLARATION-DEMO-D1-signed-t263s1843.md`: SHA-256 `8b20f302ebcd28b223397a85eabddfc06b1d81a5cd699d550d9e0ffe11e43f97`.
