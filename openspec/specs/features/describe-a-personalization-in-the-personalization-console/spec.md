---
name: describe-a-personalization-in-the-personalization-console
type: feature
capability: personalization-console
data-not-applicable: drafts are not stored; a personalization is stored only by its
  own page
created: '2026-12-26'
created-in-version: unreleased
last-changed: '2026-12-27'
last-changed-in-version: unreleased
origin:
  changes:
  - describe-a-personalization-in-the-personalization-console
  - describe-screen-personalizations-in-the-personalization-console
  - describe-connection-and-access-personalizations-in-the-personalization-console
  - describe-veloiq-personalizations-for-questions
  epics:
  - administrators-personalize-by-describing-it
  - administrators-describe-screen-personalizations
  - administrators-describe-connections-and-access
  stories:
  - administrator-describes-a-personalization
  - administrator-describes-a-screen
  - administrator-describes-access-and-connections
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/draft_veloiq_personalizations.py::draft_dashboard_cell
  - backend/veloiq_framework/personalization_console/draft_veloiq_personalizations.py::draft_help_page
  - backend/veloiq_framework/personalization_console/draft_veloiq_personalizations.py::draft_portal
  - backend/veloiq_framework/personalization_console/draft_veloiq_personalizations.py::draft_role_access_policy
  - backend/veloiq_framework/personalization_console/draft_veloiq_personalizations.py::draft_saved_view
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::_ask_for_a_plan
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::change_item
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::describe_application_for_the_language_model
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::discard_plan
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::draft_item
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::draftable_providers
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::plan_content
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::plan_roll_back_steps
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::propose_plan
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::record_saved_element
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::unknown_names
  - backend/veloiq_framework/personalization_console/personalization_plan_api_router.py::require_personalization_administrator
  classes:
  - backend/veloiq_framework/personalization_console/personalization_drafting_contracts.py::PersonalizationLanguageModel
  - backend/veloiq_framework/personalization_console/personalization_plan_models.py::PersonalizationPlan
  components:
  - packages/ui/src/pages/personalization/DescribeWhatYouWantPanel.tsx::DescribeWhatYouWantPanel
  - packages/ui/src/pages/personalization/DescribeWhatYouWantPanel.tsx::discard
  - packages/ui/src/pages/personalization/DescribeWhatYouWantPanel.tsx::incompleteRef
  - packages/ui/src/pages/personalization/DescribeWhatYouWantPanel.tsx::propose
  - packages/ui/src/pages/personalization/DraftedElementBanner.tsx::DraftedElementBanner
  - packages/ui/src/pages/personalization/personalizationPlanData.ts::usePersonalizationDraft
implementation-status: implemented
implemented-in-version: unreleased
---
# features/describe-a-personalization-in-the-personalization-console Specification

## Purpose

Let an administrator of the Personalization Console write what they want in one sentence and get drafts to review.

## Requirements

### Requirement: Sentence box in the Personalization Console
The Personalization Console SHALL offer administrators a box named Describe the personalization to create, for the chosen model, module or the whole application.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Describe the personalization to create</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Warn the sales manager when an order exceeds the credit limit</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">1. Exception definition: orders over the credit limit</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">2. Action: notify the sales manager</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Propose</span> <span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Review draft 1</span></div>

#### Scenario: Administrator
- **WHEN** an administrator opens a model
- **THEN** the box is offered

#### Scenario: Other user
- **WHEN** a user without the Admin role opens a model
- **THEN** the box is not offered

### Requirement: Proposal of elements
For a sentence, the Personalization Console SHALL show a plan: an ordered list with, for each element, its type, a title, what it should do and which other items it needs. It SHALL use the element types that are licensed and can be drafted, name the types that are needed but cannot be drafted yet, and say when none fits.

The flow of a plan:

```mermaid
flowchart TD
    subgraph Plan
        A["Administrator describes what they want"] --> B["Language model proposes a plan"]
        B --> C["Console checks types, models and fields"]
        C --> D{"Administrator reviews the plan"}
        D -->|"Edit or remove items"| C
        D -->|"Reword the sentence and propose again"| A
    end
    subgraph Draft
        D -->|"Accept"| E["Next item whose needed items are saved"]
        E --> F["Draft it for its configuration page"]
        F --> G{"Draft names only real fields?"}
        G -->|"No"| H["Item marked until corrected"]
        H --> F
    end
    subgraph Approve
        G -->|"Yes"| I["Administrator opens and changes the draft"]
        I --> J{"Saves in the page?"}
        J -->|"No"| K["Nothing created, item stays unsaved"]
        K --> I
        J -->|"Yes"| L["Element takes effect, item marked saved"]
        L --> M{"Items left?"}
        M -->|"Yes"| E
        M -->|"No"| N["Plan finished"]
        K -->|"Leaves the console"| P["Plan shown as incomplete"]
        P --> Q{"Administrator decides"}
        Q -->|"Continue"| E
        Q -->|"Keep as it is"| N
        Q -->|"Roll back"| R["Console deletes the elements of the plan after confirmation"]
        R --> A
    end
```

#### Scenario: Two elements
- **WHEN** an administrator describes a warning for orders over the credit limit
- **THEN** the plan lists an Action and an Exception Definition that needs it

#### Scenario: Nothing fits
- **WHEN** no available element type can do what the sentence asks
- **THEN** the console says so and proposes nothing

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;font-size:.75rem"><b>Personalization Console › Describe what you want</b><div>Warn the sales manager when an order exceeds the credit limit</div><table style="border-collapse:collapse;margin:6px 0"><tr><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">#</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Type</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">What it should do</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Needs</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">State</td></tr><tr><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">1</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Action</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Notify the sales manager</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px"></td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Saved</td></tr><tr><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">2</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Exception definition</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Orders whose total is over the customer's credit limit</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">1</td><td style="border:1px solid var(--md-default-fg-color--lighter);padding:2px 8px">Draft ready</td></tr></table><span>Edit · Remove · Accept plan · Open draft</span></div>

### Requirement: What the language model is told
The language model SHALL receive the sentence, the models and fields the administrator may read, the element types that can be drafted with what each does, and the names of existing elements. It SHALL receive no record of the application and no secret.

#### Scenario: Request content
- **WHEN** a plan is requested
- **THEN** the request holds names and descriptions only

### Requirement: Only real types and fields
The Personalization Console SHALL check every plan and draft against the application, and SHALL mark an item that names an unknown type, model or field, without opening it until it is corrected.

#### Scenario: Invented field
- **WHEN** a draft names a field the model does not have
- **THEN** the item is marked with that field and is not opened

### Requirement: Review of the plan
The administrator SHALL be able to change what an item should do, remove items and ask for a new plan, and SHALL accept the plan before any draft is made. Removing an item SHALL mark the items that need it.

#### Scenario: Edited item
- **WHEN** an administrator changes an item and accepts the plan
- **THEN** the draft follows the changed text

### Requirement: Asking for a new plan
The same sentence box SHALL keep the sentence of the open plan, and the administrator SHALL reword it and press Propose again to get a new plan. Before it replaces a plan whose items were edited or removed, the console SHALL warn that those changes are lost. Elements already saved SHALL stay, and the language model SHALL be told about them so that the new plan does not propose them again.

#### Scenario: Reworded sentence
- **WHEN** an administrator rewords the sentence and presses Propose again
- **THEN** the new plan replaces the old one

#### Scenario: Saved element
- **WHEN** an element of the old plan was already saved
- **THEN** it stays, and the new plan does not propose it again

### Requirement: Types drafted from the first phase
The Personalization Console SHALL draft Business Rules, Journeys, Deterministic plans, Mechanisms, Exception Definitions and Actions from a description.

#### Scenario: Warning on a limit
- **WHEN** an administrator describes a warning for records that break a limit
- **THEN** the Personalization Console proposes an Exception Definition and an Action, each drafted

### Requirement: Drafts in dependency order
The Personalization Console SHALL draft the items of an accepted plan one at a time, each after the items it needs have been saved, using the AI assistance of its configuration page where the page has one, and with the names of the saved elements.

#### Scenario: Waiting item
- **WHEN** an item needs one that is not saved
- **THEN** it is shown as waiting and cannot be opened

### Requirement: Approval by saving
Each draft SHALL open in the configuration page of its type, where the administrator can change it, and SHALL take effect only when that administrator saves it there, with the validation and confirmations of that page. Accepting a plan SHALL create no element.

#### Scenario: Left without saving
- **WHEN** an administrator opens a draft and leaves
- **THEN** no element is created and the item stays unsaved

#### Scenario: Saved
- **WHEN** an administrator saves a draft
- **THEN** the plan marks the item as saved

#### Scenario: Exception definition
- **WHEN** a drafted Exception Definition is saved
- **THEN** it runs only after the confirmation its page already asks for

### Requirement: Unfinished plans are kept
The Personalization Console SHALL keep a plan and its drafts until every item is saved or removed or the administrator closes it, and SHALL let its administrator continue it. A plan with no saved element SHALL be deleted after 30 days; a plan with saved elements SHALL be kept until the administrator decides.

#### Scenario: Continue
- **WHEN** an administrator returns to the console with an unfinished plan
- **THEN** the plan is offered with the state of each item

### Requirement: Incomplete plans are made known
A plan with some items saved and others not SHALL be shown as incomplete, with how many are saved, which are missing and what each saved element does not do without them. The Personalization Console SHALL tell its administrator when they leave it with such a plan and each time they open it again, and SHALL offer Continue, Keep as it is and Roll back.

#### Scenario: One of two saved
- **WHEN** an administrator saves the Action and not the Exception Definition that would run it
- **THEN** the console shows the plan as incomplete, 1 of 2 saved, and says the Action is not run by anything from this plan

#### Scenario: Kept as it is
- **WHEN** the administrator chooses Keep as it is
- **THEN** the saved elements stay, the plan is closed and it is not announced again

### Requirement: Roll back of an incomplete plan
Roll back SHALL list the elements the plan created and, after the administrator confirms, SHALL delete them with the validation and permissions of their pages, in the reverse of the order they were saved. An element changed since it was saved, or used by an element outside the plan, SHALL be left and reported with the reason. The sentence SHALL then be offered to reword and propose again.

#### Scenario: Roll back
- **WHEN** an administrator confirms the roll back of a plan with one saved Action
- **THEN** the Action is deleted and the sentence is back in the box

#### Scenario: Element changed since
- **WHEN** a saved element was changed after the plan created it
- **THEN** it is not deleted and the console says why

### Requirement: Language model availability
The language model connection SHALL be the one an installed extension package registers; VeloIQ configures none of its own. Without a registered and configured connection the box SHALL say that one is required, and the rest of the Personalization Console SHALL work as before.

#### Scenario: No model
- **WHEN** no language model is configured
- **THEN** the box is disabled with that message

### Requirement: Discarding a plan
While no element of a plan is saved, the Personalization Console SHALL offer to discard the plan, after a confirmation, and SHALL keep the request in its box. Once an element is saved, the plan SHALL not be discarded.

#### Scenario: A plan not pursued
- **WHEN** an administrator discards a proposed plan and confirms
- **THEN** the plan is no longer shown and the request stays in the box

#### Scenario: Something saved
- **WHEN** an element of the plan is saved
- **THEN** discarding is not offered and Keep as it is and Roll back apply

### Requirement: Screen types drafted from a description
Describe what you want in the Personalization Console SHALL also draft, with the plan, draft and approval steps of its first phase, Page Configurations, Page Configuration Templates, dashboard cells, saved views, help pages and Journey steps. These drafts change only what pages show.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Describe what you want</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Show overdue orders on the dashboard</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">1. Dashboard cell: orders past their due date</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Propose</span> <span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Review draft 1</span></div>

#### Scenario: Drafted type
- **WHEN** a sentence needs one of these element types and it is licensed
- **THEN** it is proposed and opens drafted, and nothing is stored until it is saved in its page

### Requirement: Connection and access types drafted from a description
Describe what you want in the Personalization Console SHALL also draft, with the plan, draft and approval steps of its first phase, integration flows, API tools, portals, role access policies and sign-in providers. A draft SHALL hold no secret, and SHALL state what access or connection it would open before it is saved.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Describe what you want</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Let auditors read orders but change nothing</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">1. Role access policy: Auditor, read only on orders</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Propose</span> <span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Review draft 1</span></div>

#### Scenario: Drafted type
- **WHEN** a sentence needs one of these element types and it is licensed
- **THEN** it is proposed and opens drafted, and nothing is stored until it is saved in its page
