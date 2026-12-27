---
name: describe-a-personalization-in-the-personalization-console
type: feature
capability: personalization-console
data-not-applicable: drafts are not stored; a personalization is stored only by its
  own page
created: '2026-12-26'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - describe-a-personalization-in-the-personalization-console
  - describe-screen-personalizations-in-the-personalization-console
  - describe-connection-and-access-personalizations-in-the-personalization-console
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

## MODIFIED Requirements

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
