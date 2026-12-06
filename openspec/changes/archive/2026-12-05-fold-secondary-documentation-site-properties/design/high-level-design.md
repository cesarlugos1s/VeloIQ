## Overview

The properties table keeps the rows that guide reading; the other rows are folded below it.

## Components and interfaces

- `documentation_workflow/build_documentation_site.py`: split the rows of `_metadata_table` and write the secondary ones in an HTML `details` element; enable the `md_in_html` extension.
- The summary line is built from the row names, so no new words are written in code.
- Tests of the split; browser check.

## Decisions

- A native `details` element needs no script and works with the keyboard.
- The same split applies to element pages and change pages.
