## Design

- Providers gain optional `export_personalization(element_key)`, `preview_personalization_import(definition)` and `import_personalization(definition)`.
- The file is JSON with a format version, the source application and one entry per element with its type key.
- Elements are matched by a stable key of their type, never by database id.
