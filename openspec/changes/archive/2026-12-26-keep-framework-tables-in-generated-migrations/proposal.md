## Why

An application whose `alembic/env.py` predates a framework model gets a migration that drops that model's table, with its data, when an
administrator runs `veloiq db migrate`. It emptied the shared connection registry of a test application.

## What Changes

- `veloiq db migrate` takes drops of `veloiq_*` tables out of the migration it writes, names them and says which file to fix.
- The application's own tables, and drops a developer writes by hand, are not touched.

## Capabilities

### New Capabilities

- `capabilities/database-migrations`: changing the database of an application without losing data.
- `features/keep-framework-tables-in-generated-migrations`: no drop of framework tables in a generated migration.

## Impact

The `veloiq db migrate` command. Approved on 2026-12-26.
