## Why

On the documentation site, an element that several changes built up, such as a feature added by one change and extended by a later one, shows all its requirements together, and nothing says which change introduced or modified each. Readers cannot tell which requirements belong to which stage of staged work.

## What Changes

- Each requirement on an element page shows the change that added it and the later changes that modified it, each linking to the change page.
- Requirements of pending changes are marked as pending.
- Elements whose requirements were never changed after they were added show the line only for the adding change.

## Capabilities

### New Capabilities

- `features/show-the-change-of-each-requirement-on-element-pages`: show the adding and modifying changes of each requirement.

### Modified Capabilities

- None.

## Impact

- `build_documentation_site.py` and a new module that reads the requirement headings of the delta specifications of archived and pending changes.
- Documentation of the site in `docs/documentation-workflow.md` and the changelog.
- Sites of projects with no archived changes are unchanged.
