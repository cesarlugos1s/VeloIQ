## Overview

One limit of listed values, 1,000, in the browser and in the server aggregation.

## Components and interfaces

- `statistics.tsx` (`buildStatsCounts`) and `analyze.py` (`MAX_DISTINCT_CATEGORICAL_STATS`): the limit.
- `AnalyzePanel.tsx`: the tables of value counts have pages of 10 rows.

## Decisions

- A limit is kept so that a column of nearly unique values does not make the page and the response heavy.
