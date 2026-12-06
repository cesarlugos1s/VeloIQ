---
page_keys: []
source-element: features/collapse-documentation-site-side-panels
status: draft
screenshots: []
---
# Collapse documentation site side panels

Let a reader collapse and expand the left menu and the right table of contents of the documentation site.

## Collapse and expand each side panel

Each page of the documentation site SHALL let the reader collapse the left menu and the right table of contents independently. A collapsed side panel SHALL be a narrow column with an expand arrow and the panel's name written vertically. The name SHALL be the one the theme gives that panel in the site's language. Both controls SHALL be usable with the keyboard. A page without a table of contents SHALL show no control or narrow column for it.

**Collapse the left menu**

- **WHEN** the reader collapses the left menu
- **THEN** a narrow column with an expand arrow and the panel's name replaces it, and the table of contents does not change

**Expand again**

- **WHEN** the reader activates the narrow column of a collapsed side panel
- **THEN** the side panel is shown again

**Page without headings**

- **WHEN** a page has no table of contents
- **THEN** no control or narrow column is shown on the right

## Remember the state of each side panel

The documentation site SHALL keep the state of each side panel in the browser, under its own storage key, and apply it to every page. A side panel with no stored state SHALL be expanded. When the browser does not allow storage, the controls SHALL still work on the current page.

**Next page**

- **WHEN** the reader collapses the table of contents and opens another page
- **THEN** the table of contents of that page is collapsed

## Text uses the freed width

The middle content SHALL take the width a collapsed side panel frees. The documentation site SHALL NOT cap the page width, so the content can use the full window.

**Both collapsed**

- **WHEN** both side panels are collapsed on a wide window
- **THEN** the content spans the window apart from the two narrow columns and the page margins

## Keep the narrow window behaviour

Where the window is too narrow for the theme to show a side panel beside the content, the documentation site SHALL show no collapse control for it, and the theme's drawer SHALL behave as before, whatever state is stored. Printed pages SHALL show no control or narrow column.

**Collapsed menu on a narrow window**

- **WHEN** the left menu is stored as collapsed and the window is narrow
- **THEN** the theme's drawer opens and shows the menu

## No network access for the side panel controls

The script and the style of the side panel controls SHALL be part of the built site and SHALL load nothing from the network.

**Offline reading**

- **WHEN** the built site is opened without internet access
- **THEN** the side panels collapse and expand

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
