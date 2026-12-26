---
name: show-personalization-coverage-in-a-crosstab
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
  - administrator-finds-coverage-gaps
implemented-by:
  components:
  - packages/ui/src/pages/personalization/PersonalizationCoverageView.tsx::PersonalizationCoverageView
  - packages/ui/src/pages/personalization/PersonalizationCoverageView.tsx::renderEmptyCell
  - packages/ui/src/pages/personalization/PersonalizationCoverageView.tsx::shownRows
implementation-status: implemented
implemented-in-version: unreleased
---
# features/show-personalization-coverage-in-a-crosstab Specification

## Purpose

Show on one screen which models have which Personalization Element Types, and what is missing.

## Requirements

### Requirement: Coverage crosstab
The Coverage view SHALL show the coverage rows with the standard crosstab view type: models in rows, Personalization Element Types in columns grouped by lane, and the number of Personalization Elements in each cell, including zero.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr 180px;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><div class="scroll"><table class="matrix"><tr><th>Model</th><th>Business rules</th><th>Exception definitions</th><th>Actions</th><th>Page configurations</th><th>Dashboard cells</th><th>Portals</th><th>Journey steps</th><th>Total shown</th></tr><tr><th colspan="9">Module: Sales</th></tr><tr><td><a href="#mockups">Sales order</a></td><td class="num"><a href="#mockups">2</a></td><td class="num"><a href="#mockups">1</a></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num"><a href="#mockups">3</a></td><td class="num"><a href="#mockups">2</a></td><td class="num"><a href="#mockups">1</a></td><td class="num"><a href="#mockups">2</a></td><td class="num"><b>11</b></td></tr><tr><td><a href="#mockups">Customer</a></td><td class="num"><a href="#mockups">1</a></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num"><a href="#mockups">2</a></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num"><a href="#mockups">1</a></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num"><b>4</b></td></tr><tr><td><a href="#mockups">Invoice</a></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num empty"><button type="button" class="act" title="Add the first one">+</button></td><td class="num"><b>0</b></td></tr><tr><th colspan="9">Module: Stock (folded)</th></tr></table></div></div>

#### Scenario: New extension installed
- **WHEN** an extension package adds a Personalization Element Type
- **THEN** it appears as a column with no change to the view

### Requirement: Coverage filters
The Coverage view SHALL filter by module and by lane.

#### Scenario: One lane
- **WHEN** a user filters by the User Interface lane
- **THEN** only the columns of that lane are shown

### Requirement: From a cell to the elements
Activating a cell with a number SHALL open the Explore view of that model with the group of that Personalization Element Type open.

#### Scenario: Cell with two elements
- **WHEN** a user activates a cell with the number two
- **THEN** the two elements are listed

### Requirement: Adding from an empty cell
An empty cell SHALL offer an administrator a button, named for what it creates, when the Personalization Element Type has a creation address for that model.

#### Scenario: User without the Admin role
- **WHEN** a user who does not have the Admin role views an empty cell
- **THEN** it shows zero and no button
