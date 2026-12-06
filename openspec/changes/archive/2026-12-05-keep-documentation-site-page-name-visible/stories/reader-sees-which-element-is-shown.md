---
name: reader-sees-which-element-is-shown
type: story
epic: know-which-specification-is-being-read
change: keep-documentation-site-page-name-visible
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want the name of what I am reading to stay at the top of the page, so that I know it however far I scroll.

## Acceptance criteria

- Given the page of an element, when I open it and scroll, then its type and name stay visible under the site header.
- Given a page of a change, then the change name and the page title stay visible.
- Given a link of the table of contents, when I follow it, then the heading is not hidden behind the name bar.

## Specification elements this story changes

- capabilities/read-specifications-on-documentation-site
- features/keep-element-name-visible-while-reading
