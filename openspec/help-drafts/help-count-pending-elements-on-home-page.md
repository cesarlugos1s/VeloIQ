---
page_keys: []
source-element: features/count-pending-elements-on-home-page
status: draft
screenshots: []
---
# Count pending elements on home page

The home page also counts the new elements of pending changes, in their own column.

## Pending count by element type

When a pending change adds elements, the home page table SHALL have a Pending column with the number of new pending elements of each type, and a row for a type that has only pending ones, with 0 applied elements. Pending elements SHALL NOT be counted as elements or in the implementation numbers. Without new pending elements the table SHALL be as before.

**Only pending elements**

- **WHEN** a project has no applied element and a pending change that adds two business rules
- **THEN** the business rules row shows 0 elements and 2 pending

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
