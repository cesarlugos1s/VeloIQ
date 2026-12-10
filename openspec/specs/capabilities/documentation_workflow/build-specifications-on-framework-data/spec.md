---
name: build-specifications-on-framework-data
type: capability
created: '2026-12-10'
created-in-version: v0.9.10
last-changed: '2026-12-10'
last-changed-in-version: v0.9.10
origin:
  changes:
  - share-framework-entity-definitions-with-other-specifications
  epics:
  - specify-on-framework-data-without-copying-it
  stories:
  - author-points-to-framework-data-from-another-specification
implementation-status: implemented
implemented-in-version: unreleased
---
# capabilities/documentation_workflow/build-specifications-on-framework-data Specification

## Purpose

Specify software that builds on the VeloIQ framework without copying the framework's data definitions.

## Requirements

### Requirement: Framework data is defined once
The documentation workflow SHALL let a specification of an extension package or of a host application rely on the VeloIQ framework's entity definitions, and SHALL NOT require a copy of them.

#### Scenario: Extension package on a framework entity
- **WHEN** an extension package specifies a requirement that relies on a field of a framework entity
- **THEN** the requirement points to the framework's definition

```mermaid
flowchart LR
  framework[VeloIQ framework entity definitions] --> extension[Specification of an extension package]
  framework --> application[Specification of a host application]
```
