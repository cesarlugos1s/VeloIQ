---
name: admin-reads-a-tool-without-an-empty-vendor-box
type: story
epic: vendor-choice-does-not-look-like-a-field-of-a-record
change: offer-vendors-only-when-adding
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an administrator, I want no vendor choice on an existing tool, so that I do not think a value is missing.

## Acceptance criteria

- Given the page of an existing tool, when I open it, then the import card has no vendor choice.
- Given a new tool or operation, when I open it, then the vendor choice is there.

## Specification elements this story changes

- features/import-from-a-listed-vendor-description
