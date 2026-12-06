---
name: reader-sees-the-change-of-each-requirement
type: story
epic: know-which-change-introduced-each-requirement
change: show-which-change-introduced-each-requirement
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want each requirement to show the change that introduced it and the changes that modified it, so that I can tell which requirements belong to which stage.

## Acceptance criteria

- Given a requirement added by one change and modified by a later one, when I open its element page, then I see both changes, linked.
- Given a requirement of a pending change, when I open the element page of an existing element, then the requirement is not listed there, and the change page shows it as pending.
- Given a project without changes, when the site is built, then the pages are unchanged.

## Specification elements this story changes

- features/show-the-change-of-each-requirement-on-element-pages
