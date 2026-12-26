---
name: ask-about-personalizations-of-the-personalization-console-in-chat
type: features
capability: personalization-console
stories:
- user-asks-what-happens-to-a-record
data-not-applicable: it reads what the console already lists and stores nothing of
  its own
---
## Purpose

Let users ask the chat what the application does with a model, answered from the inventory of the Personalization Console.

## ADDED Requirements

### Requirement: Inventory as a read-only tool
The system SHALL offer the inventory of the Personalization Console as a read-only API tool that lists the Personalization Elements of a model, module or the whole application. The tool SHALL be enabled by default for every role.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Ask in chat</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">What happens when an order is saved?</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">2 business rules check it, 1 exception definition watches it, 1 integration flow writes to it.</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Ask about this model</span></div>

#### Scenario: Question
- **WHEN** a user asks the chat what happens when a record is saved
- **THEN** the answer names the elements of that model

### Requirement: Access of the asking user
The tool SHALL return only what the asking user may read in the Personalization Console.

#### Scenario: Restricted user
- **WHEN** a user without access to a model asks about it
- **THEN** nothing about it is returned

### Requirement: Ask from the Personalization Console
When a chat is installed, the Personalization Console SHALL offer to ask about the chosen model or module; without one it SHALL show no such control.

#### Scenario: No chat
- **WHEN** no chat is installed
- **THEN** no control is shown
