## Design

- `record_personalization_revision(element_type_key, element_key, definition, user, drafted_by_language_model)` in VeloIQ.
- Revisions are a model: element type key, element key, definition text, user, time, operation, drafted flag.
- Providers gain optional `restore_personalization(definition)`.
