---
page_keys: []
source-element: features/accept-declared-existing-names-in-entity-definitions
status: draft
screenshots: []
---
# Accept declared existing names in entity definitions

Let a project declare the names that already exist in its code, so validation accepts them.

## Declare existing names

A project SHALL declare existing relation and field names in the `[documentation]` table of its `veloiq.toml`, in the list `existing_names`, each entry written as `Entity.name`. Without the setting no name is declared.

**No setting**

- **WHEN** a project has no `existing_names`
- **THEN** its changes are validated as before

## Accept a declared name

Validation SHALL NOT apply the naming conventions to a declared relation or field of the declared entity. A declared relation covers its `_reverse` side on the object entity. Every other check SHALL still apply to it, such as cardinalities, references from requirements and the other side of the relation.

**Declared relation**

- **WHEN** `Comment.refers_to_object` is declared and the entity `Comment` lists that relation
- **THEN** validation accepts the name, and a requirement can point to it with a `Relation:` line

**Same name on another entity**

- **WHEN** an entity that is not in the declaration lists a relation with that name
- **THEN** validation rejects the name

## Report a wrong declaration

Validation SHALL fail, naming the entry, when an entry of `existing_names` is not `Entity.name`, or when it names an entity that has an entity definition which lists no such relation or field.

**Misspelled name**

- **WHEN** an entry names a relation its entity does not list
- **THEN** validation fails and names the entry

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
