## Overview

An optional resizing of the shared `CollapsibleSidePanel` (`packages/ui/src/components/PageStyling/collapsibleSidePanel.tsx`).

## Components and interfaces

- New optional properties: `resizable`, `minimumWidth`, `maximumWidth`, `widthStorageKey`. Without `resizable` the panel renders as today.
- A shared resize handle built on `react-resizable-panels`, which `SplitPaneLayout` already uses, reachable with the keyboard.
- A hook next to `useRememberedFlag` keeps the width in the browser.

## Decisions

- One shared implementation, exported from the package, so extension pages can adopt it in their own changes.
