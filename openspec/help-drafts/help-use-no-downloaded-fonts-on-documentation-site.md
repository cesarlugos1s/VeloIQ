---
page_keys: []
source-element: features/use-no-downloaded-fonts-on-documentation-site
status: draft
screenshots: []
---
# Use no downloaded fonts on documentation site

The documentation site loads nothing from the network, including fonts.

## No network request from any page

Opening a page of the documentation site, searching it and drawing its diagrams SHALL make no network request. The site SHALL use the fonts of the reader's system.

**Closed network**

- **WHEN** a reader opens a page with no internet access
- **THEN** the page is complete and nothing is requested

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
