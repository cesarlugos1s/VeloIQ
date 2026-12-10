---
name: keep-the-history-of-specification-elements
type: capabilities
stories:
- author-removes-some-requirements-of-an-element
---
## Purpose

Keep a truthful record of when each specification element was introduced and what changed it.

## ADDED Requirements

### Requirement: History survives changes
The documentation workflow SHALL keep the history of a specification element for as long as the element exists.

#### Scenario: Element changed by several changes
- **WHEN** a reader opens an element that several changes have altered
- **THEN** its properties name all of them
