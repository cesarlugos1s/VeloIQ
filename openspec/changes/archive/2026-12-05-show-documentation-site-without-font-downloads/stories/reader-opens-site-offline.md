---
name: reader-opens-site-offline
type: story
epic: document-software-without-internet
change: show-documentation-site-without-font-downloads
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader, I want to read the documentation site with no internet access, so that it looks and works the same anywhere.

## Acceptance criteria

- Given the built site, when I open any page, then no request is made to the network.

## Specification elements this story changes

- features/use-no-downloaded-fonts-on-documentation-site
