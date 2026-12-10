## Why

The shipped API candidates cover a few dozen operations. Many vendors publish a description of their whole API, which the importer reads, but an administrator has to find its address.

## What Changes

- The framework ships a list of vendor names and the addresses where each vendor publishes its description: 22 that were tried with the importer.
- The operation import card offers them; choosing one fills the address, and the usual list, search and import follow.
- A developer tool reports addresses that stopped answering.

## Capabilities

### New Capabilities

- `features/import-from-a-listed-vendor-description`

### Modified Capabilities

None.

## Impact

- VeloIQ framework: a data file, an endpoint and the shared import card, which IQVigilant's API tool page also uses.
- Only addresses are shipped, never the vendors' files.
- Reading a description needs access to the vendor's address; nothing is contacted before a vendor is chosen and read.
