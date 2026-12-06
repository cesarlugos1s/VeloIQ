---
name: read-specifications-on-documentation-site
type: capabilities
stories:
- reader-sees-which-element-is-shown
---
## Purpose

Let people read the specifications comfortably on the generated documentation site.

## ADDED Requirements

### Requirement: Reader knows what is being read
The documentation site SHALL keep the name of the specification element or change page being read in view.

#### Scenario: Long page
- **WHEN** a reader scrolls to the end of a long specification
- **THEN** its name is still visible
