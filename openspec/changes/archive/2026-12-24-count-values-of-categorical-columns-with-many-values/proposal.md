## Why

The statistics of the Analyze section leave out, without saying which, every categorical column with 20 or more different values. Columns that name records, such as the name of an item, are often left out, so the user sees no information about them.

## What Changes

- A categorical column with 20 or more different values shows its 4 most frequent values and one "Others" row with the count of all the other values, as the categorical summary cards do.
- A categorical column with fewer than 20 different values is counted as today.
- The same applies to the records aggregated by the server and to the PDF of the statistics.
- The heading "Categorical columns (distinct < 20)" becomes "Categorical columns".

## Capabilities

### New Capabilities

- `capabilities/analyze-records-of-a-view`: the statistics of the Analyze section
- `features/count-values-of-categorical-columns-in-analyze-statistics`: the value counts of categorical columns

### Modified Capabilities

- none

## Impact

- The frontend package and the server aggregation of the Analyze section.
- The server response of the statistics gains the count of the values grouped as "Others".
- One translation is replaced.
- IQVigilant's statistics of Named Data Sets use the server aggregation.
