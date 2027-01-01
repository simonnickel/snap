# Resolving Findings

How an agent resolves the findings of a review.

## Evaluate

Form your own judgment on each finding before acting on it:

- Check against the source whether the problem holds.
- Decide whether fixing it makes the subject better, and whether the doubt of the finding holds.
- Treat the suggestion as one way to fix it, not as the answer.
- Before fixing it with another rule or special case, look for a simpler design in which the problem does not occur.

## Resolve

- Fix the finding, or reject it and record why it does not hold or is not worth the change.
- Fix every instance of the problem in the subject, not only the one the finding names.
- Fit the fix into the subject and related files, so they pass the content checks of `snap/docs/conventions/review.md`.
- Resolve findings that touch the same part together, so their fixes fit.
- Reject a finding outside the subject as out of scope, and add it to the TODO list unless an item already covers it.
- If the findings have a record, record the resolution as described in [recording-findings.md](recording-findings.md).
