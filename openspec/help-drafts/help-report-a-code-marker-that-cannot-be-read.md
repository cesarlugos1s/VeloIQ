---
page_keys: []
source-element: features/report-a-code-marker-that-cannot-be-read
status: draft
screenshots: []
---
# Report a code marker that cannot be read

Tell the developer about a code marker that the implementation status does not count.

## Report a code marker that is attached to nothing

The system SHALL report each code marker that it cannot attach to code, with the source file, the line number and the text of the code marker, in the output of `veloiq docs spec index-code` and of `veloiq docs spec check`.

**Code marker at the end of a file**

- **WHEN** a code marker is the last line of a source file
- **THEN** `veloiq docs spec index-code` reports the source file and the line number

**Check fails**

- **WHEN** a source file holds a code marker that is attached to nothing
- **THEN** `veloiq docs spec check` lists it as a problem

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
