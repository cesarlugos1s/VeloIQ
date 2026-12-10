---
name: import-from-a-listed-vendor-description
type: features
capability: shared-connection-and-operation-registry
data-not-applicable: a list of vendor addresses; what is imported follows the import requirements
stories:
- admin-imports-from-a-listed-vendor
---
## Purpose

Start an import from a vendor's own published description.

## ADDED Requirements

### Requirement: Listed vendors
The system SHALL ship a list of vendors with the address of each published API description, and the operation import card SHALL let an administrator search it and choose one, which fills the address to read. It SHALL contact no vendor before the administrator asks to read the description.

#### Scenario: Choose a vendor
- **WHEN** an administrator chooses a vendor
- **THEN** the card holds its description address and nothing has been downloaded

#### Scenario: No internet access
- **WHEN** the description of a chosen vendor cannot be reached
- **THEN** the message says that reading it needs access to that address and that a file can be supplied instead
