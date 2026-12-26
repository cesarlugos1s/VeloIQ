---
name: map-personalizations-of-a-model-or-module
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
  - administrator-views-the-personalization-map
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/build_personalization_map.py::build_personalization_map
  components:
  - packages/ui/src/pages/personalization/PersonalizationMapView.tsx::PersonalizationMapView
implementation-status: implemented
implemented-in-version: unreleased
---
# features/map-personalizations-of-a-model-or-module Specification

## Purpose

Show how one model or module is shaped, as a cause and effect chart.

## Requirements

### Requirement: Personalization map
The Map view SHALL draw the chosen model or module in the centre with the framework's cause and effect chart, the Behaviour, Answers and data and Access groups on the left and the User Interface groups on the right.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr 180px;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><div class="scroll"><div class="map"><div><details class="n" open><summary>Business rules · 2</summary><a class="el" href="#mockups">Credit limit rule</a><a class="el" href="#mockups">Require a delivery date</a></details><details class="n" open><summary>Exception definitions · 1</summary><a class="el" href="#mockups">Orders late for shipping</a></details><details class="n"><summary>Actions · 0</summary><span class="el muted">None yet</span></details></div><div class="l"></div><div class="c">Sales order</div><div class="l"></div><div><details class="n" open><summary>Page configurations · 3</summary><a class="el" href="#mockups">Show page</a><a class="el" href="#mockups">Edit page</a><a class="el" href="#mockups">List page</a></details><details class="n"><summary>Dashboard cells · 2</summary><a class="el" href="#mockups">Orders by status</a><a class="el" href="#mockups">Open orders</a></details><details class="n"><summary>Portals · 1</summary><a class="el" href="#mockups">Customer portal</a></details><details class="n" open><summary>Journey steps using it · 2</summary><a class="el" href="#mockups">Order to cash · step 2</a><a class="el" href="#mockups">Return handling · step 1</a></details></div></div></div></div>

#### Scenario: Opening the map
- **WHEN** a user chooses a model and opens the Map view
- **THEN** the chart shows one node for each type that has elements or can be added

### Requirement: Individual elements
A type node SHALL expand into one node for each Personalization Element, and a click on a Personalization Element node SHALL open it.

#### Scenario: Expanding a type
- **WHEN** a user clicks a type node
- **THEN** the nodes of its elements appear

### Requirement: Large groups
A group with more Personalization Elements than the configured maximum of nodes SHALL show the first ones and a node that opens the whole list in the Explore view.

#### Scenario: Many elements
- **WHEN** a group has more elements than the maximum
- **THEN** a show all node opens the filtered list
