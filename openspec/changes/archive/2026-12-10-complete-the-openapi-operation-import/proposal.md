## Why

The importer was run on the descriptions that 23 vendors publish. Four fail outright: Stripe and Microsoft Graph exhaust a 6 GB memory limit, Zendesk is rejected as unreadable and Xero crashes on a date. Four lose every request body (Slack, Twilio, Klaviyo, DocuSign) and five lose some. DocuSign's 5 MB file produced 653 MB of stored schema. Allowed values are always dropped. On a server without a memory limit, one preview can take the application down.

## What Changes

- The preview lists operations without their schemas; schemas are read for the chosen operations only, and are bounded in size.
- Request bodies of every content type are recorded, with the content type, and sent accordingly.
- Allowed values and full descriptions are kept.
- Vendor YAML with dates or a lone equals sign is read.
- The preview says what was left out, and suggests the server address and authentication.

## Capabilities

### New Capabilities

- `non-functional-requirements/openapi-import-stays-within-bounded-memory`: limits on size, memory and time

### Modified Capabilities

- `features/import-and-record-api-operations`: list first, schemas for the chosen ones, complete inputs, warnings and suggestions
- `features/test-an-operation-from-the-registry`: bodies sent in their declared format

## Impact

- VeloIQ framework: the importer, the registry's preview endpoints, the sending of calls, and the shared import screen in `packages/ui`.
- The preview endpoints no longer answer schemas; the shared screen asks for them when operations are imported.
- Integration Hub: calls through the registry gain the declared format; its code does not change.
- IQVigilant: not affected, it has its own importer until a later change.
- Operations already recorded keep working; import them again to gain their bodies and allowed values.
