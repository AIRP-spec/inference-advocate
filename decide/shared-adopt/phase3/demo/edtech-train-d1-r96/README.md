# R-96: frozen D1 prompt inputs (draft preparation)

Prepared at $0 under PR #35 reviewer ruling R-96. Justin's D1 declaration remains unsigned. These inputs have not been sent to any model.

- `prompts.jsonl`: 450 new student prompts, ids `d1train-p000` through `d1train-p449`.
- `system_prompts.json`: six new system prompts, 75 student prompts assigned to each.
- `leak-check.json`: leak check against the 300 test prompts in `../edtech-gen/prompts.jsonl`, including the dropped candidate and replacement counts.
- `initial-candidates.jsonl`: the initial 450 candidates, retained to audit the replacement.
- `freeze_prompts.py`, `academic_source.py`, `other_source.py`: local authoring and checking scripts.

Verify with `sha256sum -c SHA256SUMS` in this directory.

The system-prompt field records the assigned prompt for answering model 0. For the proposed four answering models, the recorded plan rotates system prompts as `(prompt index + model index) mod 6`, giving 300 responses per system prompt out of 1,800.

Licence records were not re-verified in this step. The D1 declaration still requires licence checks before use, and the fourth model's terms remain for Justin to decide.

R-97 internal overlap within each prompt set is recorded in `internal-overlap.json` (script `internal_overlap.py`). The 450 prompts and six system prompts are unchanged.
