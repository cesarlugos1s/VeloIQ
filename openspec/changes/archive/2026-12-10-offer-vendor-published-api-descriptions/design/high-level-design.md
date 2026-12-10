## Overview

A data file of vendor addresses and a choice list on the shared import card.

## Components and interfaces

- `shared_connection_registry/shipped_vendor_descriptions.json`: `name` and `address` of each vendor, in the package data.
- `connection_registry_router.py`: `GET /registry/vendor-descriptions` for administrators.
- `OperationImportCard.tsx`: a searchable choice that fills the address field; hidden when the list cannot be read.
- `dev_tools/check_vendor_description_addresses.py`: asks each address for its first byte and reports the ones that fail.
- Reading, listing, searching and importing are the existing import.

## Decisions

- **Addresses, not copies:** nothing of a vendor is republished and the content is current.
- **No version pinning** beyond what the vendor's address gives.
