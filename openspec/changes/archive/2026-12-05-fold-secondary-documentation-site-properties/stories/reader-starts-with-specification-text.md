---
name: reader-starts-with-specification-text
type: story
epic: reach-specification-text-sooner
change: fold-secondary-documentation-site-properties
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want the secondary properties folded away, so that I reach the specification text at once.

## Acceptance criteria

- Given an element page, when I open it, then only the guiding properties are shown.
- Given folded properties, when I expand them, then all of them are there with their links.

## Specification elements this story changes

- capabilities/read-specifications-on-documentation-site
- features/fold-secondary-element-properties
