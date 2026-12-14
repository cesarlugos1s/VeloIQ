---
name: author-applies-a-change-as-unreleased
type: story
epic: authors-trace-each-change-from-proposal-to-release
change: trace-specification-changes-from-proposal-to-release
created: '2026-12-13'
design:
- high-level-design
---
## User story

As an author of a specification change, I want the applied change to be stamped `unreleased` unless I name a Product Version, so that work that is not released never appears under a released Product Version.

## Acceptance criteria

- Given a repository whose latest git tag is already released, when I apply a change without `--product-version`, then its front matter and its `openspec/CHANGELOG.md` entry say `unreleased`.
- Given I apply a change with `--product-version 1.4.0`, then they say `1.4.0`.

## Specification elements this story changes

- capabilities/trace-specification-changes-by-release
- features/stamp-applied-changes-as-unreleased
