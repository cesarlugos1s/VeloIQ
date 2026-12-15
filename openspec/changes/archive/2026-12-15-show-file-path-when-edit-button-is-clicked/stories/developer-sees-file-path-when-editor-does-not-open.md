---
name: developer-sees-file-path-when-editor-does-not-open
type: story
epic: never-leave-edit-button-silent
change: show-file-path-when-edit-button-is-clicked
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a developer, I want the Edit button to show and copy the file path when I press it, so that I can open the file myself if my editor does not open.

## Acceptance criteria

- Given an Edit button on a pending page, when I press it, then the path of the file is copied and shown in a note.
- Given WSL, then the note also shows the Windows network path.
- Given the site opened from disk, then this works without a server or the internet.

## Specification elements this story changes

- features/open-specification-in-editor-from-site-page
