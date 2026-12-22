---
name: developer-is-told-of-a-marker-that-cannot-be-read
type: story
epic: trust-the-implementation-status
change: report-and-read-every-code-marker
created: '2026-12-22'
design:
- high-level-design
---
## User story

As a developer, I want to be told of a code marker that does not count, so that I can move it.

## Acceptance criteria

- Given a code marker attached to no code, when the code is indexed, then the source file and line number are reported.

## Specification elements this story changes

- capabilities/compute-implementation-status-from-code
- features/report-a-code-marker-that-cannot-be-read
