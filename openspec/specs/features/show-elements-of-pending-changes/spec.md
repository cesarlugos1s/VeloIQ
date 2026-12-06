---
name: show-elements-of-pending-changes
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: pages of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - show-pending-elements-on-documentation-site
  epics:
  - review-specifications-before-applying-them
  stories:
  - reviewer-reads-pending-elements
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_collect_pending_elements
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_pending_capability_features
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_pending_property_rows
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_pending_state
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_pending_status_rows
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_stage_pending_element_pages
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_stage_table_assets
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::menu_title
  - backend/veloiq_framework/documentation_workflow/documentation_site_tables.py::render_status_view
implementation-status: implemented
implemented-in-version: unreleased
---
# features/show-elements-of-pending-changes Specification

## Purpose

Show the specification elements of pending changes on the documentation site.

## Requirements

### Requirement: Page for each pending element
Each specification element of a pending change, of every element type, SHALL have a page under that change, with the name bar, title, properties, requirements and, for an entity definition or a feature, its data. The page SHALL be marked as pending, and the menu SHALL list it under its change.

#### Scenario: First change of a project
- **WHEN** a project has no applied element and a pending change that adds a feature
- **THEN** the feature has a page

### Requirement: List new pending elements by type
An element that a pending change adds and that is not applied yet SHALL also be listed in the menu under its element type, marked as pending. Names that link to such an element SHALL open its page.

#### Scenario: Pending business rule
- **WHEN** a reader opens the business rules section of the menu
- **THEN** the rules of pending changes are listed and marked as pending

### Requirement: Keep applied pages unchanged
A pending change that modifies an applied element SHALL NOT change the page of the applied element. Pending elements SHALL NOT count in the implementation numbers of the home page, and the implemented, partial and planned numbers of the status page SHALL count applied elements only.

#### Scenario: Modified feature
- **WHEN** a pending change modifies an applied feature
- **THEN** the feature's page shows the applied specification

### Requirement: State that a pending element is not applied
The properties table of each pending element page SHALL show an implementation row saying that its change is not applied, with how many of the change's tasks are done. The row SHALL be among the properties that are not folded.

#### Scenario: Nothing built
- **WHEN** a reader opens a feature of a change with none of its 20 tasks done
- **THEN** the page says the change is not applied and 0 of 20 tasks are done

### Requirement: Link a pending element to its related pages
A pending capability page SHALL list its features, applied and pending, with links and the state of each. Each pending element page SHALL link to its change and to the user stories and epics that ask for it.

#### Scenario: Capability of a pending change
- **WHEN** a reader opens a pending capability that has pending features
- **THEN** each feature is listed with a link to its page

#### Scenario: Pending feature
- **WHEN** a reader opens a pending feature
- **THEN** its capability, change, user stories and epics are links

### Requirement: Say the type of each pending element in the menu
Under its change, the menu title of each pending element SHALL start with its element type, taken from the type labels of the documentation workflow, such as `Feature: name (pending)`. Under its element type, the title SHALL NOT repeat the type. Each element SHALL have one page only: for a new element, the entry under the change SHALL be a link to the page listed under its type.

#### Scenario: Open a change in the menu
- **WHEN** a reader opens a pending change in the menu
- **THEN** each of its specification elements starts with its type, like its epics and user stories

#### Scenario: Open a type section
- **WHEN** a reader opens the features section of the menu
- **THEN** the pending features are listed by name, without a type prefix

### Requirement: Show pending elements on the status page
When there are pending changes with elements, the page of the implementation status by epic SHALL add to its summary the row Pending, not applied, with the number of different pending elements, and below its table a table of those elements: epic, element type, element linked to its pending page, change and tasks done. An element of several epics SHALL have a row for each and count once. Without pending elements the page SHALL be as before.

#### Scenario: Everything pending
- **WHEN** a project has no applied element and a pending change that adds a feature
- **THEN** the summary shows 0 implemented, 0 partial, 0 planned and 1 pending, and the feature is listed with its epic

### Requirement: Search, sort and filter the status page tables
Every table that lists elements on the page of the implementation status by epic, however few its rows, SHALL have a text search, SHALL sort by a click on a column header and SHALL have a filter for each column. The summary table of row counts SHALL have none of them.

#### Scenario: Small list
- **WHEN** a reader opens the status page and one pending element is listed
- **THEN** that table can be searched, sorted and filtered by each of its columns

#### Scenario: Summary
- **WHEN** a reader opens the status page
- **THEN** the summary of counts is a plain table
