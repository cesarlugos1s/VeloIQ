---
name: prioritize-specification-changes
type: capabilities
---
## Purpose

Let the team rank specification changes by urgency and see only the changes of the ranks it cares about.

## ADDED Requirements

### Requirement: Priority of a change
A change SHALL have exactly one Priority, one of critical, high, medium, low or very low, ordered from most to least urgent. The default Priority SHALL be high: a change that records none SHALL have Priority high.

#### Scenario: Change with no recorded Priority
- **WHEN** a change was created before Priorities existed
- **THEN** it validates and applies as before and has Priority high

### Requirement: Priority follows the change
The Priority of a change SHALL stay with the change from proposal to archive, and applying a change SHALL NOT alter it.

#### Scenario: Applied change
- **WHEN** a change with Priority high is applied
- **THEN** its archived folder still records Priority high
