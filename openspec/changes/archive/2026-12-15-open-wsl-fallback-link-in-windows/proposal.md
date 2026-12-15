## Why

Under WSL with the browser on Windows, the Edit button's fallback link, a `file://` link with the Linux path, opens "file not found". The developer is not told how to open the file in a Windows editor.

## What Changes

- With no editor found, the fallback link under WSL is the Windows network path of the file (`file://wsl.localhost/<distribution>/<path>`).
- The build message names the editor chosen, or says none was found and, under WSL, shows the `editor_link_template` to use for a Windows editor.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `features/configure-specification-editor-link`: the fallback link under WSL and the build message.

## Impact

`choose_specification_editor_link.py`, the site build message, their tests and `docs/documentation-workflow.md`.
