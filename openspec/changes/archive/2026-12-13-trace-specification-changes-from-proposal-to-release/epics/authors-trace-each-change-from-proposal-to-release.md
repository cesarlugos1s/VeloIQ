---
name: authors-trace-each-change-from-proposal-to-release
type: epic
change: trace-specification-changes-from-proposal-to-release
created: '2026-12-13'
---
## Goal

Let an author, a reader and a code assistant tell, for every specification change in the VeloIQ framework, the extension packages and the host applications, whether it is proposed, applied or released, and in which Product Version.

## Business value

Specifications are the source of truth, so a change that is recorded under the wrong Product Version, or that cannot be seen as pending, breaks the traceability from requirement to release.

## User stories

- author-applies-a-change-as-unreleased
- author-finds-where-each-change-is-tracked
- host-application-author-receives-the-specification-workflow
- reader-sees-pending-changes-in-the-status-summary

## Out of scope

A command that renames the `unreleased` heading of `openspec/CHANGELOG.md` to a Product Version when the product is tagged; the Product Version of an implemented requirement, which `veloiq docs spec index-code` already derives from the git tags.
