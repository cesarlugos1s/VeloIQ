---
name: reader-collapses-side-panels
type: story
epic: read-specifications-comfortably
change: collapse-documentation-site-panels
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want to collapse and expand the left menu and the right table of contents, so that the specification text uses more of the window while I read.

## Acceptance criteria

- Given a page with a left menu, when I collapse it, then a narrow column with an expand arrow and the panel's name written vertically takes its place, and the text widens.
- Given a page with a table of contents, when I collapse it, then the same happens on the right.
- Given a collapsed side panel, when I activate its narrow column, then the side panel is shown again.
- Given a side panel I collapsed, when I open another page or reload, then it is still collapsed.
- Given both side panels collapsed on a wide window, then the text uses the full window width.
- Given a narrow window, then the theme's own drawer behaves as before.

## Specification elements this story changes

- capabilities/read-specifications-on-documentation-site
- features/collapse-documentation-site-side-panels
