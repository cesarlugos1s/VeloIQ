## 1. Safe reading

- [x] 1.1 Size limit and tolerant JSON and YAML loading
- [x] 1.2 Bounded schema expansion
- [x] 1.3 List and describe as separate steps, in the importer, URL discovery and endpoints

## 2. Complete operations

- [x] 2.1 Request bodies of OpenAPI 3 and Swagger 2 with their content type
- [x] 2.2 Allowed values and full descriptions
- [x] 2.3 Warnings and suggestions
- [x] 2.4 Send bodies in their declared format

## 3. Screen

- [x] 3.1 Ask for details before import; show warnings and suggestions
- [x] 3.2 Translations in the `.po` and JSON catalogs

## 4. Verification

- [x] 4.1 Tests for each requirement
- [x] 4.2 Script that runs the vendor descriptions and reports failures, lost bodies, memory and time
- [x] 4.3 Rebuild `packages/ui`, run `veloiq generate` in an acceptance application and try the screen
- [x] 4.4 Add the `# spec:` markers, run `dev_tools/index_spec_code_markers.sh` and build the site
