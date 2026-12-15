---
name: configure-specification-editor-link
type: features
capability: edit-specifications-from-the-documentation-site
stories:
- developer-edits-specification-from-site-page
data-not-applicable: one setting in veloiq.toml; no stored data
---
## Purpose

Let each project choose which code editor the Edit button opens, because no editor is installed on every machine.

## ADDED Requirements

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
When no known editor is found, the Edit button SHALL link to the file itself, so that the operating system opens it with the application registered for Markdown, and the build SHALL print once which setting chooses an editor.

#### Scenario: Bare machine
- **WHEN** no known editor is installed and no setting is given
- **THEN** the Edit buttons link to the file and the build says to set `editor_link_template`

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
