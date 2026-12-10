---
name: specify-on-framework-data-without-copying-it
type: epic
change: share-framework-entity-definitions-with-other-specifications
created: '2026-12-10'
---
## Goal

Let a specification of an extension package or of a host application build on the VeloIQ framework's data without copying its definitions.

## Business value

Each framework entity is defined in one place, so specifications do not drift apart, and the specification of a framework part can live in the framework.

## User stories

- author-points-to-framework-data-from-another-specification

## Out of scope

- Pointing to framework capabilities, features or other elements, or naming them as prerequisites.
- Pointing from one extension package's specification to another's.
- Moving the specification of the shared connection registry.
