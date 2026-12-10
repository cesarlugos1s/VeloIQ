---
name: import-from-a-listed-vendor-description
type: features
capability: shared-connection-and-operation-registry
stories:
- admin-reads-a-tool-without-an-empty-vendor-box
---
## MODIFIED Requirements

### Requirement: Listed vendors
The system SHALL ship a list of vendors with the address of each published API description. Where a new operation or tool is added, the operation import card SHALL let an administrator search it and choose one, which fills the address to read; on the page of an existing one it SHALL NOT offer the choice. It SHALL contact no vendor before the administrator asks to read the description.

#### Scenario: Choose a vendor
- **WHEN** an administrator chooses a vendor
- **THEN** the card holds its description address and nothing has been downloaded

#### Scenario: Existing tool
- **WHEN** an administrator opens the page of an existing tool
- **THEN** no vendor choice is shown

#### Scenario: No internet access
- **WHEN** the description of a chosen vendor cannot be reached
- **THEN** the message says that reading it needs access to that address and that a file can be supplied instead
