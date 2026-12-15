---
name: developer-opens-site-after-build
type: story
epic: edit-specifications-from-the-site
change: edit-specifications-from-documentation-site
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a developer, I want the documentation site to open in my browser when it is built, so that I see the result without looking for the file.

## Acceptance criteria

- Given `veloiq docs site build`, when it succeeds, then the site's home page opens in the browser.
- Given `--no-open`, then the site is built and nothing opens.
- Given the build failed or MkDocs is not installed, then nothing opens.
- Given the build is started from the project explorer or VeloIQ Studio, then the site opens the same way and the command ends.

## Specification elements this story changes

- features/open-documentation-site-after-build
