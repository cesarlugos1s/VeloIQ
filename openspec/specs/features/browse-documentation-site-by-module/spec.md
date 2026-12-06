---
name: browse-documentation-site-by-module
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
  - reader-browses-specifications-by-module
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_module_menu_lines
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_stage_multi_module_change_pages
  - backend/veloiq_framework/documentation_workflow/documentation_site_tables.py::render_epic_view
  - backend/veloiq_framework/documentation_workflow/documentation_site_tables.py::render_home_page
  - backend/veloiq_framework/documentation_workflow/documentation_site_tables.py::render_module_view
  - backend/veloiq_framework/documentation_workflow/documentation_site_tables.py::render_status_view
implementation-status: implemented
implemented-in-version: unreleased
---
# features/browse-documentation-site-by-module Specification

## Purpose

Browse the documentation site module first.

## Requirements

### Requirement: Module first menu
When a specification has modules, the menu SHALL list each module with its elements and the changes that name only that module, followed by the elements without a module under the sections used today. A change that names several modules SHALL be listed once, in a Multi-module Changes section, and each of its modules SHALL have one linked table of such changes with their modules and state. A change that names no module SHALL be listed under Changes. A change page SHALL show its modules. Pending items SHALL stay marked as pending.

#### Scenario: Change of two modules
- **WHEN** a reader opens the site of a specification with a change of two modules
- **THEN** the change is listed once under Multi-module Changes and both modules link to it from their table

### Requirement: Module on pages and tables
An element page SHALL show its module in the properties table and name bar. The home page SHALL count elements by module, and every traceability table SHALL have a module column with its filter, left blank for an element without a module.

#### Scenario: Filter by module
- **WHEN** a reader filters the status page by a module
- **THEN** only that module's elements are listed

### Requirement: Unchanged without modules
A specification with no module SHALL have the same menu and pages as before.

#### Scenario: Existing project
- **WHEN** a project has not assigned any module
- **THEN** its site is unchanged
