---
name: resize-collapsible-side-panels
type: feature
capability: personalization-console
data-not-applicable: The rows are non-model data built when requested from the registered
  providers; no model is added or changed
created: '2026-12-25'
created-in-version: unreleased
last-changed: '2026-12-25'
last-changed-in-version: unreleased
origin:
  changes:
  - add-personalization-console
  epics:
  - administrators-see-and-grow-personalizations-in-one-console
  stories:
  - user-resizes-the-side-panels
implemented-by:
  components:
  - packages/ui/src/components/PageStyling/collapsibleSidePanel.tsx::CollapsibleSidePanel
  - packages/ui/src/components/PageStyling/collapsibleSidePanel.tsx::SidePanelResizeHandle
  - packages/ui/src/components/PageStyling/collapsibleSidePanel.tsx::useRememberedPanelWidth
implementation-status: implemented
implemented-in-version: unreleased
---
# features/resize-collapsible-side-panels Specification

## Purpose

Let every tool page resize its side panels with one shared component.

## Requirements

### Requirement: Resizable shared side panel
The shared collapsible side panel of the VeloIQ user interface package SHALL optionally be resizable by dragging its inner edge, within a minimum and a maximum width, and SHALL remember the width in the browser under the storage key of the panel.

#### Scenario: Width kept
- **WHEN** a user resizes a panel and opens the page again
- **THEN** the panel has that width

### Requirement: Collapse and resize together
A resizable panel that is collapsed SHALL show the narrow column with its name, and SHALL return to its remembered width when expanded.

#### Scenario: Expanding
- **WHEN** a user collapses and expands a resized panel
- **THEN** the previous width is restored

### Requirement: Existing pages unchanged
A page that does not ask for resizing SHALL look and behave as before.

#### Scenario: Existing builder page
- **WHEN** an existing page uses the shared panel without resizing
- **THEN** its panels keep their fixed widths

### Requirement: Keyboard resizing
The resize handle SHALL be reachable and movable with the keyboard.

#### Scenario: Arrow keys
- **WHEN** a user focuses the handle and presses an arrow key
- **THEN** the panel width changes
