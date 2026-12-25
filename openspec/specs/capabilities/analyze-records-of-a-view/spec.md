---
name: analyze-records-of-a-view
type: capability
created: '2026-12-24'
created-in-version: unreleased
last-changed: '2026-12-24'
last-changed-in-version: unreleased
origin:
  changes:
  - count-values-of-categorical-columns-with-many-values
  epics:
  - see-every-categorical-column-in-the-analyze-statistics
  stories:
  - analyst-sees-the-most-frequent-values-of-a-column-with-many-values
implemented-by:
  components:
  - packages/ui/src/components/DynamicResource/utils/statistics.tsx::buildStatsSummary
implementation-status: implemented
implemented-in-version: unreleased
---
# capabilities/analyze-records-of-a-view Specification

## Purpose

Summarize the records of a view in the Analyze section.

## Requirements

### Requirement: Statistics of the records
The statistics of the Analyze section SHALL summarize the numeric columns of the records of the view and count the values of its categorical columns.

#### Scenario: Both kinds of column
- **WHEN** the view has numeric and categorical columns
- **THEN** the statistics show the summaries and the value counts
