---
page_keys: []
source-element: features/search-documentation-site-from-disk
status: draft
screenshots: []
---
# Search documentation site from disk

The search box works when the site is opened from disk, with no internet access.

## Search from disk

The documentation site SHALL offer search both when served by a web server and when opened from its files.

**Opened from disk**

- **WHEN** the reader types a word of a requirement in a site opened from disk
- **THEN** the pages with that word are listed

## No network access for search

Search SHALL load nothing from the network. Every script it needs SHALL be part of the built site, with its licence.

**Offline**

- **WHEN** the site is opened without internet access
- **THEN** search works

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
