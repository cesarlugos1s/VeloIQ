---
name: open-the-console-from-a-record-page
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
  - user-opens-the-console-from-a-record
implemented-by:
  components:
  - packages/ui/src/components/DynamicResource/hooks/useShowActionsPreferences.tsx::navigate
implementation-status: implemented
implemented-in-version: unreleased
---
# features/open-the-console-from-a-record-page Specification

## Purpose

Reach the Personalization Console from the page where a user is working.

## Requirements

### Requirement: Link in Explore
The Explore dialog of a record page SHALL offer a link that opens the Personalization Console on the model of that record.

UI sample with example data; the text above decides:

<div class="pc-mock"><style>.pc-mock{--line:var(--md-default-fg-color--lighter);--soft:var(--md-default-fg-color--lightest);--accent:var(--md-typeset-a-color);margin:8px 0;font-size:.68rem;line-height:1.45}.pc-mock p{margin:4px 0}.pc-mock .scroll{overflow-x:auto}.pc-mock .muted{opacity:.7}.pc-mock .lane{font-weight:700;font-size:.75rem;margin-top:10px}.pc-mock .panes{display:grid;grid-template-columns:170px 1fr 180px;gap:8px;min-width:640px}.pc-mock .panes>div{border:1px solid var(--line);border-radius:6px;padding:8px}.pc-mock .panes>div:first-child,.pc-mock .panes>div:nth-child(2){resize:horizontal;overflow:auto}.pc-mock .row{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--soft);padding:3px 0}.pc-mock .sel{background:var(--soft);font-weight:700}.md-typeset .pc-mock details{border:0;box-shadow:none;margin:0;padding:0;background:transparent;font-size:inherit}.md-typeset .pc-mock summary{background:transparent;border:0;border-bottom:1px solid var(--soft);border-radius:0;margin:0;padding:3px 0 3px 14px;min-height:0;font-weight:400;cursor:pointer}.md-typeset .pc-mock summary::before{display:none}.md-typeset .pc-mock summary::after{left:0;right:auto;top:4px;width:12px;height:12px}.md-typeset .pc-mock details[open]>summary{font-weight:700}.pc-mock .act{font:600 .62rem sans-serif;color:var(--accent);background:transparent;border:1px solid var(--accent);border-radius:4px;padding:1px 8px;cursor:pointer}.pc-mock summary .add-btn{float:right;margin-left:8px}.pc-mock .acts{display:flex;flex-wrap:wrap;gap:4px}.pc-mock .tag{display:inline-block;border:1px solid var(--line);border-radius:4px;padding:0 5px;font-weight:700}.pc-mock .std{margin:4px 0 8px}.pc-mock .std .bar{display:flex;gap:6px;margin-bottom:4px}.pc-mock .box-input,.pc-mock .btn{border:1px solid var(--line);border-radius:4px;padding:1px 8px;opacity:.7}.pc-mock .box-input{flex:1}.md-typeset .pc-mock table:not([class]),.md-typeset .pc-mock table.matrix{display:table;width:100%;border-collapse:collapse;font-size:inherit;box-shadow:none;border:1px solid var(--line)}.md-typeset .pc-mock th,.md-typeset .pc-mock td{border:1px solid var(--soft);padding:2px 8px;min-width:0;vertical-align:middle}.md-typeset .pc-mock .matrix th,.md-typeset .pc-mock .matrix td.num{text-align:center}.pc-mock .matrix td.num a{display:block;font-weight:700}.pc-mock .pager{text-align:right;opacity:.7;padding:3px 0}.pc-mock .el{display:block;padding:2px 0 2px 18px}.pc-mock .map{display:grid;grid-template-columns:1fr 40px 150px 40px 1fr;align-items:center;min-width:560px}.pc-mock .map .n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.md-typeset .pc-mock .map details.n{border:1px solid var(--line);border-radius:6px;padding:4px 8px;margin:4px 0}.pc-mock .map .l{border-top:2px solid var(--line)}.pc-mock .map .c{border:2px solid var(--accent);border-radius:8px;padding:14px;text-align:center;font-weight:700}</style><p><b>Sales order SO-1041</b> · record page <span style="float:right"><button type="button" class="act">Metadata</button> <button type="button" class="act" title="Explore">⛓ Explore</button></span></p><div style="border:1px solid var(--line);border-radius:8px;padding:8px;margin:12px auto;max-width:460px"><p><b>Explore</b> <span style="float:right">✕</span></p><p class="acts"><button type="button" class="act">Personalizations of Sales order →</button></p><details open><summary>Sales order SO-1041</summary><span class="el">Customer: Northwind</span><span class="el">Order lines (3)</span><span class="el">Invoices (1)</span></details></div></div>

#### Scenario: Link from a record
- **WHEN** a user opens Explore on a record page and follows the link
- **THEN** the Personalization Console opens on that model
