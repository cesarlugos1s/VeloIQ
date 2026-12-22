---
name: import-from-a-listed-vendor-description
type: feature
capability: shared-connection-and-operation-registry
data-not-applicable: a list of vendor addresses; what is imported follows the import
  requirements
created: '2026-12-10'
created-in-version: v0.9.10
last-changed: '2026-12-10'
last-changed-in-version: v0.9.10
origin:
  changes:
  - offer-vendor-published-api-descriptions
  - offer-vendors-only-when-adding
  - keep-the-import-list-readable-while-and-after-reading
  epics:
  - connect-common-services-from-their-own-descriptions
  - vendor-choice-does-not-look-like-a-field-of-a-record
  - listing-a-large-description-is-understandable
  stories:
  - admin-imports-from-a-listed-vendor
  - admin-reads-a-tool-without-an-empty-vendor-box
  - admin-sees-that-a-description-is-being-read
implemented-by:
  functions:
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::read_vendor_descriptions
  - backend/veloiq_framework/shared_connection_registry/shipped_api_candidate_catalog.py::list_vendor_descriptions
  components:
  - packages/ui/src/components/OperationInterface/OperationImportCard.tsx::DISCOVERED_OPERATIONS_MODEL
  - packages/ui/src/components/OperationInterface/OperationImportCard.tsx::OperationImportCard
implementation-status: implemented
implemented-in-version: unreleased
---
# features/import-from-a-listed-vendor-description Specification

## Purpose

Start an import from a vendor's own published description.

## Requirements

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

### Requirement: Reading and listing a description
While a description is being read, the operation import card SHALL say so and that a large one can take a minute. It SHALL list the operations without an analysis section.

#### Scenario: Large description
- **WHEN** an administrator reads a description with thousands of operations
- **THEN** the card says it is being read, and then lists the operations at full width
