## Overview

The VeloIQ framework package carries a copy of the framework's entity definitions. The documentation workflow reads them after the project's own, as read-only definitions marked as the framework's. Validation and the documentation site use the combined set.

## Components and interfaces

- `veloiq_framework/documentation_workflow/framework_entity_definitions/<Entity>/definition.md`: the carried copy, listed in the package data of `backend/pyproject.toml`.
- `veloiq_framework/documentation_workflow/read_framework_entity_definitions.py` (new): returns the framework's entity definitions. It reads `openspec/specs/entity-definitions/` of the framework's repository when the installed package sits in it, and the carried copy otherwise.
- `dev_tools/copy_entity_definitions_into_framework_package.py` (new): refreshes the carried copy. A test fails when the copy and the specification differ.
- `validate_documentation_change.py`: merges the framework's definitions under the project's own; reports a change that adds or modifies a definition of the same name; skips the other-side check towards a framework entity.
- `data_specification_tables.py`: a `Relation:` line is looked up on the subject and, as its `_reverse`, on the object.
- `build_documentation_site.py`: loads the framework's definitions that are pointed to, writes their pages and renders cardinalities of a relation listed on one side only.

## Decisions

- **Carried in the package, not found through a configured path:** it matches the installed version, works offline and needs no local checkout.
- **A committed copy, not a build step:** the package is built from `backend/`, which does not contain `openspec/`.
- **The project that is the framework itself** is recognised by its specification folder being the framework repository's; it reads only its own definitions.
- **Data definitions only:** no element that stays in the Integration Hub depends on a framework capability or prerequisite.
