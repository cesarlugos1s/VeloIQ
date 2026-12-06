---
name: reader-sees-pending-notice
type: story
epic: recognize-pending-specifications
change: format-documentation-site-pending-notice
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want to see a clear warning on the pages of a pending change, so that I do not mistake a proposal for what is built.

## Acceptance criteria

- Given a page of a pending change, when I open it, then the notice is a warning box and no markup is shown.

## Specification elements this story changes

- features/format-pending-change-notice
