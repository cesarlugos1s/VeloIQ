## Why

Applying a change that removes only some requirements of an element resets the element's history: its creation date and the list of changes are lost, and the changelog calls it added. The apply step treats every element whose change only removes requirements as an element being removed, and strips its properties before the archive.

## What Changes

- An element is retired only when the change removes every requirement it has.
- An element that keeps requirements keeps its history and is listed as modified.

## Capabilities

### New Capabilities

- `capabilities/keep-the-history-of-specification-elements`: a truthful record of each element
- `features/keep-history-when-requirements-are-removed`: applying a partial removal

### Modified Capabilities

None.

## Impact

- VeloIQ framework: `apply_documentation_change.py` of the documentation workflow.
- Specifications already applied are not rewritten.
