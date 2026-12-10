---
name: admin-imports-a-large-vendor-description
type: story
epic: import-vendor-api-descriptions-reliably
change: complete-the-openapi-operation-import
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an administrator, I want to import from a very large vendor description, so that I can use APIs such as payment or office suites without the application failing.

## Acceptance criteria

- Given a description as large as Stripe's or Microsoft Graph's, when I preview it, then I see its operations and the application stays within its memory limit.
- Given the list of operations, when I choose some and import them, then each is recorded with its inputs and output.

## Specification elements this story changes

- features/import-and-record-api-operations
- non-functional-requirements/openapi-import-stays-within-bounded-memory
