## Overview

A requirement moves when it describes the framework, and stays when it describes an extension package's own behaviour. An element with requirements of both kinds exists in both specifications under the same name, with different requirements.

## Components and interfaces

- `openspec/` of the framework: the added elements, in the module `shared_connection_registry`.
- `backend/veloiq_framework/documentation_workflow/framework_entity_definitions/`: refreshed with the copy script, so extension packages can point to the nine entities.
- `# spec:` markers in `backend/veloiq_framework/shared_connection_registry/`: the authentication markers name `authenticate-a-rest-connection`, and the marker of the in-use check names `Refuse to delete a used item`.
- `openspec/implementation-status-overrides.yaml`: records moved requirements that are implemented without a marker in this repository.

## Decisions

- **Copy the text, do not rewrite it**, so the move can be checked line by line.
- **Apply this change before the Integration Hub's**, so its remaining requirements always find the entity definitions.
