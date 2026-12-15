---
name: open-specification-in-editor-from-site-page
type: feature
capability: edit-specifications-from-the-documentation-site
data-not-applicable: links to specification files; no stored data
created: '2026-12-15'
created-in-version: unreleased
last-changed: '2026-12-15'
last-changed-in-version: unreleased
origin:
  changes:
  - edit-specifications-from-documentation-site
  - edit-pending-change-files-from-site
  - show-file-path-when-edit-button-is-clicked
  epics:
  - edit-specifications-from-the-site
  - edit-change-documents-from-the-site
  - never-leave-edit-button-silent
  stories:
  - developer-edits-specification-from-site-page
  - developer-edits-change-documents-from-site-page
  - developer-sees-file-path-when-editor-does-not-open
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_applied_edit_button
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_pending_edit_button
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_stage_change_pages
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_stage_panel_assets
  - backend/veloiq_framework/documentation_workflow/choose_specification_editor_link.py::build_editor_link
  - backend/veloiq_framework/documentation_workflow/choose_specification_editor_link.py::windows_network_path
  classes:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::SiteBuildResult
implementation-status: implemented
implemented-in-version: unreleased
---
# features/open-specification-in-editor-from-site-page Specification

## Purpose

Put an Edit button on each element page of the documentation site.

## Requirements

### Requirement: Edit button on the page of a pending element
The page of an element of a pending change SHALL have an Edit button that is a link opening the element's `spec.md` in the code editor named by the editor link template (the setting, or the editor found on the machine), at the line of its first requirement.

#### Scenario: Pending feature
- **WHEN** a developer presses Edit on the page of a feature of a pending change
- **THEN** the code editor opens that feature's `spec.md` at its first `### Requirement:` line

### Requirement: Edit button on the page of an applied element
The page of an applied element SHALL have an Edit button that copies to the clipboard the commands `veloiq docs change new <change-name>` and `veloiq docs element new <element type> <element name> --change <change-name>`, and SHALL show a note that an applied specification changes only through a change, with the change name left for the developer to choose.

#### Scenario: Applied capability
- **WHEN** a developer presses Edit on the page of an applied capability
- **THEN** the two commands are copied with the element type and name filled in, and the note is shown

### Requirement: No button without a source file
A site built at a git tag SHALL have no Edit button, because the files of that tag are not in the working folder. Pages that are not an element page, such as tables and the home page, SHALL have no Edit button.

#### Scenario: Site at a tag
- **WHEN** the site is built with `--git-tag`
- **THEN** no page has an Edit button

### Requirement: Works offline
The button SHALL work from the site opened as a file, with no server and no internet access.

#### Scenario: Site opened from disk
- **WHEN** the site is opened from the file system
- **THEN** the Edit button works as described

### Requirement: Edit button on the pages of a pending change
Each page of a pending change that shows one of its files SHALL have an Edit button that opens that file in the code editor named by the editor link template, at its first line. The files are the proposal, each epic, each user story, the high-level design, each low-level design and the task list. The button SHALL look and work like the one on the pages of pending elements.

#### Scenario: Pending user story
- **WHEN** a developer presses Edit on the page of a user story of a pending change
- **THEN** the code editor opens that story's file in `openspec/changes/<change>/stories/`

#### Scenario: Task list
- **WHEN** a developer presses Edit on the Tasks page of a pending change
- **THEN** the code editor opens its `tasks.md`

### Requirement: No button on the pages of an applied change
The pages of an archived change SHALL have no Edit button, because an applied change is history. A site built at a git tag SHALL have none either.

#### Scenario: Applied change
- **WHEN** a developer reads the proposal of an applied change
- **THEN** its page has no Edit button

### Requirement: Show the file path when the button is pressed
When a developer presses an Edit button that opens a file in an editor, the page SHALL also copy the file's absolute path to the clipboard and show a note with that path, so that a click that no editor handles is never silent. Under WSL the note SHALL also show the Windows network path of the file (`\\wsl.localhost\<WSL distribution>\<path>`). The note SHALL work from the site opened as a file, with no server and no internet access.

#### Scenario: Editor not installed
- **WHEN** a developer presses Edit and no editor handles the link
- **THEN** the path of the file is copied and shown in a note below the button

#### Scenario: Editor opens
- **WHEN** a developer presses Edit and the editor handles the link
- **THEN** the editor opens the file and the note also shows its path
