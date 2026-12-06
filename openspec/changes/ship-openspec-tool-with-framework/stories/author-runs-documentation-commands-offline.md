---
name: author-runs-documentation-commands-offline
type: story
epic: document-software-without-internet
change: ship-openspec-tool-with-framework
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a author, I want to run the documentation commands with no internet access, so that I can specify software anywhere.

## Acceptance criteria

- Given a machine with an empty npm cache and no internet access, when I create, validate and apply a change, then the commands succeed.

## Specification elements this story changes

- capabilities/write-specifications-without-internet
- features/run-documentation-commands-without-network
