---
page_keys: []
source-element: features/import-and-record-api-operations
status: draft
screenshots: []
---
# Import and record api operations

Record operations by importing an OpenAPI description or by hand.

## Operation import

The system SHALL import operations from an OpenAPI description given as an address or an uploaded file, listing all its operations for the administrator to choose from, SHALL read the parameter and output schema of the operations the administrator chooses, and SHALL allow operations to be added by hand with method, path and parameter and output schema.
Data: Operation.name, Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema, Operation.source, Operation.description
Relation: Connection > connection_has_operation > Operation

**Operation import**

- **WHEN** an OpenAPI file is imported
- **THEN** its chosen operations are recorded under the connection with their schemas

## Fallback to URL discovery

The system SHALL treat an address that is not an OpenAPI description as the URL of a single endpoint and discover the operation from it.
Data: Operation.source

**Fallback**

- **WHEN** an administrator gives an address that is not an OpenAPI description
- **THEN** the operation is discovered from that URL and shown for review

## Every request body is recorded

The system SHALL record the request body of an imported operation however the description declares it: an OpenAPI 3 request body of any content type, and a Swagger 2 body or form parameter. It SHALL record the content type with the body, preferring JSON when several are declared.
Data: Operation.parameters_schema

**Swagger 2 body**

- **WHEN** an operation of a Swagger 2 description declares a body parameter
- **THEN** the recorded operation has that body

**Form-encoded body**

- **WHEN** an operation declares only a form-encoded body
- **THEN** the recorded operation has the body and says it is form-encoded

## Allowed values and full descriptions are kept

The system SHALL record the allowed values a description gives for a parameter, and SHALL take the description of an operation from its full description, using its summary only when there is none.
Data: Operation.parameters_schema, Operation.description

**Parameter with allowed values**

- **WHEN** a query parameter allows only open and closed
- **THEN** the recorded parameter lists those two values

## Read what vendors publish

The system SHALL read a YAML description that holds dates or a lone equals sign as ordinary text, and SHALL NOT fail the whole description because one operation cannot be read.
Data: Operation.name

**Date in an example**

- **WHEN** a YAML description has an unquoted date in an example
- **THEN** its operations are listed

## Say what was left out

The system SHALL show the administrator, with the list of operations, each thing that was left out or shortened and why, including an operation that could not be read, a schema that was cut short and a reference to another file, and SHALL say why when no operation was found.
Data: Operation.name

**Reference to another file**

- **WHEN** a path of a description refers to another file
- **THEN** the preview says that path was not read

## Suggest the server address and the authentication

The system SHALL show the server address and the authentication choices a description declares as suggestions for the connection, SHALL name a declared authentication the registry does not support, and SHALL NOT change a connection without the administrator's confirmation.
Data: RestConnectionSettings.base_url, RestConnectionSettings.authentication

**Unsupported authentication**

- **WHEN** a description declares only OAuth with a user's consent
- **THEN** the preview says the registry does not support it

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
