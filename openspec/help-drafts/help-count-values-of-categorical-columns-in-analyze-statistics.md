---
page_keys: []
source-element: features/count-values-of-categorical-columns-in-analyze-statistics
status: draft
screenshots: []
---
# Count values of categorical columns in analyze statistics

Count the values of each categorical column in the statistics of the Analyze section.

## Every value of a column with few values

A categorical column, including a reference column counted by the name of the record, with at most 1,000 different values SHALL list the count of each value, the highest count first.

**Few values**

- **WHEN** a column holds "a", "b" and "a"
- **THEN** it lists 2 for "a" and 1 for "b"

## Most frequent values of a column with many values

A categorical column with more than 1,000 different values SHALL list its 1,000 values with the highest counts, followed by one "Others" row with the total count of all the other values.

**Many values**

- **WHEN** a column has 1,200 different values in 1,500 records
- **THEN** it lists 1,000 values and "Others", and the counts add up to 1,500

## Same counts wherever the statistics are made

The browser, the server aggregation used for large lists and the PDF of the statistics SHALL give the same rows. The heading of the counts SHALL be "Categorical columns", in the language of the user.

**Large list**

- **WHEN** the records are aggregated by the server and a column has more than 1,000 different values
- **THEN** it lists 1,000 values and "Others"

## Pages of value counts

A table of value counts in the Analyze section SHALL show its rows in pages of 10.

**Second page**

- **WHEN** a column has 25 different values and the user opens the second page
- **THEN** the 11th to 20th values are shown

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
