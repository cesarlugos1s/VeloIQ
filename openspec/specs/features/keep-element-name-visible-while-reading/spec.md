---
name: keep-element-name-visible-while-reading
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: layout of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - keep-documentation-site-page-name-visible
  epics:
  - know-which-specification-is-being-read
  stories:
  - reader-sees-which-element-is-shown
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_pending_edit_button
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_stage_panel_assets
implementation-status: implemented
implemented-in-version: unreleased
---
# features/keep-element-name-visible-while-reading Specification

## Purpose

Keep the name of the specification element or change page being read visible on the documentation site.

## Requirements

### Requirement: Name bar on element pages
Each page of a specification element, of every element type, SHALL show a name bar with the element type and the element name, such as `features › accept-declared-existing-names-in-entity-definitions`. The texts SHALL come from the specification's folder names.

#### Scenario: Feature page
- **WHEN** a reader opens the page of a feature
- **THEN** the name bar shows its type and name above the properties table

### Requirement: Name bar on change pages
Each page of a change SHALL show a name bar with the change name and the page title, for the proposal, epics, user stories, high-level design, low-level designs and tasks. A pending change SHALL be marked in the name bar as it is in the menu.

#### Scenario: Design page
- **WHEN** a reader opens the high-level design of a change
- **THEN** the name bar shows the change name followed by the page title

### Requirement: Name bar stays visible
The name bar SHALL stay directly under the site header while the page scrolls, at every window width, without covering a heading reached through a link. A name too long for one line SHALL wrap. Pages that are neither of an element nor of a change SHALL have no name bar.

#### Scenario: Following the table of contents
- **WHEN** a reader follows a link of the table of contents
- **THEN** the heading is shown below the name bar
