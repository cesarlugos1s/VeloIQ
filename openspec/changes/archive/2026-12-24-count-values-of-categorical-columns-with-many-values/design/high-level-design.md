## Overview

The breakdown of the categorical summary cards is applied to the statistics from 20 different values up.

## Components and interfaces

- `utils/statistics.tsx` (`buildStatsSummary`): `buildCategoricalBreakdown` for a column with 20 or more values.
- `analysis/useAnalyze.ts`: the same rows from the server's statistics.
- `analysis/AnalyzePanel.tsx`: the heading, and row keys that do not collide with a value named "Others".
- `analyze.py` (`jm_analyze_rows`): counts every value; above 200 different values it returns only the 4 highest in `categorical` and the rest's total in `categorical_others`, so the response stays small and the browser still merges values that share a label.

## Decisions

- The threshold of 20 stays, so columns shown in full today do not change.
