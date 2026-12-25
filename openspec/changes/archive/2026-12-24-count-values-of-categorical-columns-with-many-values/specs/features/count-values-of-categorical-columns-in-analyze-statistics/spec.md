---
name: count-values-of-categorical-columns-in-analyze-statistics
type: features
capability: analyze-records-of-a-view
stories:
- analyst-sees-the-most-frequent-values-of-a-column-with-many-values
data-not-applicable: Counts the values of the records shown in a view, of any model
  or non-model data.
---
## Purpose

Count the values of each categorical column in the statistics of the Analyze section.

## ADDED Requirements

### Requirement: Every value of a column with few values
A categorical column, including a reference column counted by the name of the record, with fewer than 20 different values SHALL list the count of each value, the highest count first.

#### Scenario: Few values
- **WHEN** a column holds "a", "b" and "a"
- **THEN** it lists 2 for "a" and 1 for "b"

### Requirement: Most frequent values of a column with many values
A categorical column with 20 or more different values SHALL list its 4 values with the highest counts, followed by one "Others" row with the total count of all the other values.

#### Scenario: Many values
- **WHEN** a column has 25 different values in 42 records
- **THEN** it lists 4 values and "Others", and the counts add up to 42

### Requirement: Same counts wherever the statistics are made
The browser, the server aggregation used for large lists and the PDF of the statistics SHALL give the same rows. The heading of the counts SHALL be "Categorical columns", in the language of the user.

#### Scenario: Large list
- **WHEN** the records are aggregated by the server and a column has more than 200 different values
- **THEN** it lists 4 values and "Others"
