---
name: database-migrations
type: capabilities
stories:
- developer-migrates-an-older-application
---
## Purpose

Change the database of an application as its models change, without losing data.

## ADDED Requirements

### Requirement: Data survives a generated migration
The migration command SHALL NOT write a migration that removes framework data without saying so.

#### Scenario: Older application
- **WHEN** a developer generates a migration in an application whose environment file is out of date
- **THEN** the framework's tables stay and the developer is told what to fix
