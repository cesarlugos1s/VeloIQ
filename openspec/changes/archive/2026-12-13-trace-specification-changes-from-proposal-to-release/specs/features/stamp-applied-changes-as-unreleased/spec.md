---
name: stamp-applied-changes-as-unreleased
type: features
capability: trace-specification-changes-by-release
stories:
- author-applies-a-change-as-unreleased
data-not-applicable: documentation tooling; no stored data
---
## Purpose

Applying a change stamps `unreleased` unless the author names a Product Version, so that the tool never picks a released Product Version by itself.

## ADDED Requirements

### Requirement: Stamp unreleased by default
`veloiq docs change apply` and `veloiq docs spec generate-data-model` SHALL stamp `unreleased` in the front matter and in `openspec/CHANGELOG.md` when `--product-version` is not given. They SHALL NOT read the git tags to choose the Product Version.

#### Scenario: Latest tag is already released
- **WHEN** an author applies a change without `--product-version` and the latest git tag is `v0.9.10`
- **THEN** the front matter and the changelog entry say `unreleased`

### Requirement: Stamp the named Product Version
The commands SHALL stamp the Product Version that the author names with `--product-version`.

#### Scenario: Named Product Version
- **WHEN** an author applies a change with `--product-version 1.4.0`
- **THEN** the front matter and the changelog entry say `1.4.0`
