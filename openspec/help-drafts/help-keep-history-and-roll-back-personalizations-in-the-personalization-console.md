---
page_keys: []
source-element: features/keep-history-and-roll-back-personalizations-in-the-personalization-console
status: draft
screenshots: []
---
# History and restore

Every time a personalization is created, changed or deleted, the application keeps a revision: what it was, who changed it, when,
and whether a language model drafted it. No secret is kept. Only administrators see the history.

## Restore an earlier version

1. In the Personalization Console, press **History** on an element. For a deleted element, open **Changed and deleted elements**.
2. Open a revision to compare it with the element as it is now.
3. Press **Restore** and confirm. The restore is itself a new revision, so it can be undone too.

A restore is refused when the revision names a field the application no longer has; the message names the field.

## What is kept

The latest 50 revisions of each element; an administrator changes the number in System Configuration. The first change of an
element also keeps what it was before. Changes made by editing files or the database outside the application are not recorded.

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
