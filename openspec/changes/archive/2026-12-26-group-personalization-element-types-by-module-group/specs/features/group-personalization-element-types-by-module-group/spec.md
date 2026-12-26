---
name: group-personalization-element-types-by-module-group
type: features
capability: personalization-console
stories:
- user-groups-element-types-by-module-group
data-not-applicable: grouping reads the declarations of the providers; nothing is
  stored
---
## Purpose

Let a user of the Personalization Console see the element types grouped by the licence module group of the package that provides them.

## ADDED Requirements

### Requirement: Grouped by module group
The Explore tab of the Personalization Console SHALL group element types by the licence module group of the module that provides each, with the name its package gives that group, and SHALL put VeloIQ's own types, which need no licence, under Data and Access (Named queries, Role access policies) or Pages and Navigation (Dashboard cells, Global search, Saved views, Banners, Help pages, Portals). A group with no element type to show SHALL not be shown. There SHALL be no choice of grouping.

#### Scenario: Exact groups
- **WHEN** Advanced Development and Integration Hub are installed
- **THEN** Business Rules, Webhooks and Integration flows are each in their own package's group

### Requirement: Two levels on each side of the map
The Map tab SHALL have two levels on each side of the chosen model or module: next to the centre one node for each module group with the number of its elements on that side, and beyond it one node for each of its element types with that type's count. Clicking an element type node SHALL show its elements one level further out, as today. Element types of the User Interface kind SHALL be on the right and all others on the left; a module group with types of both SHALL appear on both sides.

UI sample with example data; the text above decides:

<div style="overflow-x:auto;font-size:.7rem"><div style="display:flex;gap:8px;align-items:center;min-width:640px"><div style="flex:1"><div style="display:flex;gap:6px;align-items:center;justify-content:flex-end"><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Actions (2)</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Exception Definitions (1)</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Mechanisms (0)</div></div><div>—</div><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Exception Management (3)</div></div></div><div style="display:flex;gap:6px;align-items:center;justify-content:flex-end"><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Journeys (1)</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Journey steps (1)</div></div><div>—</div><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">UI Configuration &amp; Guided UX Flows (2)</div></div></div></div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap"><b>Order</b></div><div style="flex:1"><div style="display:flex;gap:6px;align-items:center;justify-content:flex-start"><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">UI Configuration &amp; Guided UX Flows (2)</div></div><div>—</div><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Page Configurations (2)</div></div></div><div style="display:flex;gap:6px;align-items:center;justify-content:flex-start"><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Pages and Navigation (4)</div></div><div>—</div><div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Saved views (3)</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:2px 8px;margin:3px 0;white-space:nowrap">Dashboard cells (1)</div></div></div></div></div></div>

#### Scenario: Counts
- **WHEN** a model has two Actions and one Exception Definition
- **THEN** the left side shows Exception Management (3), then Actions (2) and Exception Definitions (1)

#### Scenario: Group on both sides
- **WHEN** a module group provides Journeys and Page Configurations
- **THEN** it appears on the left with Journeys and on the right with Page Configurations

### Requirement: Journey steps are behaviour
Journey steps SHALL be of the Behaviour kind, as Journeys are, so that both are on the same side of the map.

#### Scenario: Map of a model with a journey step
- **WHEN** a journey has a step that shows the chosen model
- **THEN** Journey steps is on the left
