---
name: configure-specification-editor-link
type: feature
capability: edit-specifications-from-the-documentation-site
data-not-applicable: one setting in veloiq.toml; no stored data
created: '2026-12-15'
created-in-version: unreleased
last-changed: '2026-12-15'
last-changed-in-version: unreleased
origin:
  changes:
  - edit-specifications-from-documentation-site
  - open-wsl-fallback-link-in-windows
  epics:
  - edit-specifications-from-the-site
  - keep-edit-button-working-under-wsl
  stories:
  - developer-edits-specification-from-site-page
  - developer-under-wsl-opens-specification-file
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/choose_specification_editor_link.py::choose_specification_editor
  - backend/veloiq_framework/documentation_workflow/choose_specification_editor_link.py::describe_editor_choice
  - backend/veloiq_framework/documentation_workflow/choose_specification_editor_link.py::editor_link_template_problems
  - backend/veloiq_framework/documentation_workflow/documentation_settings.py::read_documentation_settings
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 1
marked-by-hand-in: []
---
# features/configure-specification-editor-link Specification

## Purpose

Let each project choose which code editor the Edit button opens, because no editor is installed on every machine.

## Requirements

### Requirement: Editor link template setting
The `[documentation]` table of `veloiq.toml` SHALL accept `editor_link_template`, a link with the placeholders `{path}` (absolute path of the file), `{line}` and `{wsl_distribution}` (name of the WSL distribution, empty outside WSL). The template SHALL be read when the site is built.

#### Scenario: JetBrains editor
- **WHEN** the template is `idea://open?file={path}&line={line}`
- **THEN** the Edit buttons open the file in that editor

### Requirement: Default editor from the installed editors
Without the setting, the site build SHALL look for known code editors on the machine, by their command names, in a fixed order of preference, and SHALL use the link template of the first one found.

#### Scenario: Only a JetBrains editor installed
- **WHEN** a project has no `editor_link_template` and only a known JetBrains editor is installed
- **THEN** the Edit buttons open that editor

#### Scenario: Several editors installed
- **WHEN** Visual Studio Code and another known editor are both installed
- **THEN** the one earlier in the order of preference is used

### Requirement: List of known editors
The known editors, with their command names and link templates, SHALL be a data file of the framework, and an application SHALL be able to extend it in `veloiq.toml`. Under WSL, the build SHALL also look for the Windows editors that WSL can run, and SHALL use the WSL remote form of the link for an editor that has one.

#### Scenario: Application adds an editor
- **WHEN** an application lists an editor that is not in the framework file
- **THEN** that editor is looked for with the others

### Requirement: No known editor installed
When no known editor is found, the Edit button SHALL link to the file itself, so that the operating system opens it with the application registered for Markdown, and the build SHALL print once which setting chooses an editor. Under WSL the link SHALL be the Windows network path of the file, `file://wsl.localhost/<WSL distribution>/<path>`, because a Windows browser or application cannot open a Linux path.

#### Scenario: Bare machine
- **WHEN** no known editor is installed and no setting is given
- **THEN** the Edit buttons link to the file and the build says to set `editor_link_template`

#### Scenario: Bare WSL machine
- **WHEN** no known editor is found under WSL
- **THEN** the Edit buttons link to the file by its `wsl.localhost` path, which a Windows browser opens

### Requirement: The setting wins
A configured `editor_link_template` SHALL be used instead of any detected editor.

#### Scenario: Configured editor
- **WHEN** the setting is given and other editors are installed
- **THEN** the Edit buttons use the setting

### Requirement: Report an invalid template
Validation of the settings SHALL report a template that contains no `{path}`, and a placeholder that is not one of the three.

#### Scenario: Missing path
- **WHEN** the template is `vscode://file/specification`
- **THEN** the report names the setting and says that `{path}` is required

### Requirement: Document the editors
The documentation SHALL list the known editors and example templates, and say that the editor must register its link scheme on the machine, which is not guaranteed on a new machine.

#### Scenario: Editor not installed
- **WHEN** a developer reads the documentation of the setting
- **THEN** it says how to choose another editor and to install the editor so that its links work

### Requirement: Say which editor a link opens
The build SHALL print which editor the Edit buttons open, or that none was found, and under WSL SHALL say that a Windows editor is not found on the Linux PATH and that its link can be set with `editor_link_template`, for example `vscode://vscode-remote/wsl+<WSL distribution>{path}:{line}`.

#### Scenario: Windows editor under WSL
- **WHEN** the build runs under WSL and finds no editor
- **THEN** the message names the setting and the WSL example
