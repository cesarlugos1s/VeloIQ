---
name: trace-specification-changes-by-release
type: capabilities
---
## Purpose

Every specification change of the VeloIQ framework, an extension package or a host application is traceable from its proposal, through its application, to the Product Version that releases it.

## ADDED Requirements

### Requirement: Trace every change by Product Version
Each specification change SHALL be recorded as a Pending Change until it is applied, SHALL then be recorded under `unreleased` until the product is tagged, and SHALL never be recorded under a Product Version that was released before the change was applied.

#### Scenario: A change is proposed and applied after a release
- **WHEN** an author applies a change after the latest git tag
- **THEN** the change is recorded under `unreleased`, not under that git tag
