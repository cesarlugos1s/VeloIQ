---
name: test-an-operation-from-the-registry
type: features
stories:
- admin-imports-operations-with-all-their-inputs
---
## Purpose

Let an administrator send an operation and see what comes back.

## ADDED Requirements

### Requirement: Send the body in its declared format
The system SHALL send the request body of an operation in the content type recorded with it, as JSON or form-encoded, both in a test and when a flow or a product calls the operation. An operation without a recorded content type SHALL be sent as JSON. For a content type it cannot send, the system SHALL not send the call and SHALL say why.
Data: Operation.parameters_schema, Operation.method

#### Scenario: Form-encoded call
- **WHEN** an operation recorded as form-encoded is called with a body
- **THEN** the body is sent form-encoded

#### Scenario: Multipart
- **WHEN** an operation recorded as multipart is tested
- **THEN** the call is not sent and the message says the content type is not supported
