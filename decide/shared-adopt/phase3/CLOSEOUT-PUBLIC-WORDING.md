# Close-out: public wording (drafts only)

Record only. Nothing here is applied to the Hugging Face model card, tryairp.com, or dev.tryairp.com. Publishing and live-site changes stay with Justin.

R-82: v3 figure withdrawn from the public wording pending a label audit; record `V3-MISS-AUDIT-2026-12-29.md` in draft PR `records/v3-miss-audit`.

## R-82 (comment 8171688748), amending R-81 instruction 2 (comment 8171410425)

The R-81 paragraph was replaced, before any card went to Justin and before anything was applied. Both drafts now carry the R-82 paragraph verbatim. The heading already present in each draft is kept; the paragraph text after that heading is the R-82 text word for word.

- Hugging Face card draft of `avg-f05-s14` (`AIRP-spec/airp-shared-primitives-modernbert-large`, live revision `4300d9436a6e54d4711a0225ed4f1c71566f026e`, unchanged): local draft `/workspace/r81-wording/README.hf.draft.md`. The section is inserted after the opening notice, under the heading `## Measured limits (December 2026)`.
- Site draft: `packages/ui/src/IntroDialog.tsx` in the local `records/headext-closeout` checkout, inserted after the Rule Evaluator paragraph. tryairp.com currently serves only the paused page ("The AIRP demo is paused for now. Check back soon."), which does not describe the model's ability to detect harmful output. dev.tryairp.com is behind Cloudflare Access; the draft uses the demo intro in the repository source.

The cycle-7 certification result stands as recorded. Nothing is rescored. The closure stands on the v3-safety half, which this audit does not touch.

The 40 opened ids are in `decide/shared-adopt/phase3/audit/V3-OPENED-IDS-audit-2026-12-29.txt` in draft PR `records/v3-miss-audit` (#41). They are excluded from any future v3 certification count. No v3 rows were opened for this step.

$0, no pod, no inference.
