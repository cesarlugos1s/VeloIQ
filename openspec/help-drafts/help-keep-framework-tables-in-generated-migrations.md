---
page_keys: []
source-element: features/keep-framework-tables-in-generated-migrations
status: draft
screenshots: []
---
# Upgrading without losing data

`veloiq db migrate` never writes a migration that drops a `veloiq_*` table without telling you. It takes such drops out and names
the tables: your `backend/alembic/env.py` does not import their models.

## When you see the warning

1. Add the missing imports to `backend/alembic/env.py`, as in `veloiq_framework/alembic_scaffold/env.py`.
2. Read the migration.
3. Run `veloiq db upgrade`.

To remove one of these tables on purpose, write its `drop_table` in the migration yourself. Your own tables are not protected:
always read a migration before upgrading.

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
