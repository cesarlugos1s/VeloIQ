---
name: switch-documentation-site-colour-mode
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: layout of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - add-dark-mode-to-documentation-site
  epics:
  - read-specifications-in-dark-mode
  stories:
  - reader-switches-documentation-site-colours
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_theme_configuration
implementation-status: implemented
implemented-in-version: unreleased
---
# features/switch-documentation-site-colour-mode Specification

## Purpose

A light and dark switch in the site header, starting from the preference of the reader's system and remembered by the browser.

## Requirements

### Requirement: Switch the colour mode
The site header SHALL have a control that switches between light and dark mode. The first mode SHALL follow the system preference, and the browser SHALL remember the reader's choice. The name bar, side panel controls and tables SHALL be legible in both modes.

#### Scenario: Remembered
- **WHEN** the reader chooses dark mode and opens another page
- **THEN** that page is dark
