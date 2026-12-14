---
name: host-application-author-receives-the-specification-workflow
type: story
epic: authors-trace-each-change-from-proposal-to-release
change: trace-specification-changes-from-proposal-to-release
created: '2026-12-13'
design:
- high-level-design
---
## User story

As a host application author, I want a new application to contain the specification workflow, so that its changes are added and traced in the same way as those of the VeloIQ framework and the extension packages.

## Acceptance criteria

- Given I create an application with `veloiq new`, when I open its `docs` folder, then it contains the common specification workflow.
- Given the common specification workflow changes in the VeloIQ framework, when the next application is created, then it receives the changed text.

## Specification elements this story changes

- capabilities/trace-specification-changes-by-release
- features/ship-specification-workflow-with-new-applications
