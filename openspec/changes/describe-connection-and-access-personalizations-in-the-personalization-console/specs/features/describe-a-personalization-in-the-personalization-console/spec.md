---
name: describe-a-personalization-in-the-personalization-console
type: features
capability: personalization-console
stories:
- administrator-describes-access-and-connections
data-not-applicable: drafts are not stored; a personalization is stored only by its
  own page
---
## Purpose

Let an administrator of the Personalization Console write what they want in one sentence and get drafts to review.

## ADDED Requirements

### Requirement: Connection and access types drafted from a description
Describe what you want in the Personalization Console SHALL also draft, with the plan, draft and approval steps of its first phase, integration flows, API tools, portals, role access policies and sign-in providers. A draft SHALL hold no secret, and SHALL state what access or connection it would open before it is saved.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Describe what you want</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Let auditors read orders but change nothing</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">1. Role access policy: Auditor, read only on orders</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Propose</span> <span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Review draft 1</span></div>

#### Scenario: Drafted type
- **WHEN** a sentence needs one of these element types and it is licensed
- **THEN** it is proposed and opens drafted, and nothing is stored until it is saved in its page
