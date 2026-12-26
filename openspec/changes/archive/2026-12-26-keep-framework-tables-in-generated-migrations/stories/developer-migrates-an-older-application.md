---
name: developer-migrates-an-older-application
type: story
epic: developers-upgrade-without-losing-data
change: keep-framework-tables-in-generated-migrations
created: '2026-12-26'
design:
- high-level-design
---
## User story

As a developer, I want the migration of an older application to keep the framework's tables, so that upgrading loses no data.

## Acceptance criteria

- Given an `env.py` without a framework model, when a migration is generated, then it does not drop that model's tables and says why.

## Specification elements this story changes

- capabilities/database-migrations
- features/keep-framework-tables-in-generated-migrations
