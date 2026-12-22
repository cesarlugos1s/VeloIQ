## Overview

Replace the seven-line look-ahead of `_scan_file` with attachment to the structure of the source file, and collect the code markers that attach to nothing.

## Components and interfaces

- `index_code_markers_for_specifications.py`
    - Python: the standard `ast` module gives the first line (decorators included) and last line of every function and class, and the module-level assignments. A source file that does not parse is read line by line, as TypeScript is.
    - TypeScript: line-based. The definition pattern also matches `interface`, `type` and `enum`. A code marker inside a body belongs to the closest preceding definition of smaller indentation.
    - `IndexResult.unresolved_markers` receives each code marker attached to nothing, so `index-code` and `check` print it without a change to the command line.

## Decisions

- Attach by structure rather than raise the seven-line limit: any fixed limit drops code markers again.
- No new kind in `implemented-by`: a module-level assignment is listed under `functions`.
- No TypeScript parser is added, to keep the framework free of a new dependency.
