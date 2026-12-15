---
name: developer-edits-change-documents-from-site-page
type: story
epic: edit-change-documents-from-the-site
change: edit-pending-change-files-from-site
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a developer, I want an Edit button on the pages of a pending change, so that I open its proposal, epics, stories, designs and tasks in my code editor from where I read them.

## Acceptance criteria

- Given the page of the proposal, an epic, a user story, a design or the task list of a pending change, when I press Edit, then my code editor opens that file.
- Given the page of an applied change, then it has no Edit button.
- Given a site built at a git tag, then no page has an Edit button.

## Specification elements this story changes

- features/open-specification-in-editor-from-site-page
