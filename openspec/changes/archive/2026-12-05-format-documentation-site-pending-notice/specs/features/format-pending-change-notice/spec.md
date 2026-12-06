---
name: format-pending-change-notice
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-sees-pending-notice
data-not-applicable: pages of the generated documentation site; no stored data
---
## Purpose

The pending notice is shown as a warning box.

## ADDED Requirements

### Requirement: Pending notice as a warning
The pages of a pending change that carry the pending notice SHALL show it as a warning box.

#### Scenario: Proposal
- **WHEN** a reader opens the proposal of a pending change
- **THEN** a warning box says the change is not applied
