# API candidates and vendor descriptions

Two ways to add operations of common services to the shared connection registry without describing them by hand. Both are on the
**new operation** page of the registry, and every product built on the framework can use what they record.

## API candidates

Ready-made operations shipped with the framework: free public services, and the common objects of SAP S/4HANA, Oracle Fusion,
Microsoft Dynamics 365, Salesforce and Odoo. They need no internet access to be listed.

1. Select **Browse API candidates**, select several, and choose **Add Selected**.
2. Each goes to the connection chosen in the form, or else to a connection named for its service, created when missing. An operation
   that connection already has is kept unchanged.
3. For a tenant product, fill in the parts in braces (`{your-instance}`, the token address and client identifier of OAuth, or the
   user name) and add the secrets. Until then the connection is not called, and the message names what is missing.
4. As for every operation, choose which products may use it.

Code can use `veloiq_framework.shared_connection_registry.shipped_api_candidate_catalog`: `list_api_candidates()` and
`record_api_candidates()`.

## Vendor descriptions

Where a new operation or tool is added, the **Vendor description** list of the import card fills in the address where a vendor publishes the OpenAPI description of its API.
**Discover / Import** then reads it, and you search and choose operations as with any description.

Only the addresses are shipped, never the vendors' files. Reading one needs access to that address; without it, download the file
elsewhere and upload it.

## Maintaining the lists

- Candidates: `backend/veloiq_framework/shared_connection_registry/shipped_api_candidates.json`. Never put a secret there.
- Vendors: `shipped_vendor_descriptions.json` beside it. Check the addresses with
  `python -I dev_tools/check_vendor_description_addresses.py`.
