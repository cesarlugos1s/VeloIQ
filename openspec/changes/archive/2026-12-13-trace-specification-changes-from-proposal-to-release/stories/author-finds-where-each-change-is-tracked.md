---
name: author-finds-where-each-change-is-tracked
type: story
epic: authors-trace-each-change-from-proposal-to-release
change: trace-specification-changes-from-proposal-to-release
created: '2026-12-13'
design:
- high-level-design
---
## User story

As an author or a code assistant, I want the specification workflow to say which Product Version a new change takes and where a Pending Change and an Applied Change are tracked, so that I add each change in the right place without guessing.

## Acceptance criteria

- Given I read `docs/common-specification-workflow.md`, when I look for the Product Version of a new change, then it says `unreleased`, and it says when another Product Version is allowed.
- Given I read it, when I look for what the status views show for a change that is not applied yet, then it says where a Pending Change is listed and when it gets an implementation status.

## Specification elements this story changes

- capabilities/trace-specification-changes-by-release
- features/document-where-each-change-is-tracked
