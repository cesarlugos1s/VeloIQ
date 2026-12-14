---
name: ship-specification-workflow-with-new-applications
type: features
capability: trace-specification-changes-by-release
stories:
- host-application-author-receives-the-specification-workflow
data-not-applicable: scaffold files; no stored data
---
## Purpose

A host application created with the VeloIQ framework contains the specification workflow, so that its changes are added and traced as those of the framework and the extension packages.

## ADDED Requirements

### Requirement: Copy the specification workflow into a new application
`veloiq new` SHALL copy the common specification workflow into the `docs` folder of the new application, with the application development standards, and the `CLAUDE.md` of the new application SHALL require reading it before a specification or code is changed.

#### Scenario: New application
- **WHEN** an author creates an application with `veloiq new`
- **THEN** its `docs` folder contains the common specification workflow and its `CLAUDE.md` links to it

### Requirement: Keep one source of the workflow text
The copy SHALL come from a single source file of the VeloIQ framework, so that `docs/common-specification-workflow.md` and the scaffold cannot differ.

#### Scenario: Workflow text changes
- **WHEN** the common specification workflow changes in the framework
- **THEN** the next application created contains the changed text
