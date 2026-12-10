---
page_keys: []
source-element: features/keep-history-when-requirements-are-removed
status: draft
screenshots: []
---
# Keep history when requirements are removed

Apply the removal of some requirements of an element without treating the element as removed.

## Removing some requirements keeps the element

Applying a change that removes some, but not all, requirements of an element SHALL keep the element's creation date, creation version, earlier changes, epics and user stories, and SHALL add the applied change to them.

**One of two requirements removed**

- **WHEN** a change that removes one of an element's two requirements is applied
- **THEN** the element keeps its creation date and names both the earlier change and this one

## Report a trimmed element as modified

The changelog and the result of applying SHALL list an element that keeps requirements after a removal as modified, never as added or removed.

**Changelog**

- **WHEN** a change that only removes some requirements of an element is applied
- **THEN** the changelog lists the element as modified

## Retire an element only when nothing remains

The documentation workflow SHALL treat an element as removed only when the change removes every requirement it has, and adds, modifies and renames none.

**Every requirement removed**

- **WHEN** a change removes all requirements of an element
- **THEN** the element is retired and listed as removed

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
