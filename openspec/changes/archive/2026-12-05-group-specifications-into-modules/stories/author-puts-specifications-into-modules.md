---
name: author-puts-specifications-into-modules
type: story
epic: organize-specifications-by-module
change: group-specifications-into-modules
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a specification author, I want to put capabilities, entity definitions and changes into modules, so that the specification is organized like the product.

## Acceptance criteria

- Given a module name, when I create a capability, entity definition or change with it, then it is recorded the way OpenSpec records areas.
- Given an existing capability or entity definition, when I assign it a module, then it moves to that area and its links still work.
- Given no module, then everything works as today.

## Specification elements this story changes

- capabilities/organize-specifications-into-modules
- features/record-modules-as-openspec-areas
