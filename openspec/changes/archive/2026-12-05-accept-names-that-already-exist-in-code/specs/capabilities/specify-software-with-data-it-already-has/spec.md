---
name: specify-software-with-data-it-already-has
type: capabilities
stories:
- author-specifies-existing-names
---
## Purpose

Specify software whose data was named before the naming conventions, without renaming it.

## ADDED Requirements

### Requirement: Names as in the code
The documentation workflow SHALL let a project describe its existing relations and fields under the names its code uses, and SHALL keep applying the naming conventions to new ones.

#### Scenario: Existing relation
- **WHEN** a project specifies a requirement that relies on a relation its code already has
- **THEN** the requirement points to it by its name in the code
