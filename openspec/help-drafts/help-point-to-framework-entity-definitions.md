---
page_keys: []
source-element: features/point-to-framework-entity-definitions
status: draft
screenshots: []
---
# Point to framework entity definitions

Let a specification outside the VeloIQ framework point to the framework's entity definitions.

## Framework definitions travel with the package

The VeloIQ framework package SHALL carry the entity definitions of the framework's specification, of the same version as the package. The documentation workflow SHALL read them from the installed framework, without a network connection and without a path set by the project. An installation from the framework's repository SHALL use the repository's current definitions.

**Installed from a package**

- **WHEN** a project validates a change on a computer that has only the installed framework package
- **THEN** the framework's entity definitions are available

**Carried definitions are out of date**

- **WHEN** the definitions carried by the package differ from those of the framework's specification
- **THEN** the framework's automated tests fail

## Point to framework data

Validation SHALL accept in a project outside the VeloIQ framework a `Data:` or `Relation:` line that names a framework entity, and SHALL check its fields and relations as it does for the project's own entities.

**Field of a framework entity**

- **WHEN** a requirement has a `Data:` line naming a field the framework entity has
- **THEN** validation accepts it

**Unknown field**

- **WHEN** a requirement names a field the framework entity does not have
- **THEN** validation fails and names the entity and the field

## Relations with framework entities

A project SHALL be able to declare a relation between its own entity and a framework entity in its own entity definition alone, and validation SHALL NOT require the framework's definition to list the other side. A `Relation:` line SHALL be accepted when either entity of the relation lists it.

**Only the project lists the relation**

- **WHEN** an extension package's entity lists its relation to a framework entity
- **THEN** validation passes without a change to the framework

**Line written from the framework entity's side**

- **WHEN** a `Relation:` line has the framework entity as subject and only the project's entity lists the `_reverse` side
- **THEN** validation accepts the line

## No copies of framework entities

Validation SHALL fail, naming the entity, when a change of a project outside the VeloIQ framework adds or modifies an entity definition with the name of a framework entity. A change that removes such a definition SHALL be accepted. Until it is removed, the project's own definition SHALL be the one used.

**New copy**

- **WHEN** a change adds an entity definition whose name the framework already defines
- **THEN** validation fails and names the entity

**Removing an old copy**

- **WHEN** a change removes the project's copy of a framework entity
- **THEN** validation accepts it, and the project's requirements point to the framework's definition

## Only the framework's definitions are shared

The documentation workflow SHALL share the VeloIQ framework's entity definitions only. It SHALL NOT read the definitions of an extension package into another project, and the framework's own specification SHALL NOT point to definitions outside it.

**Entity of another extension package**

- **WHEN** a requirement names an entity that only another extension package defines
- **THEN** validation fails

## Framework entities on the documentation site

The documentation site of a project SHALL show a page for each framework entity the project's specification points to, labelled as defined by the VeloIQ framework, and SHALL fill the data tables and links of requirements from it.

**Data table of a requirement**

- **WHEN** a reader opens a feature that points to a framework entity
- **THEN** the table shows the field's values, and the entity's name links to its page

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
