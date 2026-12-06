---
name: switch-documentation-site-colour-mode
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-switches-documentation-site-colours
data-not-applicable: layout of the generated documentation site; no stored data
---
## Purpose

A light and dark switch in the site header, starting from the preference of the reader's system and remembered by the browser.

## ADDED Requirements

### Requirement: Switch the colour mode
The site header SHALL have a control that switches between light and dark mode. The first mode SHALL follow the system preference, and the browser SHALL remember the reader's choice. The name bar, side panel controls and tables SHALL be legible in both modes.

#### Scenario: Remembered
- **WHEN** the reader chooses dark mode and opens another page
- **THEN** that page is dark
