---
name: author-points-to-framework-data-from-another-specification
type: story
epic: specify-on-framework-data-without-copying-it
change: share-framework-entity-definitions-with-other-specifications
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an author of the specification of an extension package or of a host application, I want my requirements to point to the VeloIQ framework's entity definitions, so that I do not keep copies of them.

## Acceptance criteria

- Given a requirement with a `Data:` line naming a field of a framework entity, when I validate the change, then it passes.
- Given a relation between one of my entities and a framework entity, when only my definition lists it, then validation passes.
- Given a change that defines an entity with the name of a framework entity, when I validate it, then it fails and names the entity.
- Given a computer without a network connection or a copy of the framework repository, when I validate or build the site, then both work from the installed framework.

## Specification elements this story changes

- capabilities/build-specifications-on-framework-data
- features/point-to-framework-entity-definitions
