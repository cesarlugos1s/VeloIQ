---
name: author-sets-change-priority
type: story
epic: prioritize-changes-by-urgency
change: prioritize-specification-changes
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a specification author, I want to give each change a Priority of critical, high, medium, low or very low, so that the team knows which change to work on first.

## Acceptance criteria

- Given a new change, when I create it with a Priority, then the Priority is recorded in its `.openspec.yaml`.
- Given an existing change, pending or archived, when I set its Priority, then it is recorded and the rest of its metadata is kept.
- Given a Priority that is not one of the five, then the command refuses it and names the valid ones.
- Given a new change created without a Priority, then its Priority is high.
- Given a change that records no Priority, then its Priority is high and every documentation command behaves as before.

## Specification elements this story changes

- features/record-priority-of-a-change
