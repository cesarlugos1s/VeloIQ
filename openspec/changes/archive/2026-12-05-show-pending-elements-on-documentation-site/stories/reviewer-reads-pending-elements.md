---
name: reviewer-reads-pending-elements
type: story
epic: review-specifications-before-applying-them
change: show-pending-elements-on-documentation-site
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reviewer, I want to read the capabilities, features and other elements of a pending change on the documentation site, so that I can approve or correct them.

## Acceptance criteria

- Given a pending change that adds elements, when I open the site, then each is listed under its element type, marked as pending, and has a page.
- Given a pending change that modifies an applied element, then the applied page is unchanged and the change lists its own page.
- Given an applied project with no pending change, then the site is as before.

## Specification elements this story changes

- features/show-elements-of-pending-changes
