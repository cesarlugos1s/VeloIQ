## Why

From 20 different values on, the statistics show only the 4 most frequent values and "Others", so the count of any other value cannot be seen.

## What Changes

- A categorical column lists every value, up to 1,000, in pages.
- Above 1,000 different values, it lists the 1,000 most frequent and "Others".

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `features/count-values-of-categorical-columns-in-analyze-statistics`: how many values are listed

## Impact

- Browser, server aggregation and PDF of the statistics. The PDF can become long.
- The response of the server aggregation can hold up to 1,000 values for each categorical column.
