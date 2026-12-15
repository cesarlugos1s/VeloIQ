---
name: open-specification-in-editor-from-site-page
type: features
capability: edit-specifications-from-the-documentation-site
stories:
- developer-edits-specification-from-site-page
data-not-applicable: links to specification files; no stored data
---
## Purpose

Put an Edit button on each element page of the documentation site.

## ADDED Requirements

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
