---
name: personalization-console
type: capabilities
stories:
- administrator-moves-personalizations-to-production
---
## Purpose

One place to see and grow what was personalized without code in an application, by model, by module and for the whole application.

## MODIFIED Requirements

### Requirement: No own change of personalizations
The Personalization Console SHALL list Personalization Elements and navigate to them. Creating, editing, copying and deleting a Personalization Element SHALL stay in the configuration page of its Personalization Element Type. The console SHALL store or delete an element itself only in an import, a restore or the roll back of a plan that the administrator confirms, with the validation and permissions of that page.

#### Scenario: Deleting a Personalization Element
- **WHEN** an administrator wants to delete a Personalization Element
- **THEN** the Personalization Console offers to open it, and the deletion is done in its configuration page
