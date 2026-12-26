---
name: drill-down-and-act-on-crosstab-cells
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
  - analyst-acts-on-crosstab-cells
implemented-by:
  components:
  - packages/ui/src/components/DynamicResource/analysis/CrosstabTable.tsx::activation
  - packages/ui/src/components/DynamicResource/analysis/CrosstabTable.tsx::emptyCellAction
implementation-status: implemented
implemented-in-version: unreleased
---
# features/drill-down-and-act-on-crosstab-cells Specification

## Purpose

Let any page that uses the standard crosstab view type react to its cells.

## Requirements

### Requirement: Cell activation
The crosstab view type SHALL let the page that shows it receive the activation of a cell, by mouse or keyboard, with the row value and the column value of that cell.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr 180px;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><p><b>Sales by region and quarter</b> · crosstab view type</p><div class="scroll"><table class="matrix"><tr><th>Region</th><th>Q1</th><th>Q2</th><th>Q3</th></tr><tr><td>North</td><td class="num"><a href="#mockups">120</a></td><td class="num" style="outline:2px solid var(--accent);outline-offset:-3px"><a href="#mockups">95</a></td><td class="num"><a href="#mockups">140</a></td></tr><tr><td>South</td><td class="num"><a href="#mockups">80</a></td><td class="num">0 <button type="button" class="act" title="Add sale: South, Q2">+</button></td><td class="num"><a href="#mockups">60</a></td></tr></table></div><p class="muted">The focused cell (North, Q2) was activated with a click or the Enter key. The page received both values and, in this example, lists what the cell counts:</p><div class="std"><table><tr><th>Sale</th><th>Region</th><th>Quarter</th><th>Amount</th></tr><tr><td>SO-1041</td><td>North</td><td>Q2</td><td>55</td></tr><tr><td>SO-1077</td><td>North</td><td>Q2</td><td>40</td></tr></table></div><p class="muted">The <b>+</b> in the empty cell is the button the page supplies. A crosstab whose page supplies neither shows plain numbers, as today.</p></div>

#### Scenario: Activating a cell
- **WHEN** a user activates a cell of a crosstab whose page asks for it
- **THEN** the page receives the two values

### Requirement: Empty cell action
The crosstab view type SHALL let the page supply a button for a cell whose value is zero or missing.

#### Scenario: No button supplied
- **WHEN** the page supplies no button
- **THEN** the empty cell looks as before

### Requirement: Unchanged by default
A crosstab whose page asks for neither SHALL look and behave as before, and an editable crosstab SHALL keep its cell editing.

#### Scenario: Existing list page
- **WHEN** a user opens a model list with the crosstab view type
- **THEN** nothing has changed
