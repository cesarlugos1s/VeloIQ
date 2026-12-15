---
name: configure-specification-editor-link
type: features
stories:
- developer-under-wsl-opens-specification-file
---
## Purpose

Let each project choose which code editor the Edit button opens, because no editor is installed on every machine.

## MODIFIED Requirements

### Requirement: No known editor installed
When no known editor is found, the Edit button SHALL link to the file itself, so that the operating system opens it with the application registered for Markdown, and the build SHALL print once which setting chooses an editor. Under WSL the link SHALL be the Windows network path of the file, `file://wsl.localhost/<WSL distribution>/<path>`, because a Windows browser or application cannot open a Linux path.

#### Scenario: Bare machine
- **WHEN** no known editor is installed and no setting is given
- **THEN** the Edit buttons link to the file and the build says to set `editor_link_template`

#### Scenario: Bare WSL machine
- **WHEN** no known editor is found under WSL
- **THEN** the Edit buttons link to the file by its `wsl.localhost` path, which a Windows browser opens

## ADDED Requirements

### Requirement: Say which editor a link opens
The build SHALL print which editor the Edit buttons open, or that none was found, and under WSL SHALL say that a Windows editor is not found on the Linux PATH and that its link can be set with `editor_link_template`, for example `vscode://vscode-remote/wsl+<WSL distribution>{path}:{line}`.

#### Scenario: Windows editor under WSL
- **WHEN** the build runs under WSL and finds no editor
- **THEN** the message names the setting and the WSL example
