## Overview

A JSON file in the registry package, read by one module, offered by the registry's endpoints and import wizard.

## Components and interfaces

- `shared_connection_registry/shipped_api_candidates.json`: the entries moved from IQVigilant, in the registry's operation shape (`parameters_schema`), added to the package data.
- `shared_connection_registry/shipped_api_candidate_catalog.py`: `list_api_candidates(category, search)`, `read_api_candidate(key)` and `record_api_candidates(keys, connection)`. Public, so extensions use them.
- `connection_registry_router.py`: endpoints to list candidates and to record chosen ones, for administrators, as the other registry writes.
- The import wizard's component gains the source "API candidates".
- Candidate keys stay as in IQVigilant, so tools already promoted are recognised.

## Decisions

- **A file, not a table:** the catalog changes only with a release, and an application's own operations stay separate from it.
- **Agent settings are not carried over** (roles, enabled, module): they belong to IQVigilant.
