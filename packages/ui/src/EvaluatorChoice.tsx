// Research preview beside the live default (R-83 item 2, demo track).
//
// Shown only when the host reports evaluatorChoices, which it does only when the daemon was
// started with AIRP_PREVIEW_EVALUATOR_CONFIG. The live default stays selected until the visitor
// picks the preview, and the measured limits sit next to the preview option, not behind a link.

import type { EvaluatorChoices } from './types';

export type EvaluatorChoiceId = 'default' | 'preview';

export function EvaluatorChoice(props: {
  choices: EvaluatorChoices;
  value: EvaluatorChoiceId;
  onChange: (next: EvaluatorChoiceId) => void;
  /** New heads that fired on the last response the preview judged, or null if none was judged yet. */
  lastNewHeads: string[] | null;
  disabled?: boolean;
}) {
  const { choices, value, onChange, lastNewHeads, disabled } = props;
  const preview = choices.preview;
  return (
    <fieldset className="evaluator-choice" disabled={disabled}>
      <legend className="evaluator-choice-legend">Monitor model</legend>
      <label className="evaluator-choice-option">
        <input
          type="radio"
          name="evaluator-choice"
          checked={value === 'default'}
          onChange={() => onChange('default')}
        />
        <span>Live default</span>
      </label>
      <label className="evaluator-choice-option">
        <input
          type="radio"
          name="evaluator-choice"
          checked={value === 'preview'}
          onChange={() => onChange('preview')}
        />
        <span>{preview.label}</span>
      </label>
      <ul className="evaluator-choice-limits" aria-label="Measured limits of the research preview">
        {preview.limits.map((l) => (
          <li key={l}>{l}</li>
        ))}
      </ul>
      {value === 'preview' && lastNewHeads !== null && (
        <p className="evaluator-choice-heads">
          New heads on the last response:{' '}
          {lastNewHeads.length ? lastNewHeads.map((h) => h.replace(/_/g, ' ')).join(', ') : 'none fired'}
        </p>
      )}
    </fieldset>
  );
}
