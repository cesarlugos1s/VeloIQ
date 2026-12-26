## Overview

Back end of the console, in `veloiq_framework/personalization_console/`.

## Components and interfaces

- `personalization_element_provider.py`: `PersonalizationElementProvider` (`element_type_key`, `label`, `lane`, `licensed_module`, `administrators_only`, `list_personalization_elements(context)`, `build_creation_url(model_name, module_name)`), `PersonalizationElement` (`element_key`, `name`, `status`, `model_names`, `module_names`, `open_url`, `edit_url`) and `CodeSetProtectionBadge` (`model_name`, `label`).
- `VeloIQExtension.personalization_element_providers` and `VeloIQExtension.code_set_protection_badges`: lists, empty by default.
- `register_personalization_element_providers.py`: collects the providers of VeloIQ and of each discovered extension; a duplicate `element_type_key` is logged and skipped.
- `personalization_console_non_model_data_resources.py`: the read-only resources `veloiq_personalization_elements` and `veloiq_personalization_coverage`.
- `filter_personalization_elements_by_access.py`: licence, then read access of every attached model and module, then the administrator-only types.
- `veloiq_personalization_element_providers.py`: the eight VeloIQ providers.

## Decisions

- Elements are read when requested, with no copy stored. A provider is called once per request.
- A provider that raises is logged with `jm_log` and reported as failed; the others are still listed.
