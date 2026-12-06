---
name: reader-sees-pending-counts
type: story
epic: see-what-the-specification-holds
change: count-pending-elements-on-documentation-home-page
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want to see on the home page how many elements are pending, so that I know what is proposed before browsing.

## Acceptance criteria

- Given a pending change that adds elements, when I open the home page, then a row of their type counts them as pending.

## Specification elements this story changes

- features/count-pending-elements-on-home-page
