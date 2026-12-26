---
name: describe-a-personalization-in-the-personalization-console
type: features
capability: personalization-console
stories:
- administrator-describes-a-screen
data-not-applicable: drafts are not stored; a personalization is stored only by its
  own page
---
## Purpose

Let an administrator of the Personalization Console write what they want in one sentence and get drafts to review.

## ADDED Requirements

### Requirement: Screen types drafted from a description
Describe what you want in the Personalization Console SHALL also draft, with the plan, draft and approval steps of its first phase, Page Configurations, Page Configuration Templates, dashboard cells, saved views, help pages and Journey steps. These drafts change only what pages show.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Describe what you want</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Show overdue orders on the dashboard</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">1. Dashboard cell: orders past their due date</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Propose</span> <span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Review draft 1</span></div>

#### Scenario: Drafted type
- **WHEN** a sentence needs one of these element types and it is licensed
- **THEN** it is proposed and opens drafted, and nothing is stored until it is saved in its page
