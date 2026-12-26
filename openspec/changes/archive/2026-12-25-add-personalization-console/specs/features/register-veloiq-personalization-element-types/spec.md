---
name: register-veloiq-personalization-element-types
type: features
capability: personalization-console
stories:
- administrator-manages-veloiq-personalizations
data-not-applicable: The rows are non-model data built when requested from the registered
  providers; no model is added or changed
---
## Purpose

List in the Personalization Console what the VeloIQ framework itself lets an administrator personalize.

## ADDED Requirements

### Requirement: VeloIQ types
The VeloIQ framework SHALL register providers for: dashboard cells, global search entries, saved views, named queries, banners, help pages, role access policies and portals.

#### Scenario: Application without extensions
- **WHEN** an application has no extension package
- **THEN** the Personalization Console lists these types

### Requirement: Types without an in-application creation page
A VeloIQ type with no configuration page in the running application, such as global search entries, named queries outside development and banners, SHALL be listed with no add button.

#### Scenario: Global search
- **WHEN** an administrator views the global search group of a model
- **THEN** the entries are listed and no add button is shown

### Requirement: Role access policies
Role access policies SHALL be listed for each model or module they name, and their groups SHALL be visible to administrators only.

#### Scenario: Policy on a module
- **WHEN** a policy names a whole module
- **THEN** it is listed on that module

### Requirement: Platform settings
The whole application scope SHALL link to the System Configuration page, and SHALL NOT list each setting as a Personalization Element.

#### Scenario: Opening platform settings
- **WHEN** an administrator follows the link
- **THEN** the System Configuration page opens
