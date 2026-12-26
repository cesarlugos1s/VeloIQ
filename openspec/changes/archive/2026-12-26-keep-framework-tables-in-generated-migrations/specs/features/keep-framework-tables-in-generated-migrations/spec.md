---
name: keep-framework-tables-in-generated-migrations
type: features
capability: database-migrations
stories:
- developer-migrates-an-older-application
data-not-applicable: It edits a migration file and reads no application data.
---
## Purpose

Keep a generated migration from dropping the framework's tables.

## ADDED Requirements

### Requirement: No drop of framework tables
`veloiq db migrate` SHALL remove the drops of `veloiq_*` tables from the migration it generates, name the tables and say that
`alembic/env.py` does not import their models. It SHALL leave the drops of other tables.

#### Scenario: Missing import
- **WHEN** `alembic/env.py` does not import the shared connection registry
- **THEN** the generated migration does not drop its tables and the command lists them
