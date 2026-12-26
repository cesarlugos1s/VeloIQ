## Overview

Two optional abilities of `CrosstabTable` (`packages/ui/src/components/DynamicResource/analysis/CrosstabTable.tsx`), made following `docs/view-type-development-standard.md`.

## Components and interfaces

- `onCellActivate(rowValue, columnValue)`: cells become focusable buttons only when it is given.
- `renderEmptyCell(rowValue, columnValue)`: used for a cell whose value is zero or missing.
- Both are passed through `DynamicList` to the view type.

## Decisions

- Both are off by default. The editable crosstab ignores them for editable cells.
