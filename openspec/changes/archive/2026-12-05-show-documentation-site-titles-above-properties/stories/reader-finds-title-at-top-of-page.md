---
name: reader-finds-title-at-top-of-page
type: story
epic: read-pages-with-one-layout
change: show-documentation-site-titles-above-properties
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want every page to start with its title, so that I know what the properties table describes.

## Acceptance criteria

- Given the page of any specification element, when I open it, then its title is above the properties table.
- Given a page of a change, then its title stays above the properties table.

## Specification elements this story changes

- capabilities/read-specifications-on-documentation-site
- features/show-element-title-above-properties-table
