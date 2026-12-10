---
name: add-operations-from-api-candidates
type: features
capability: shared-connection-and-operation-registry
stories:
- admin-adds-an-api-candidate-to-the-registry
---
## Purpose

Record common API operations from a catalog shipped with the framework.

## ADDED Requirements

### Requirement: Shipped catalog
The system SHALL ship a catalog of API candidates with the framework, readable without internet access, and SHALL list them with filtering by category and search by name and description. A candidate SHALL hold no secret.
Data: Operation.name, Operation.method, Operation.path, Operation.parameters_schema

#### Scenario: Offline
- **WHEN** an administrator lists the candidates without internet access
- **THEN** all of them are shown

### Requirement: Add a candidate as an operation
The system SHALL record a chosen candidate as an operation on a connection the administrator chooses or creates, with the candidate's inputs. A new connection SHALL take the candidate's address and authentication type. An operation of the same name on that connection SHALL be kept unchanged.
Data: Connection.name, Operation.name, Operation.method, Operation.path

#### Scenario: Added twice
- **WHEN** a candidate is added to a connection that already has it
- **THEN** the operation is kept as it is and the administrator is told

### Requirement: Tenant addresses are filled in first
The system SHALL NOT call through a connection whose address still holds a placeholder of a candidate, and SHALL say which part to fill in.
Data: Connection.name

#### Scenario: Placeholder address
- **WHEN** an operation is tested on a connection whose address still holds a placeholder
- **THEN** nothing is sent and the message names the placeholder

### Requirement: Candidates in the import wizard
The operation import wizard SHALL offer the candidates as a source, beside a description and a single address, and SHALL let several be chosen at once.
Data: Operation.name

#### Scenario: Several candidates
- **WHEN** an administrator chooses three candidates in the wizard
- **THEN** three operations are recorded
