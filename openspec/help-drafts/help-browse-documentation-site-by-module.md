---
page_keys: []
source-element: features/browse-documentation-site-by-module
status: draft
screenshots: []
---
# Browse documentation site by module

Browse the documentation site module first.

## Module first menu

When a specification has modules, the menu SHALL list each module with its elements and the changes that name only that module, followed by the elements without a module under the sections used today. A change that names several modules SHALL be listed once, in a Multi-module Changes section, and each of its modules SHALL have one linked table of such changes with their modules and state. A change that names no module SHALL be listed under Changes. A change page SHALL show its modules. Pending items SHALL stay marked as pending.

**Change of two modules**

- **WHEN** a reader opens the site of a specification with a change of two modules
- **THEN** the change is listed once under Multi-module Changes and both modules link to it from their table

## Module on pages and tables

An element page SHALL show its module in the properties table and name bar. The home page SHALL count elements by module, and every traceability table SHALL have a module column with its filter, left blank for an element without a module.

**Filter by module**

- **WHEN** a reader filters the status page by a module
- **THEN** only that module's elements are listed

## Unchanged without modules

A specification with no module SHALL have the same menu and pages as before.

**Existing project**

- **WHEN** a project has not assigned any module
- **THEN** its site is unchanged

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
