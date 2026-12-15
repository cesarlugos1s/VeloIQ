---
name: developer-edits-specification-from-site-page
type: story
epic: edit-specifications-from-the-site
change: edit-specifications-from-documentation-site
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a developer, I want an Edit button on each specification page that opens the specification in my code editor, so that I can find and change a requirement where I read it.

## Acceptance criteria

- Given a page of an element of a pending change, when I press Edit, then my code editor opens its `spec.md` at its first requirement.
- Given a page of an applied element, when I press Edit, then the commands that start a change that modifies it are copied, with a note that applied specifications change only through a change.
- Given the `editor_link_template` setting, then the button opens that editor.
- Given no setting, then the button opens the first known editor found on the machine, or the file itself when none is installed.
- Given a site built at a git tag, then pages have no Edit button, because their files are not in the working folder.

## Specification elements this story changes

- features/open-specification-in-editor-from-site-page
- features/configure-specification-editor-link
