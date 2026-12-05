---
name: accept-declared-existing-names-in-entity-definitions
type: features
capability: specify-software-with-data-it-already-has
stories:
- author-specifies-existing-names
data-not-applicable: validation settings of the documentation workflow; no stored
  data
---
## Purpose

Let a project declare the names that already exist in its code, so validation accepts them.

## ADDED Requirements

### Requirement: Declare existing names
A project SHALL declare existing relation and field names in the `[documentation]` table of its `veloiq.toml`, in the list `existing_names`, each entry written as `Entity.name`. Without the setting no name is declared.

#### Scenario: No setting
- **WHEN** a project has no `existing_names`
- **THEN** its changes are validated as before

### Requirement: Accept a declared name
Validation SHALL NOT apply the naming conventions to a declared relation or field of the declared entity. A declared relation covers its `_reverse` side on the object entity. Every other check SHALL still apply to it, such as cardinalities, references from requirements and the other side of the relation.

#### Scenario: Declared relation
- **WHEN** `Comment.refers_to_object` is declared and the entity `Comment` lists that relation
- **THEN** validation accepts the name, and a requirement can point to it with a `Relation:` line

#### Scenario: Same name on another entity
- **WHEN** an entity that is not in the declaration lists a relation with that name
- **THEN** validation rejects the name

### Requirement: Report a wrong declaration
Validation SHALL fail, naming the entry, when an entry of `existing_names` is not `Entity.name`, or when it names an entity that has an entity definition which lists no such relation or field.

#### Scenario: Misspelled name
- **WHEN** an entry names a relation its entity does not list
- **THEN** validation fails and names the entry
