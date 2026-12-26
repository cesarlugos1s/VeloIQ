---
name: add-personalizations-from-the-console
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
  - administrator-adds-a-personalization
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/build_personalization_scope.py::build_personalization_scope
  components:
  - packages/ui/src/pages/personalization/PersonalizationElementGroups.tsx::PersonalizationElementGroups
  - packages/ui/src/pages/personalization/PersonalizationElementGroups.tsx::rowActions
implementation-status: implemented
implemented-in-version: unreleased
---
# features/add-personalizations-from-the-console Specification

## Purpose

Let an administrator start a new Personalization Element from where it is missing, using the configuration page that already creates it.

## Requirements

### Requirement: Add button on each group
The system SHALL show an add button at the right of each group header whose Personalization Element Type has a creation address, visible while the group is folded. Pressing it SHALL NOT open or fold the group, and the open table SHALL NOT show a second create button.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr 180px;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><details><summary>Business rules (2) <button type="button" class="act add-btn">+ Add</button></summary><div class="std"><div class="bar"><span class="box-input">Search…</span><span class="btn">Filters</span><span class="btn">Columns</span></div><table><tr><th>Name ↕</th><th>Status ↕</th></tr><tr><td><a href="#mockups">Credit limit rule</a></td><td>Active</td></tr><tr><td><a href="#mockups">Require a delivery date</a></td><td>Active</td></tr></table><div class="pager">1–2 of 2 · ‹ 1 › · 10 per page</div></div></details><details><summary>Actions (0) <button type="button" class="act add-btn">+ Add</button></summary><span class="el muted">None yet</span></details></div>

#### Scenario: Empty group
- **WHEN** an administrator presses the add button of a folded group with no Personalization Element
- **THEN** the configuration page of that type opens

### Requirement: Preselected model or module
The system SHALL open the creation page with the chosen model or module in its address, so that a page that supports it starts with that model or module selected.

#### Scenario: Adding for a model
- **WHEN** an administrator adds a role access policy, a banner or another element from a model
- **THEN** the address of the opened page names that model

### Requirement: Open and Edit
Each listed Personalization Element SHALL have row actions that open and edit it in its own configuration page.

#### Scenario: Opening an element
- **WHEN** a user chooses Open on a Personalization Element
- **THEN** its own page opens
