---
name: ask-questions-about-personalizations-in-the-personalization-console
type: feature
capability: personalization-console
data-not-applicable: it reads what the console already lists and stores nothing of
  its own
created: '2026-12-27'
created-in-version: unreleased
last-changed: '2026-12-27'
last-changed-in-version: unreleased
origin:
  changes:
  - ask-about-personalizations-in-the-personalization-console
  - answer-personalization-questions-within-a-size-limit
  epics:
  - users-ask-what-the-application-does
  - questions-fit-the-language-model
  stories:
  - user-asks-what-happens-to-a-record
  - user-asks-about-a-large-application
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/answer_questions_about_personalizations.py::_ask_the_language_model
  - backend/veloiq_framework/personalization_console/answer_questions_about_personalizations.py::_leave_out_details_over_the_size_limit
  - backend/veloiq_framework/personalization_console/answer_questions_about_personalizations.py::answer_question_about_personalizations
  - backend/veloiq_framework/personalization_console/list_personalization_inventory.py::_details_of_elements
  - backend/veloiq_framework/personalization_console/list_personalization_inventory.py::list_personalization_inventory
  classes:
  - backend/veloiq_framework/personalization_console/personalization_element_provider.py::PersonalizationElementProvider
  components:
  - packages/ui/src/pages/personalization/AskAboutPersonalizations.tsx::AskAboutPersonalizations
  - packages/ui/src/pages/personalization/AskAboutPersonalizations.tsx::ask
implementation-status: implemented
implemented-in-version: unreleased
---
# features/ask-questions-about-personalizations-in-the-personalization-console Specification

## Purpose

Let users ask in the Personalization Console what the application does with a model, a module or as a whole, and read the answer there.

## Requirements

### Requirement: Question box for the chosen model, module or application
When a language model is available, the Personalization Console SHALL show a question box for the chosen model, module or whole application and SHALL show the answer under it, formatted, without loading images or offering links. Without an available language model it SHALL show no question box.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Sales order</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">What happens when an order is saved? &nbsp; <b>[Ask]</b></div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">2 business rules check it and 1 exception definition watches it.</div></div>

#### Scenario: Question
- **WHEN** a user asks what happens when a record is saved
- **THEN** the answer appears on the same page and names elements of that model

#### Scenario: Whole application
- **WHEN** a user asks on Whole application about an element attached to no model of the application
- **THEN** that element is part of what the answer is made from

#### Scenario: No language model
- **WHEN** no language model is available
- **THEN** no question box is shown

### Requirement: Answer from the inventory
The system SHALL answer with one language model call that receives the question and the type, name, status and details of each Personalization Element of the chosen model, module or whole application. The answer SHALL say when that information does not answer the question.

#### Scenario: Not covered by the inventory
- **WHEN** a user asks what an element does whose type gives no details
- **THEN** the answer says that only its type, name and status are known

### Requirement: Details of elements
A Personalization Element Type SHALL be able to give, for each of its elements, a plain text that says what the element does. The system SHALL ask for that text only when a user asks a question, and only for the elements the user may read. The text SHALL NOT hold secrets or records. When a type cannot give it, the system SHALL log the failure, answer from the rest and tell the language model that details are missing.

#### Scenario: Opening the console
- **WHEN** a user opens the console and asks nothing
- **THEN** no element type is asked for details

#### Scenario: A type fails
- **WHEN** one element type fails to give details
- **THEN** the question is still answered

### Requirement: Access of the asking user
The language model SHALL receive only the Personalization Elements the asking user may read in the Personalization Console.

#### Scenario: Restricted user
- **WHEN** a user without access to a model asks about it
- **THEN** nothing about it is sent or returned

### Requirement: Nothing is created by asking
Asking SHALL NOT create or change a Chat, a Sentence, a Deterministic Plan or any other stored data, and the language model SHALL be called only when the user asks.

#### Scenario: Opening the console
- **WHEN** a user opens the console and asks nothing
- **THEN** no language model call is made

### Requirement: Language model cannot be reached
When the language model call fails, the Personalization Console SHALL say that the question could not be answered and that the language model may need internet access, and the system SHALL log the failure once.

#### Scenario: No connection
- **WHEN** the language model cannot be reached
- **THEN** the message is shown under the question box and the question is kept

### Requirement: Size of the inventory
The system SHALL keep the inventory it sends with a question within a configurable number of characters. Over that number, it SHALL leave out the details of one Personalization Element Type at a time, starting with the type whose details have the most text, until the inventory fits or no details are left. It SHALL keep the type, name and status of every Personalization Element, and SHALL tell the language model which types have no details because of the size, so that the answer can suggest choosing a model or a module.

#### Scenario: Large application
- **WHEN** the details of the whole application are over the number
- **THEN** the question is answered with every name, without the details of the largest types

#### Scenario: Small inventory
- **WHEN** the inventory is within the number
- **THEN** it is sent with all its details
