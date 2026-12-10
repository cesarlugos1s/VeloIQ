---
name: import-from-a-listed-vendor-description
type: features
capability: shared-connection-and-operation-registry
stories:
- admin-sees-that-a-description-is-being-read
---
## ADDED Requirements

### Requirement: Reading and listing a description
While a description is being read, the operation import card SHALL say so and that a large one can take a minute. It SHALL list the operations without an analysis section.

#### Scenario: Large description
- **WHEN** an administrator reads a description with thousands of operations
- **THEN** the card says it is being read, and then lists the operations at full width
