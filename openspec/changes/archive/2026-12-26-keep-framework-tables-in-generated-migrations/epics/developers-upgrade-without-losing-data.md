---
name: developers-upgrade-without-losing-data
type: epic
change: keep-framework-tables-in-generated-migrations
created: '2026-12-26'
---
## Goal

Upgrading an application never removes framework data by accident.

## Business value

An upgrade of the framework does not cost an application its configuration.

## User stories

- developer-migrates-an-older-application

## Out of scope

Tables of the application itself, and changing an application's `env.py`.
