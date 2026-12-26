---
name: explore-personalizations-by-model-module-and-application
type: feature
capability: personalization-console
data-not-applicable: changes how the page behaves; uses no data of its own
created: '2026-12-25'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - add-personalization-console
  - open-console-elements-in-a-new-tab
  - show-no-empty-state-above-the-lists-of-the-models
  - show-element-types-as-cards-in-the-color-scheme
  - fold-every-element-group-when-the-console-loads
  - remove-the-element-panel-from-the-explore-view
  - show-each-module-once-and-in-the-language-of-the-screen
  - group-personalization-element-types-by-module-group
  epics:
  - administrators-see-and-grow-personalizations-in-one-console
  - administrators-keep-their-place-in-the-console
  - administrators-read-module-groups-without-confusion
  - administrators-tell-the-element-types-apart
  - administrators-open-the-console-without-waiting
  - administrators-see-more-of-each-element-list
  - administrators-read-the-console-in-one-language
  - administrators-browse-personalizations-by-module-group
  stories:
  - administrator-explores-personalizations
  - administrator-keeps-the-console-while-working-on-an-element
  - administrator-reads-the-groups-of-a-module
  - administrator-scans-the-element-types
  - administrator-loads-the-console-with-groups-folded
  - administrator-reads-the-element-lists-at-full-width
  - administrator-reads-module-names-once
  - user-groups-element-types-by-module-group
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/build_personalization_scope.py::build_personalization_scope
  - backend/veloiq_framework/personalization_console/build_personalization_scope.py::readable_modules_and_models
  - backend/veloiq_framework/personalization_console/personalization_element_scopes.py::scopes_of_element
  - backend/veloiq_framework/personalization_console/resolve_personalization_attachments.py::canonical_module_key
  components:
  - packages/ui/src/pages/personalization/PersonalizationConsolePage.tsx::badges
  - packages/ui/src/pages/personalization/PersonalizationElementGroups.tsx::PersonalizationElementGroups
  - packages/ui/src/pages/personalization/PersonalizationElementGroups.tsx::PersonalizationElementList
  - packages/ui/src/pages/personalization/PersonalizationElementGroups.tsx::modelWithDisplayNames
  - packages/ui/src/pages/personalization/PersonalizationScopePanel.tsx::PersonalizationScopePanel
  - packages/ui/src/pages/personalization/PersonalizationScopePanel.tsx::moduleOfChoice
  - packages/ui/src/pages/personalization/personalizationConsoleData.ts::openInNewTab
implementation-status: implemented
implemented-in-version: unreleased
---
# features/explore-personalizations-by-model-module-and-application Specification

## Purpose

Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.

## Requirements

### Requirement: Three panes
The Explore view SHALL show the models and modules in a left panel and the groups of Personalization Elements of the chosen one beside it, using the rest of the width. The left panel SHALL be collapsible and resizable.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><div class="scroll"><div class="panes"><div><b>Models and modules</b> «<div class="row sel"><span>Sales order</span><span>24</span></div><div class="row"><span>Customer</span><span>4</span></div><div class="row"><span>Invoice</span><span>0</span></div><div class="row"><span>Module: Sales</span><span>33</span></div><div class="row"><span>Whole application</span><span>8</span></div></div><div><b>Sales order</b> <span class="tag">revision history</span> <span class="tag">2 masked fields</span><p class="lane">Behaviour</p><details open><summary>Business rules (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Credit limit rule</a></td><td>Active</td></tr><tr><td><a href="#mockups">Require a delivery date</a></td><td>Active</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><details><summary>Exception definitions (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Orders late for shipping</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Actions (0) <button type="button" class="act add-btn">+ Add</button></summary><span class="el muted">None yet</span></details><details><summary>Mechanisms (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Late orders by carrier</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Webhooks (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Notify the warehouse</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Integration flows (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Load orders from the web shop</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><p class="lane">User Interface</p><details open><summary>Page configurations and templates (3) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Show page</a></td><td>own configuration</td></tr><tr><td><a href="#mockups">Edit page</a></td><td>template "Two columns"</td></tr><tr><td><a href="#mockups">List page</a></td><td>own configuration</td></tr><tr><td><a href="#mockups">Create page</a></td><td>default <button type="button" class="act add-btn">+ Configure</button></td></tr></table><div class="pager">1–4 of 4 · ‹ 1 › · 10 per page</div></div></details><details><summary>Dashboard cells (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Orders by status</a></td><td>Active</td></tr><tr><td><a href="#mockups">Open orders</a></td><td>Active</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><details><summary>Global search (1)</summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Number, customer name</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Saved views (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Open this week</a></td><td>Active</td></tr><tr><td><a href="#mockups">By region</a></td><td>Active</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><details><summary>Banners (1)</summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Orders waiting for approval</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Help pages (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">How to enter an order</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Portals showing it (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Customer portal</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Journey steps using it (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Order to cash</a></td><td>step 2, Confirm the order</td></tr><tr><td><a href="#mockups">Return handling</a></td><td>step 1, Find the order</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><p class="lane">Answers and data</p><details><summary>Answers (3) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Sales by month</a></td><td>Active</td></tr><tr><td><a href="#mockups">Top customers</a></td><td>Active</td></tr><tr><td><a href="#mockups">Orders without an invoice</a></td><td>Active</td></tr></table><div class="pager">1–3 of 3 · ‹ 1 › · 10 per page</div></div></details><p class="lane">Access</p><details><summary>Role access policies (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Sales clerk</a></td><td>no delete</td></tr><tr><td><a href="#mockups">Auditor</a></td><td>read only</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><details><summary>Access relations (0)</summary><span class="el muted">None yet</span></details></div></div></div></div>

#### Scenario: Choosing a model
- **WHEN** a user chooses a model in the left panel
- **THEN** the centre shows its groups with the number of elements of each

### Requirement: Groups by module group and type
For a chosen model, module or the whole application, the Explore view SHALL show each Personalization Element Type as a group with its count, under the module group of its package. A group SHALL open and fold, SHALL be folded each time the page loads, and SHALL load its list only when it is open.

#### Scenario: Choosing a model
- **WHEN** a user chooses a model
- **THEN** its element types are shown under their module groups, each with its count

#### Scenario: Folded group
- **WHEN** a group is folded
- **THEN** its number is shown and its list is not loaded

#### Scenario: Page loaded again
- **WHEN** a user opens a group and loads the page again
- **THEN** every group is folded

### Requirement: Standard table for each list
Each open group SHALL list its Personalization Elements with the standard table view type, with its search, column filters, sorting, paging and column choice.

#### Scenario: Large group
- **WHEN** a group has more Personalization Elements than one page
- **THEN** the table pages them and can be searched

### Requirement: Module scope
For a module, the Explore view SHALL show the Personalization Elements attached to the module itself, and then, under In its models, those of each of its models.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><div class="scroll"><div class="panes"><div><b>Models and modules</b> «<div class="row"><span>Sales order</span><span>24</span></div><div class="row"><span>Customer</span><span>4</span></div><div class="row"><span>Invoice</span><span>0</span></div><div class="row sel"><span>Module: Sales</span><span>33</span></div><div class="row"><span>Whole application</span><span>8</span></div></div><div><b>Module: Sales</b><p class="lane">Behaviour</p><details open><summary>User journeys of this module (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Order to cash</a></td><td>Active</td></tr><tr><td><a href="#mockups">Return handling</a></td><td>Active</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><details open><summary>API tools assigned to this module (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Module ↕</th></tr><tr><td><a href="#mockups">Get exchange rate</a></td><td>Active</td></tr><tr><td><a href="#mockups">Create ticket</a></td><td>Active</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><p class="lane">User Interface</p><details><summary>Portals showing its models (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Customer portal</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><p class="lane">Answers and data</p><details><summary>Named queries (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Revenue by region</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><p class="lane">Access</p><details><summary>Role access policies for the whole module (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Warehouse</a></td><td>no access</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><p class="lane">In its models</p><details><summary>Sales order (24)</summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Credit limit rule</a></td><td>Active</td></tr><tr><td><a href="#mockups">Orders late for shipping</a></td><td>Active</td></tr><tr><td><a href="#mockups">Show page</a></td><td>Active</td></tr></table><div class="pager">1–3 of 24 · ‹ 1 2 3 › · 10 per page</div></div></details><details><summary>Customer (4)</summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Tax number required</a></td><td>Active</td></tr><tr><td><a href="#mockups">Show page</a></td><td>Active</td></tr><tr><td><a href="#mockups">List page</a></td><td>Active</td></tr><tr><td><a href="#mockups">Customer portal</a></td><td>Active</td></tr></table><div class="pager">1–4 of 4 · ‹ 1 › · 10 per page</div></div></details><details><summary>Invoice (0)</summary><span class="el muted">None yet</span></details></div></div></div></div>

#### Scenario: Shared element
- **WHEN** a Personalization Element is attached to two models of the module
- **THEN** the total of the module counts it once

### Requirement: Whole application scope
For the whole application, the Explore view SHALL show the Personalization Elements attached to no model or module, such as page templates, and every API tool, assigned to a module or not, with its module as a column.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><div class="scroll"><div class="panes"><div><b>Models and modules</b> «<div class="row"><span>Sales order</span><span>24</span></div><div class="row"><span>Customer</span><span>4</span></div><div class="row"><span>Invoice</span><span>0</span></div><div class="row"><span>Module: Sales</span><span>33</span></div><div class="row sel"><span>Whole application</span><span>8</span></div></div><div><b>Whole application</b><p class="muted">Elements that belong to no single model or module.</p><p class="lane">Behaviour</p><details open><summary>Deterministic plans (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Analyze data</a></td><td>Active</td></tr><tr><td><a href="#mockups">Month-end review</a></td><td>Active</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><details open><summary>API tools (3) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Module ↕</th></tr><tr><td><a href="#mockups">Get exchange rate</a></td><td>Sales</td></tr><tr><td><a href="#mockups">Create ticket</a></td><td>Sales</td></tr><tr><td><a href="#mockups">Send message</a></td><td>not assigned</td></tr></table><div class="pager">1–3 of 3 · ‹ 1 › · 10 per page</div></div></details><p class="lane">User Interface</p><details open><summary>Page templates (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Two columns</a></td><td>used by 4 pages</td></tr><tr><td><a href="#mockups">Header and tabs</a></td><td>used by 1 page</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><p class="lane">Access</p><details><summary>Sign-in providers (1) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Company directory</a></td><td>Active</td></tr></table><div class="pager">1–1 of 1 · ‹ 1 › · 10 per page</div></div></details><details><summary>Tenant schemas (0)</summary><span class="el muted">None yet</span></details><p class="lane">Needs attention</p><details><summary>Element of a removed model or module (0)</summary><span class="el muted">None yet</span></details></div></div></div></div>

#### Scenario: Assigned API tool
- **WHEN** an API tool is assigned to a module
- **THEN** it is listed under the module and under the whole application, where the module column names the module

### Requirement: Protection badges
The Explore view SHALL show the code-set protection badges of a model next to its name.

#### Scenario: Model without protections
- **WHEN** no installed package declares a protection on a model
- **THEN** no badge is shown

### Requirement: Open and Edit in a new tab
Open and Edit of a Personalization Element, in its list and in the right panel, SHALL open the page in a new browser tab, so that the Personalization Console keeps the chosen model or module and its open groups.

#### Scenario: Open from a list
- **WHEN** a user presses Open on a Personalization Element
- **THEN** its page opens in a new tab and the Personalization Console stays as it was

### Requirement: Modules collapsed by default
The left panel SHALL show every module collapsed when the Personalization Console opens, except the module of a model the console was opened on.

#### Scenario: Opening the console
- **WHEN** a user opens the Personalization Console without choosing a model
- **THEN** the left panel lists the modules with none expanded

### Requirement: No empty state above the lists of the models
On a module, a group whose elements all belong to the models of the module SHALL show only the list "In its models", with no empty state above it.

#### Scenario: Elements only in the models
- **WHEN** a user opens, on a module, a group with elements of its models and none of its own
- **THEN** the group shows the list of the models and no empty state

### Requirement: Group cards in the color scheme
Each Personalization Element Type SHALL be shown as its own card, with its header band, title, border and shadow in the color scheme of the system configuration, in light and dark mode.

#### Scenario: Another color scheme
- **WHEN** the administrator changes the color scheme
- **THEN** the cards of the Personalization Element Types take its colors

### Requirement: Models named as in the application
The lists SHALL name each model by the name the application shows for it, and clicking a row SHALL open its Personalization Element in a new tab.

#### Scenario: Clicking a row
- **WHEN** a user clicks a row that has a page
- **THEN** the page opens in a new tab

### Requirement: One entry per module name
Modules that share a folder name SHALL be shown as one entry with all their models, and the console SHALL show its texts in the language of the screen.

#### Scenario: Two packages, one name
- **WHEN** two installed packages have a module of the same folder name
- **THEN** the left panel lists it once
