---
name: keep-framework-tables-in-generated-migrations
type: feature
capability: database-migrations
data-not-applicable: It edits a migration file and reads no application data.
created: '2026-12-26'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - keep-framework-tables-in-generated-migrations
  epics:
  - developers-upgrade-without-losing-data
  stories:
  - developer-migrates-an-older-application
implemented-by:
  functions:
  - backend/veloiq_framework/cli/protect_framework_tables_in_migrations.py::remove_framework_table_drops
implementation-status: implemented
implemented-in-version: unreleased
---
# features/keep-framework-tables-in-generated-migrations Specification

## Purpose

Keep a generated migration from dropping the framework's tables.

## Requirements

### Requirement: No drop of framework tables
`veloiq db migrate` SHALL remove the drops of `veloiq_*` tables from the migration it generates, name the tables and say that
`alembic/env.py` does not import their models. It SHALL leave the drops of other tables.

#### Scenario: Missing import
- **WHEN** `alembic/env.py` does not import the shared connection registry
- **THEN** the generated migration does not drop its tables and the command lists them
