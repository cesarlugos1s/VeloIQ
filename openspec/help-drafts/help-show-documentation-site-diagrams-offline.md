---
page_keys: []
source-element: features/show-documentation-site-diagrams-offline
status: draft
screenshots: []
---
# Show documentation site diagrams offline

Draw the diagrams of the documentation site without internet access.

## Bundled diagram library

A built site that has a diagram SHALL include the diagram library, at a fixed version and with its licence, and SHALL load nothing from the network to draw it. A site without diagrams SHALL NOT include the library.

**Offline diagram**

- **WHEN** a page with a diagram is opened from disk without internet access
- **THEN** the diagram is drawn

**Search on a page with a diagram**

- **WHEN** the reader searches from that page
- **THEN** the results are listed

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
