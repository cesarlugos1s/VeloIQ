## Overview

A list of existing names in the project settings, read by validation.

## Components and interfaces

- `documentation_settings.py`: `DocumentationSettings.existing_names` from `[documentation] existing_names`.
- `data_specification_tables.py`: `read_entity_definition` skips `field_name_problems` and `relation_name_problems` for declared `Entity.name` pairs; a `Data:` line accepts any identifier as the field name.
- `validate_documentation_change.py` and `apply_documentation_change.py`: pass the declarations through, and report wrong entries.
- `docs/documentation-workflow.md`: document the setting.
- Tests of the documentation workflow.

## Decisions

- Names are declared one by one, per entity, so the conventions stay in force for everything new. A switch that turns the checks off was rejected.
- The declaration lives in the project, not in the framework.
- A relation whose object can belong to any entity needs no support: an object name without a definition is already accepted.
- The reverse side of a declared relation keeps the `_reverse` suffix: it is a specification name, whatever the code calls it.
