---
name: developer-under-wsl-opens-specification-file
type: story
epic: keep-edit-button-working-under-wsl
change: open-wsl-fallback-link-in-windows
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a developer using WSL with a Windows browser, I want the Edit button to open the file, or tell me how to make it do so, so that it is not a dead link.

## Acceptance criteria

- Given WSL and no editor found, then the button links to the `wsl.localhost` path of the file.
- Given WSL and no editor found, then the build message shows the `editor_link_template` to use for a Windows editor.
- Given any system, then the build message says which editor the buttons open.

## Specification elements this story changes

- features/configure-specification-editor-link
