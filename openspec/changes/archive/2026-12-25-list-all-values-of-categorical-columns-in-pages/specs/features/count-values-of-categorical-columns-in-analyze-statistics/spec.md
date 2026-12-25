---
name: count-values-of-categorical-columns-in-analyze-statistics
type: features
capability: analyze-records-of-a-view
stories:
- analyst-pages-through-the-values-of-a-column
data-not-applicable: Counts the values of the records shown in a view, of any model
  or non-model data.
---
## Purpose

Count the values of each categorical column in the statistics of the Analyze section.

## MODIFIED Requirements

### Requirement: Every value of a column with few values
A categorical column, including a reference column counted by the name of the record, with at most 1,000 different values SHALL list the count of each value, the highest count first.

#### Scenario: Few values
- **WHEN** a column holds "a", "b" and "a"
- **THEN** it lists 2 for "a" and 1 for "b"

### Requirement: Most frequent values of a column with many values
A categorical column with more than 1,000 different values SHALL list its 1,000 values with the highest counts, followed by one "Others" row with the total count of all the other values.

#### Scenario: Many values
- **WHEN** a column has 1,200 different values in 1,500 records
- **THEN** it lists 1,000 values and "Others", and the counts add up to 1,500

### Requirement: Same counts wherever the statistics are made
The browser, the server aggregation used for large lists and the PDF of the statistics SHALL give the same rows. The heading of the counts SHALL be "Categorical columns", in the language of the user.

#### Scenario: Large list
- **WHEN** the records are aggregated by the server and a column has more than 1,000 different values
- **THEN** it lists 1,000 values and "Others"

## ADDED Requirements

### Requirement: Pages of value counts
A table of value counts in the Analyze section SHALL show its rows in pages of 10.

#### Scenario: Second page
- **WHEN** a column has 25 different values and the user opens the second page
- **THEN** the 11th to 20th values are shown
