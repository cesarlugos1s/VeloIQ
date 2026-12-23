---
name: read-specifications-on-documentation-site
type: capability
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - collapse-documentation-site-panels
  - keep-documentation-site-page-name-visible
  - show-documentation-site-titles-above-properties
  - search-documentation-site-opened-from-disk
  - fold-secondary-documentation-site-properties
  - add-dark-mode-to-documentation-site
  - add-documentation-site-page-navigation-controls
  epics:
  - read-specifications-comfortably
  - know-which-specification-is-being-read
  - read-pages-with-one-layout
  - find-specifications-without-web-server
  - reach-specification-text-sooner
  - read-specifications-in-dark-mode
  - move-through-long-specifications
  stories:
  - reader-collapses-side-panels
  - reader-sees-which-element-is-shown
  - reader-finds-title-at-top-of-page
  - reader-searches-site-opened-from-disk
  - reader-starts-with-specification-text
  - reader-switches-documentation-site-colours
  - reader-returns-to-top-and-moves-between-pages
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_folded_properties
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_search_configuration
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_split_leading_title
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_stage_panel_assets
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_theme_configuration
implementation-status: partial
features-implemented: 13
features-total: 14
features-missing:
- show-the-change-of-each-requirement-on-element-pages
---
# capabilities/read-specifications-on-documentation-site Specification

## Purpose

Let people read the specifications comfortably on the generated documentation site.

## Requirements

### Requirement: Reader controls the reading width
The documentation site SHALL let a reader give the specification text the room taken by the side panels, and take it back.

#### Scenario: Reading a wide table
- **WHEN** a reader hides the side panels of a page with a wide table
- **THEN** the table is shown with more width

### Requirement: Reader knows what is being read
The documentation site SHALL keep the name of the specification element or change page being read in view.

#### Scenario: Long page
- **WHEN** a reader scrolls to the end of a long specification
- **THEN** its name is still visible

### Requirement: Pages share one layout
The documentation site SHALL show the title of a page before the properties that describe it.

#### Scenario: Two kinds of page
- **WHEN** a reader opens a feature and then a user story
- **THEN** both show the title above the properties table

### Requirement: Reader can search the site
The documentation site SHALL let a reader search it.

#### Scenario: Opened from disk
- **WHEN** a reader opens the built site from its files
- **THEN** the reader can search it

### Requirement: Text before secondary properties
The documentation site SHALL show the text of a specification before the reader needs to scroll past secondary properties.

#### Scenario: Element page
- **WHEN** a reader opens an element page
- **THEN** the secondary properties are folded

### Requirement: Reader chooses light or dark
The documentation site SHALL be readable in a light and in a dark mode.

#### Scenario: Dark room
- **WHEN** a reader switches to dark mode
- **THEN** the pages are dark

### Requirement: Reader moves between pages
The documentation site SHALL let a reader move within and between pages without the menu.

#### Scenario: Next element
- **WHEN** a reader reaches the end of a page
- **THEN** the next page is one link away
