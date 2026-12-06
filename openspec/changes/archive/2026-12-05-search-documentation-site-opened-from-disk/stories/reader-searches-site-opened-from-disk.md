---
name: reader-searches-site-opened-from-disk
type: story
epic: find-specifications-without-web-server
change: search-documentation-site-opened-from-disk
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want to search the documentation site I opened from disk, so that I find a requirement quickly.

## Acceptance criteria

- Given the built site opened from disk without internet access, when I search a word of a requirement, then I get a link to its page.
- Given the site served by a web server, then search works as before.

## Specification elements this story changes

- capabilities/read-specifications-on-documentation-site
- features/search-documentation-site-from-disk
