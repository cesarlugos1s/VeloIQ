---
name: analyst-sees-the-most-frequent-values-of-a-column-with-many-values
type: story
epic: see-every-categorical-column-in-the-analyze-statistics
change: count-values-of-categorical-columns-with-many-values
created: '2026-12-24'
design:
- high-level-design
---
## User story

As an analyst, I want the most frequent values of a column with many values, so that no column disappears from the statistics.

## Acceptance criteria

- Given a column with 20 or more different values, when the statistics are shown, then its 4 most frequent values and "Others" are listed.

## Specification elements this story changes

- analyze-records-of-a-view
- count-values-of-categorical-columns-in-analyze-statistics
