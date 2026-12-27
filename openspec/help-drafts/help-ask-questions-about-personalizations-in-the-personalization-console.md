---
page_keys: []
source-element: features/ask-questions-about-personalizations-in-the-personalization-console
status: draft
screenshots: []
---
# Ask questions about personalizations in the personalization console

Let users ask in the Personalization Console what the application does with a model, a module or as a whole, and read the answer there.

## Question box for the chosen model, module or application

When a language model is available, the Personalization Console SHALL show a question box for the chosen model, module or whole application and SHALL show the answer under it, formatted, without loading images or offering links. Without an available language model it SHALL show no question box.

**Question**

- **WHEN** a user asks what happens when a record is saved
- **THEN** the answer appears on the same page and names elements of that model

**Whole application**

- **WHEN** a user asks on Whole application about an element attached to no model of the application
- **THEN** that element is part of what the answer is made from

**No language model**

- **WHEN** no language model is available
- **THEN** no question box is shown

## Answer from the inventory

The system SHALL answer with one language model call that receives the question and the type, name, status and details of each Personalization Element of the chosen model, module or whole application. The answer SHALL say when that information does not answer the question.

**Not covered by the inventory**

- **WHEN** a user asks what an element does whose type gives no details
- **THEN** the answer says that only its type, name and status are known

## Details of elements

A Personalization Element Type SHALL be able to give, for each of its elements, a plain text that says what the element does. The system SHALL ask for that text only when a user asks a question, and only for the elements the user may read. The text SHALL NOT hold secrets or records. When a type cannot give it, the system SHALL log the failure, answer from the rest and tell the language model that details are missing.

**Opening the console**

- **WHEN** a user opens the console and asks nothing
- **THEN** no element type is asked for details

**A type fails**

- **WHEN** one element type fails to give details
- **THEN** the question is still answered

## Access of the asking user

The language model SHALL receive only the Personalization Elements the asking user may read in the Personalization Console.

**Restricted user**

- **WHEN** a user without access to a model asks about it
- **THEN** nothing about it is sent or returned

## Nothing is created by asking

Asking SHALL NOT create or change a Chat, a Sentence, a Deterministic Plan or any other stored data, and the language model SHALL be called only when the user asks.

**Opening the console**

- **WHEN** a user opens the console and asks nothing
- **THEN** no language model call is made

## Language model cannot be reached

When the language model call fails, the Personalization Console SHALL say that the question could not be answered and that the language model may need internet access, and the system SHALL log the failure once.

**No connection**

- **WHEN** the language model cannot be reached
- **THEN** the message is shown under the question box and the question is kept

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->
