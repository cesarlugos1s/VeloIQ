---
name: analyst-acts-on-crosstab-cells
type: story
epic: administrators-see-and-grow-personalizations-in-one-console
change: add-personalization-console
created: '2026-12-25'
design:
- high-level-design
- low-level-design/crosstab-cell-actions
---
## User story

As an analyst, I want to act on a cell of a crosstab, so that I go from a number to what it counts.

## Acceptance criteria

- Given a crosstab that supports it, when I activate a cell, then I see what it counts.
- Given any other crosstab, when I open it, then it behaves as before.

## Specification elements this story changes

- features/drill-down-and-act-on-crosstab-cells
