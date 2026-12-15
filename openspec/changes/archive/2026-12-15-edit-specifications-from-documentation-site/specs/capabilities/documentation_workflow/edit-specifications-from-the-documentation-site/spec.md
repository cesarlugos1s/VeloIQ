---
name: edit-specifications-from-the-documentation-site
type: capabilities
---
## Purpose

Take the developer from a specification page of the documentation site to the source file, and show the site after it is built.

## ADDED Requirements

### Requirement: Source file of each page
Each element page of the documentation site SHALL know the file of its element in the working folder, so that it can offer to edit it.

#### Scenario: Element of a pending change
- **WHEN** the site is built from the working folder
- **THEN** the page of a pending element knows its `spec.md` in `openspec/changes/<change>/specs/`

### Requirement: Specifications change only through a change
The Edit button SHALL NOT open an applied specification for direct editing. It SHALL lead the developer to a change that modifies it.

#### Scenario: Applied element
- **WHEN** a developer presses Edit on an applied element
- **THEN** the commands that create a change modifying that element are copied
