---
name: analyze-records-of-a-view
type: capabilities
stories:
- analyst-sees-the-most-frequent-values-of-a-column-with-many-values
---
## Purpose

Summarize the records of a view in the Analyze section.

## ADDED Requirements

### Requirement: Statistics of the records
The statistics of the Analyze section SHALL summarize the numeric columns of the records of the view and count the values of its categorical columns.

#### Scenario: Both kinds of column
- **WHEN** the view has numeric and categorical columns
- **THEN** the statistics show the summaries and the value counts
