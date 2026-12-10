---
name: admin-adds-an-api-candidate-to-the-registry
type: story
epic: any-product-starts-from-ready-made-api-operations
change: ship-api-candidates-with-the-shared-registry
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an administrator, I want to pick a ready-made API operation and add it to a connection, so that I can use a common service without describing it myself.

## Acceptance criteria

- Given no internet access, when I open the candidates, then they are listed.
- Given a candidate of a tenant system, when I add it, then I am asked for the real address before the connection can be used.
- Given an operation I already added and changed, when I add the candidate again, then my operation is kept.

## Specification elements this story changes

- features/add-operations-from-api-candidates
