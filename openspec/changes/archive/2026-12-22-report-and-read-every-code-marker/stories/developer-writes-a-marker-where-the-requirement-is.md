---
name: developer-writes-a-marker-where-the-requirement-is
type: story
epic: trust-the-implementation-status
change: report-and-read-every-code-marker
created: '2026-12-22'
design:
- high-level-design
---
## User story

As a developer, I want to write a code marker next to the code that implements a requirement, so that the requirement counts as implemented.

## Acceptance criteria

- Given a code marker above a field of a model class, when the code is indexed, then the requirement counts as implemented.
- Given a code marker above a multi-line decorator, when the code is indexed, then it is attached to the decorated function.

## Specification elements this story changes

- capabilities/compute-implementation-status-from-code
- features/read-a-code-marker-wherever-it-is-written
