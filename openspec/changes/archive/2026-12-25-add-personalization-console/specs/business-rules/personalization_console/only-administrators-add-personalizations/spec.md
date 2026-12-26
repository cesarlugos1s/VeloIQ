---
name: only-administrators-add-personalizations
type: business-rules
---
## Purpose

Keep the controls that change an application for administrators.

## ADDED Requirements

### Requirement: Add controls
The system SHALL show the add and edit controls of the Personalization Console only to users with the Admin role.

#### Scenario: User without the Admin role
- **WHEN** a user who does not have the Admin role views a group
- **THEN** no add button and no Edit action is shown

### Requirement: Access lane
The system SHALL show the Access lane only to users with the Admin role.

#### Scenario: Role access policies
- **WHEN** a user who does not have the Admin role views a model
- **THEN** no role access policy is listed or counted
