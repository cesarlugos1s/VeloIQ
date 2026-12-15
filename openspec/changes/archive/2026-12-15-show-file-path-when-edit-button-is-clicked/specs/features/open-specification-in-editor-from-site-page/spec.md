---
name: open-specification-in-editor-from-site-page
type: features
stories:
- developer-sees-file-path-when-editor-does-not-open
---
## Purpose

Put an Edit button on each page of the documentation site that shows a file a developer edits.

## ADDED Requirements

### Requirement: Show the file path when the button is pressed
When a developer presses an Edit button that opens a file in an editor, the page SHALL also copy the file's absolute path to the clipboard and show a note with that path, so that a click that no editor handles is never silent. Under WSL the note SHALL also show the Windows network path of the file (`\\wsl.localhost\<WSL distribution>\<path>`). The note SHALL work from the site opened as a file, with no server and no internet access.

#### Scenario: Editor not installed
- **WHEN** a developer presses Edit and no editor handles the link
- **THEN** the path of the file is copied and shown in a note below the button

#### Scenario: Editor opens
- **WHEN** a developer presses Edit and the editor handles the link
- **THEN** the editor opens the file and the note also shows its path
