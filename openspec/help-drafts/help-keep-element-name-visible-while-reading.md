---
page_keys: []
source-element: features/keep-element-name-visible-while-reading
status: draft
screenshots: []
---
# Keep element name visible while reading

Keep the name of the specification element or change page being read visible on the documentation site.

## Name bar on element pages

Each page of a specification element, of every element type, SHALL show a name bar with the element type and the element name, such as `features › accept-declared-existing-names-in-entity-definitions`. The texts SHALL come from the specification's folder names.

**Feature page**

- **WHEN** a reader opens the page of a feature
- **THEN** the name bar shows its type and name above the properties table

## Name bar on change pages

Each page of a change SHALL show a name bar with the change name and the page title, for the proposal, epics, user stories, high-level design, low-level designs and tasks. A pending change SHALL be marked in the name bar as it is in the menu.

**Design page**

- **WHEN** a reader opens the high-level design of a change
- **THEN** the name bar shows the change name followed by the page title

## Name bar stays visible

The name bar SHALL stay directly under the site header while the page scrolls, at every window width, without covering a heading reached through a link. A name too long for one line SHALL wrap. Pages that are neither of an element nor of a change SHALL have no name bar.

**Following the table of contents**

- **WHEN** a reader follows a link of the table of contents
- **THEN** the heading is shown below the name bar

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
