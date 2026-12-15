## Why

When no editor handles the Edit button's link, the browser does nothing and the developer gets no hint. This happened on a WSL machine without Visual Studio Code on Windows.

## What Changes

- Pressing an Edit button that opens a file in an editor also copies the file's path and shows a note with it, with the Windows network path under WSL.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `features/open-specification-in-editor-from-site-page`: adds the copied path and the note.

## Impact

The site builder of `veloiq_framework`, the Edit button script and style, their tests and `docs/documentation-workflow.md`.
