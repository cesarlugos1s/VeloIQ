## Overview

Reading is split in two: listing the operations, which touches no schema, and describing chosen operations, which expands references within a size budget.

```mermaid
sequenceDiagram
  participant Screen as Import screen
  participant Registry
  Screen->>Registry: preview (address or content)
  Registry-->>Screen: operations without schemas, warnings, suggestions
  Screen->>Registry: describe the chosen operations
  Registry-->>Screen: those operations with schemas
  Screen->>Registry: record them
```

## Components and interfaces

- `openapi_operation_import.py`: `list_operations_of_description` returns method, path, name, description and tags; a new `describe_operations_of_description(content, chosen)` adds schemas, with `chosen` as method and path pairs.
- `openapi_schema_expansion.py` (new): expands local references with a character budget and cycle detection.
- `openapi_description_reading.py` (new): the size limit, JSON and tolerant YAML loading (`CSafeLoader` when available).
- `openapi_connection_suggestions.py` (new): the suggested server address and authentication.
- `connection_registry_router.py`: the two preview endpoints add `warnings` and `suggestions`; a new `POST /registry/openapi-operation-details` answers the chosen operations.
- `operation_discovery_from_url.py`: describes only the operation that matches the URL.
- `parameters_schema` keeps its keys `path`, `query`, `header` and `body`, and gains `body_content_type` and, per parameter, `allowed_values`.
- `operation_test_call.py` and `http_calls_to_other_systems.py`: send the body as the content type says.
- `packages/ui`, `OperationInterface`: the client gains an optional `describeOperations`, called before import; a client without it, such as IQVigilant's, behaves as today.
- `packages/ui`, bulk actions: an optional `prepareSelectedRecords` runs once before the selected rows, so the details of a selection are read in one request instead of once per row.
- `registryOperationFromDiscovered` keeps the registry's own parameter text; rebuilding it dropped headers, allowed values and the content type.

## Decisions

- **Two steps rather than a smaller budget per schema:** a description with many thousands of operations cannot answer all schemas at once without cutting every one short.
- **Form-encoded values:** a nested object is sent as `name[key]` and a list of plain values as a repeated name. A description's own `encoding` rules are not applied.
- **Additional keys, not a new format**, so the Integration Hub and IQVigilant keep reading stored operations.
- **Vendor files are not committed.** Tests use small descriptions written for each case; a script in `dev_tools/` repeats the vendor run, which needs internet access.
