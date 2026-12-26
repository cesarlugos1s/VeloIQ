---
name: check-the-health-of-personalizations-in-the-personalization-console
type: features
capability: personalization-console
stories:
- administrator-checks-personalization-health
data-not-applicable: findings are computed when asked for and not stored
---
## Purpose

Show in the Personalization Console which personalizations are broken, incomplete or never used.

## ADDED Requirements

### Requirement: Health view of the Personalization Console
The Personalization Console SHALL have a Health view that lists findings for the chosen model, module or whole application, each with its element, severity, explanation and a way to open the element.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Health</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Broken: rule &#x27;Credit limit&#x27; names a field that no longer exists</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Incomplete: exception definition &#x27;Late orders&#x27; has no action</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Idle: deterministic plan &#x27;Monthly sales&#x27; never ran</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Open</span></div>

#### Scenario: Finding
- **WHEN** an element has a finding
- **THEN** it is listed with its explanation and can be opened

#### Scenario: Nothing to report
- **WHEN** no element has a finding
- **THEN** the view says that no problem was found

### Requirement: Findings by element type
Each Personalization Element Type SHALL be able to report findings of the kinds broken reference, incomplete and never used, where never used means it has not run since it was created.

#### Scenario: Removed field
- **WHEN** an element names a model or field that no longer exists
- **THEN** it is listed as a broken reference

### Requirement: Read access and cost
The Health view SHALL show only findings of elements the user may read, SHALL change nothing, and SHALL be computed only when the view is opened.

#### Scenario: Explore view
- **WHEN** a user opens the Explore view
- **THEN** no finding is computed
