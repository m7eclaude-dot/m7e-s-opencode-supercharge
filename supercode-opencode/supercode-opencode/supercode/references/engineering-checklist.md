# Engineering checklist

## Scope and safety

- [ ] Existing user changes preserved (`git status` inspected).
- [ ] Change is limited to the requested behavior.
- [ ] No secrets, credentials, private data, or unnecessary telemetry added.
- [ ] No destructive operation or external publication without approval.
- [ ] No third-party source copied without license review.

## Engineering quality

- [ ] Existing architecture and naming conventions followed.
- [ ] Errors are handled at the correct boundary.
- [ ] Inputs are validated where trust boundaries exist.
- [ ] Dependencies are justified and version constraints are appropriate.
- [ ] Accessibility, localization, and backwards compatibility considered where relevant.
- [ ] Tests cover normal behavior and important edge cases.

## Verification

- [ ] Focused tests run.
- [ ] Lint/format/type checks run where available.
- [ ] Final diff reviewed for accidental edits and debug output.
- [ ] Missing or blocked checks disclosed.
- [ ] Performance claims supported by repeatable measurements.

## Research

- [ ] Sources are relevant and current enough for the decision.
- [ ] Candidate license identifiers checked.
- [ ] Stars/popularity not treated as quality evidence.
- [ ] Facts separated from inference.
- [ ] URLs and access dates recorded.
