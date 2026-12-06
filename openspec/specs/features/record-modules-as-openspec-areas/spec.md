---
name: record-modules-as-openspec-areas
type: feature
capability: organize-specifications-into-modules
data-not-applicable: layout of specification files and of the documentation site;
  no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - group-specifications-into-modules
  epics:
  - organize-specifications-by-module
  stories:
  - author-puts-specifications-into-modules
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_modules_of_elements
  - backend/veloiq_framework/documentation_workflow/find_specification_elements_in_modules.py::list_element_folders
  - backend/veloiq_framework/documentation_workflow/find_specification_elements_in_modules.py::modules_of_change
  - backend/veloiq_framework/documentation_workflow/find_specification_elements_in_modules.py::record_modules_of_change
  - backend/veloiq_framework/documentation_workflow/scaffold_documentation_files.py::move_element_to_module
  - backend/veloiq_framework/documentation_workflow/validate_documentation_change.py::_module_problems
implementation-status: implemented
implemented-in-version: unreleased
---
# features/record-modules-as-openspec-areas Specification

## Purpose

Record the module of capabilities, entity definitions and changes with OpenSpec's own areas.

## Requirements

### Requirement: Module of an element
A Module SHALL be an OpenSpec area. The module of an element other than a feature or the data model, such as a capability, entity definition or business rule, SHALL be its area folder: `specs/<element type>/<module>/<name>`, in applied specifications and in changes. It SHALL have at most one module. Element names SHALL stay unique across modules.

#### Scenario: New capability
- **WHEN** an author creates a capability with a module
- **THEN** it is created in that area folder and the change validates and applies

### Requirement: Modules of a change
A change SHALL name its modules, one or more, in `affected_areas` of its `.openspec.yaml`. Change folders SHALL stay directly under `openspec/changes`.

#### Scenario: Change of two modules
- **WHEN** an author creates a change with two modules
- **THEN** both are listed in `affected_areas`

### Requirement: Module names
A module name SHALL be the name of the code's module folder when the code has that module, such as `exception_alert`, and otherwise lower case words joined by hyphens or underscores. A module SHALL be optional.

#### Scenario: No module
- **WHEN** a specification names no module
- **THEN** every documentation command behaves as before

### Requirement: Inherit the module
A feature SHALL take the module of its capability and SHALL NOT record a module of its own. Epics and user stories SHALL be listed with their changes.

#### Scenario: Feature
- **WHEN** a capability is in a module
- **THEN** its features belong to that module

### Requirement: Assign a module to an existing element
A documentation command SHALL move an existing element that can be in a module, applied or in a pending change, into a module or out of it, keeping its name and history, so that links and code markers still apply. It SHALL refuse a name that already exists in the target.

#### Scenario: Existing capability
- **WHEN** an author assigns a module to an applied capability
- **THEN** its folder moves to the area and `veloiq docs change validate` and the site still find it

### Requirement: Same path as the applied element
Validation SHALL refuse a change that carries an element at a path other than the applied one, which would create a second element.

#### Scenario: Moved element
- **WHEN** a pending change still has the old path of a moved capability
- **THEN** validation names the path to use

### Requirement: Every command understands areas
Validation, apply, code indexing, help drafts and the data references of requirements SHALL work for elements in area folders as for the others.

#### Scenario: Code marker
- **WHEN** a code marker names a capability that is in a module
- **THEN** its implementation status is recorded
