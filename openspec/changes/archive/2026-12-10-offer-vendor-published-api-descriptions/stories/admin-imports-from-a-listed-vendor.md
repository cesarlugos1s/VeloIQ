---
name: admin-imports-from-a-listed-vendor
type: story
epic: connect-common-services-from-their-own-descriptions
change: offer-vendor-published-api-descriptions
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an administrator, I want to pick a vendor from a list and import some of its operations, so that I do not have to find its description.

## Acceptance criteria

- Given the import card, when I choose a vendor, then its description address is filled in.
- Given no internet access, when I read it, then I am told that it needs access and that I can supply the file instead.

## Specification elements this story changes

- features/import-from-a-listed-vendor-description
