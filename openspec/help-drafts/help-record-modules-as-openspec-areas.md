---
page_keys: []
source-element: features/record-modules-as-openspec-areas
status: draft
screenshots: []
---
# Record modules as openspec areas

Record the module of capabilities, entity definitions and changes with OpenSpec's own areas.

## Module of an element

A Module SHALL be an OpenSpec area. The module of an element other than a feature or the data model, such as a capability, entity definition or business rule, SHALL be its area folder: `specs/<element type>/<module>/<name>`, in applied specifications and in changes. It SHALL have at most one module. Element names SHALL stay unique across modules.

**New capability**

- **WHEN** an author creates a capability with a module
- **THEN** it is created in that area folder and the change validates and applies

## Modules of a change

A change SHALL name its modules, one or more, in `affected_areas` of its `.openspec.yaml`. Change folders SHALL stay directly under `openspec/changes`.

**Change of two modules**

- **WHEN** an author creates a change with two modules
- **THEN** both are listed in `affected_areas`

## Module names

A module name SHALL be the name of the code's module folder when the code has that module, such as `exception_alert`, and otherwise lower case words joined by hyphens or underscores. A module SHALL be optional.

**No module**

- **WHEN** a specification names no module
- **THEN** every documentation command behaves as before

## Inherit the module

A feature SHALL take the module of its capability and SHALL NOT record a module of its own. Epics and user stories SHALL be listed with their changes.

**Feature**

- **WHEN** a capability is in a module
- **THEN** its features belong to that module

## Assign a module to an existing element

A documentation command SHALL move an existing element that can be in a module, applied or in a pending change, into a module or out of it, keeping its name and history, so that links and code markers still apply. It SHALL refuse a name that already exists in the target.

**Existing capability**

- **WHEN** an author assigns a module to an applied capability
- **THEN** its folder moves to the area and `veloiq docs change validate` and the site still find it

## Same path as the applied element

Validation SHALL refuse a change that carries an element at a path other than the applied one, which would create a second element.

**Moved element**

- **WHEN** a pending change still has the old path of a moved capability
- **THEN** validation names the path to use

## Every command understands areas

Validation, apply, code indexing, help drafts and the data references of requirements SHALL work for elements in area folders as for the others.

**Code marker**

- **WHEN** a code marker names a capability that is in a module
- **THEN** its implementation status is recorded

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
