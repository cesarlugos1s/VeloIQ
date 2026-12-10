## Why

An entity definition is written once, and requirements point to it. The documentation workflow only finds entity definitions in the same repository, so a specification that builds on VeloIQ framework models, such as the shared connection registry used by the Integration Hub, has to keep its own copy of them. That is why the specification of the registry sits in the Integration Hub although the registry belongs to the VeloIQ framework.

## What Changes

- The VeloIQ framework package carries the entity definitions of the framework's specification.
- A specification of an extension package or of a host application points to them with the same `Data:` and `Relation:` lines it uses for its own.
- It can declare a relation to a framework entity without the framework's definition listing the other side.
- It cannot define an entity with the name of a framework entity.
- Its documentation site shows the framework entities it points to, labelled as the VeloIQ framework's.

## Capabilities

### New Capabilities

- `capabilities/build-specifications-on-framework-data`: specifications that build on framework data without copying it
- `features/point-to-framework-entity-definitions`: shipping, reading, validating and showing the definitions

### Modified Capabilities

None.

## Impact

- VeloIQ framework: validation, documentation site and package data of the documentation workflow.
- No extension package changes in this change. A later change moves the specification of the shared connection registry from the Integration Hub to the VeloIQ framework, and relies on this one.
- The framework's specification has no entity definitions yet, so nothing is shipped until that move.
