---
name: run-documentation-commands-without-network
type: features
capability: write-specifications-without-internet
stories:
- author-runs-documentation-commands-offline
data-not-applicable: documentation tooling; no stored data
---
## Purpose

The documentation commands run an OpenSpec tool that is installed with the framework, and never download it.

## ADDED Requirements

### Requirement: Run the shipped OpenSpec tool
The documentation commands SHALL run the pinned version of the OpenSpec tool shipped inside the framework package, with its licences, using the installed Node.js. They SHALL NOT download it or fall back to a download, and its usage statistics SHALL stay off. Without Node.js they SHALL say that Node.js is needed.

#### Scenario: Empty cache, no network
- **WHEN** an author validates a change with no internet access and an empty npm cache
- **THEN** the change is validated
