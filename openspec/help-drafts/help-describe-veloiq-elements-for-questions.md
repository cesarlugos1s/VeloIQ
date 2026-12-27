---
page_keys: []
source-element: features/describe-veloiq-elements-for-questions
status: draft
screenshots: []
---
# Describe veloiq elements for questions

Say what VeloIQ's own elements do, so that a question in the Personalization Console can be answered.

## Details of dashboard cells and saved views

VeloIQ SHALL give as details of a dashboard cell and of a saved view the resource, the view type and the columns, filters, sorting, grouping and chart settings it keeps.

**Filtered view**

- **WHEN** a saved view filters by status
- **THEN** its details hold that filter

## Details of named queries

VeloIQ SHALL give as details of a named query its label, its description, its model and the fields, filters and ordering it is defined with, and no row it returns.

**Declared query**

- **WHEN** a named query keeps only open orders
- **THEN** its details hold that condition

## Details of role access policies

VeloIQ SHALL give as details of a role access policy entry the role, whether it is an allowlist or a blocklist, the model or module and what it allows or blocks, and no user.

**Blocklist**

- **WHEN** a role is blocked from a model
- **THEN** its details say the role is blocked and for which operations

## Only for who may read

The details SHALL be given only for elements the user may read, and SHALL hold no credential and no row of data.

**Administrator only**

- **WHEN** a user who is not an administrator asks about access
- **THEN** no role access policy detail is sent

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
