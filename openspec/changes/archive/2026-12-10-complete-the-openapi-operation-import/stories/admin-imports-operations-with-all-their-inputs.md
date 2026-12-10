---
name: admin-imports-operations-with-all-their-inputs
type: story
epic: import-vendor-api-descriptions-reliably
change: complete-the-openapi-operation-import
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an administrator, I want imported operations to keep their request bodies, allowed values and descriptions, so that flows and agents can call them correctly.

## Acceptance criteria

- Given a Swagger 2 or form-encoded operation, when I import it, then its request body is recorded.
- Given an imported operation with a form-encoded body, when it is called, then the body is sent form-encoded.
- Given a description with something that cannot be read, when I preview it, then I am told what was left out.

## Specification elements this story changes

- features/import-and-record-api-operations
- features/test-an-operation-from-the-registry
