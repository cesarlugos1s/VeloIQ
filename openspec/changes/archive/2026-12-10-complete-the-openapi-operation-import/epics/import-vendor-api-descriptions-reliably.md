---
name: import-vendor-api-descriptions-reliably
type: epic
change: complete-the-openapi-operation-import
created: '2026-12-10'
---
## Goal

Import the descriptions that API vendors publish, without exhausting the server and without losing what a call needs.

## Business value

Administrators connect the APIs they already use, and flows and agents get operations they can actually call.

## User stories

- admin-imports-a-large-vendor-description
- admin-imports-operations-with-all-their-inputs

## Out of scope

- Moving IQVigilant onto this importer, including the name under which it reads request bodies.
- A catalog of commonly used APIs.
- Following references to other files or addresses inside a description.
- Sending multipart request bodies, and OAuth with a user's consent.
- Formats other than OpenAPI 3 and Swagger 2.
