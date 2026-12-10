---
name: select-shared-items-per-usage
type: features
capability: shared-connection-and-operation-registry
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Mark each shared API operation, webhook, job type, business rule and database connection as available to agents, to the hub, or to both.

## ADDED Requirements

### Requirement: Usage selection
The system SHALL keep the selection of the usages that may use a shared item in one central selection table of the VeloIQ Framework registry, with one row for each item and usage, and not as a copy of the item.
Data: UsageSelection.usage, UsageSelection.is_enabled

#### Scenario: Usage selection
- **WHEN** an operation is enabled for the hub only
- **THEN** hub flows list it and agent tool lists do not

### Requirement: One change, all usages
The system SHALL apply a change to a shared item to every usage that is enabled for it.

#### Scenario: One change, all usages
- **WHEN** a connection endpoint changes
- **THEN** every enabled usage uses the new endpoint

### Requirement: Usages and item kinds
The system SHALL let a shared item be enabled for each allowed usage, and SHALL apply this to each allowed kind of shared item.
Data: UsageSelection.item_kind, UsageSelection.item_id, UsageSelection.usage

#### Scenario: Usages and item kinds
- **WHEN** a curator enables a business rule set for the Integration Hub only
- **THEN** AI agents do not offer it

### Requirement: Usage is set on the connection's page
The system SHALL show, as a tab of the record page of a connection, one row for the connection and one for each of its operations and each usage, with a switch for each, SHALL show a usage that has no selection yet as off, and SHALL save a change at once.
Data: UsageSelection.usage, UsageSelection.is_enabled

#### Scenario: Enabling a usage
- **WHEN** an administrator enables the Integration Hub for an operation
- **THEN** the operation is available to flows and the choice is saved
