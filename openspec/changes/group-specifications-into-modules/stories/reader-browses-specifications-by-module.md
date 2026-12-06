---
name: reader-browses-specifications-by-module
type: story
epic: organize-specifications-by-module
change: group-specifications-into-modules
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want to browse by module, so that I read one module's specification together.

## Acceptance criteria

- Given modules, when I open the site, then the menu lists each module with its elements and changes.
- Given a change of two modules, then it is listed once, and each of the two modules links to it.
- Given no module anywhere, then the menu is as today.

## Specification elements this story changes

- capabilities/organize-specifications-into-modules
- features/browse-documentation-site-by-module
