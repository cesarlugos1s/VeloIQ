---
page_keys: []
source-element: features/test-an-operation-from-the-registry
status: draft
screenshots: []
---
# Test an operation from the registry

Let an administrator run an operation from the registry with sample parameter values and see the response. Both IQVigilant and the hub use it.

## Operation test

The system SHALL let an administrator run an operation with the connection's authentication and sample values for its parameters, and SHALL show the status and the response.
Data: Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema
Relation: Connection > connection_has_operation > Operation

**Testing a read operation**

- **WHEN** an administrator runs a GET operation with sample values
- **THEN** the status and the response are shown

## Confirmation for write operations

The system SHALL ask the administrator to confirm before sending a test with the method POST, PUT, PATCH or DELETE, and SHALL show after it that data may have been created, replaced, updated or removed.
Data: Operation.method

**Testing a write operation**

- **WHEN** an administrator tests a POST operation
- **THEN** a confirmation is asked first and the result says that data may have been created

## Learn the output from a test

The system SHALL offer to record the response structure of a test as the output schema of the operation.
Data: Operation.response_schema

**Recording the output**

- **WHEN** an administrator accepts the offer after a successful test
- **THEN** the response schema of the operation is updated

## The same test in both products

The system SHALL offer the operation test through the shared components, so IQVigilant and the Integration Hub show the same inputs, the same confirmation for write methods and the same result.
Data: Operation.method

**Test in IQVigilant**

- **WHEN** an administrator tests an operation from IQVigilant's API tools
- **THEN** the same test panel as in the Integration Hub is used

## Send the body in its declared format

The system SHALL send the request body of an operation in the content type recorded with it, as JSON or form-encoded, both in a test and when a flow or a product calls the operation. An operation without a recorded content type SHALL be sent as JSON. For a content type it cannot send, the system SHALL not send the call and SHALL say why.
Data: Operation.parameters_schema, Operation.method

**Form-encoded call**

- **WHEN** an operation recorded as form-encoded is called with a body
- **THEN** the body is sent form-encoded

**Multipart**

- **WHEN** an operation recorded as multipart is tested
- **THEN** the call is not sent and the message says the content type is not supported

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
