---
name: database-migrations
type: capability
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
implementation-status: implemented
implemented-in-version: unreleased
---
# capabilities/database_migrations/database-migrations Specification

## Purpose

Change the database of an application as its models change, without losing data.

## Requirements

### Requirement: Data survives a generated migration
The migration command SHALL NOT write a migration that removes framework data without saying so.

#### Scenario: Older application
- **WHEN** a developer generates a migration in an application whose environment file is out of date
- **THEN** the framework's tables stay and the developer is told what to fix
