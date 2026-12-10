---
name: point-to-framework-entity-definitions
type: features
capability: build-specifications-on-framework-data
stories:
- author-points-to-framework-data-from-another-specification
data-not-applicable: validation and documentation site of the documentation workflow;
  no stored data
---
## Purpose

Let a specification outside the VeloIQ framework point to the framework's entity definitions.

## ADDED Requirements

### Requirement: Framework definitions travel with the package
The VeloIQ framework package SHALL carry the entity definitions of the framework's specification, of the same version as the package. The documentation workflow SHALL read them from the installed framework, without a network connection and without a path set by the project. An installation from the framework's repository SHALL use the repository's current definitions.

#### Scenario: Installed from a package
- **WHEN** a project validates a change on a computer that has only the installed framework package
- **THEN** the framework's entity definitions are available

#### Scenario: Carried definitions are out of date
- **WHEN** the definitions carried by the package differ from those of the framework's specification
- **THEN** the framework's automated tests fail

### Requirement: Point to framework data
Validation SHALL accept in a project outside the VeloIQ framework a `Data:` or `Relation:` line that names a framework entity, and SHALL check its fields and relations as it does for the project's own entities.

#### Scenario: Field of a framework entity
- **WHEN** a requirement has a `Data:` line naming a field the framework entity has
- **THEN** validation accepts it

#### Scenario: Unknown field
- **WHEN** a requirement names a field the framework entity does not have
- **THEN** validation fails and names the entity and the field

### Requirement: Relations with framework entities
A project SHALL be able to declare a relation between its own entity and a framework entity in its own entity definition alone, and validation SHALL NOT require the framework's definition to list the other side. A `Relation:` line SHALL be accepted when either entity of the relation lists it.

#### Scenario: Only the project lists the relation
- **WHEN** an extension package's entity lists its relation to a framework entity
- **THEN** validation passes without a change to the framework

#### Scenario: Line written from the framework entity's side
- **WHEN** a `Relation:` line has the framework entity as subject and only the project's entity lists the `_reverse` side
- **THEN** validation accepts the line

### Requirement: No copies of framework entities
Validation SHALL fail, naming the entity, when a change of a project outside the VeloIQ framework adds or modifies an entity definition with the name of a framework entity. A change that removes such a definition SHALL be accepted. Until it is removed, the project's own definition SHALL be the one used.

#### Scenario: New copy
- **WHEN** a change adds an entity definition whose name the framework already defines
- **THEN** validation fails and names the entity

#### Scenario: Removing an old copy
- **WHEN** a change removes the project's copy of a framework entity
- **THEN** validation accepts it, and the project's requirements point to the framework's definition

### Requirement: Only the framework's definitions are shared
The documentation workflow SHALL share the VeloIQ framework's entity definitions only. It SHALL NOT read the definitions of an extension package into another project, and the framework's own specification SHALL NOT point to definitions outside it.

#### Scenario: Entity of another extension package
- **WHEN** a requirement names an entity that only another extension package defines
- **THEN** validation fails

### Requirement: Framework entities on the documentation site
The documentation site of a project SHALL show a page for each framework entity the project's specification points to, labelled as defined by the VeloIQ framework, and SHALL fill the data tables and links of requirements from it.

#### Scenario: Data table of a requirement
- **WHEN** a reader opens a feature that points to a framework entity
- **THEN** the table shows the field's values, and the entity's name links to its page
