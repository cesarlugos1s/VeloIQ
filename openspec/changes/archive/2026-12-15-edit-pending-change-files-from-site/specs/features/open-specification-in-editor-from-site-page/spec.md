---
name: open-specification-in-editor-from-site-page
type: features
stories:
- developer-edits-change-documents-from-site-page
---
## Purpose

Put an Edit button on each page of the documentation site that shows a file a developer edits.

## ADDED Requirements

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
