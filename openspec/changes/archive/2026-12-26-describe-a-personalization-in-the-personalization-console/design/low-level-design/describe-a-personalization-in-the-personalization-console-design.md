## Design

### Plan

- The console sends the sentence, the chosen model or module, the readable models and fields, the draftable types with a description each, and existing element names to the registered `PersonalizationLanguageModel` (from Advanced Development or IQVigilant).
- The answer is structured: items with `key`, `element_type_key`, `title`, `instruction`, `needs`. VeloIQ rejects unknown types, models and fields and cycles in `needs`.

### Draft

- Providers implement `draft_personalization(instruction, model_name, saved_elements)`, returning the draft content. Business Rules, Journeys, Deterministic plans and Mechanisms call the drafting their pages already have; Exception Definitions and Actions get new drafting in IQVigilant.
- The page is opened with the draft's identifier, not its content: `?draft=<id>`. It reads the draft, shows it as unsaved, and reports the saved element's key back.

### Stored data

- `PersonalizationPlan`: administrator, sentence, model or module, created at.
- `PersonalizationPlanItem`: plan, type key, title, instruction, needs, state, draft content, saved element key.
- Both are deleted when the plan is finished or closed, or after 30 days when nothing was saved. They hold no secret and are visible only to their administrator.

### Incomplete plans and roll back

- The plan keeps, per saved item, the element key and a fingerprint of the element as saved, to detect later changes.
- Providers implement `delete_personalization(element_key)` with the validation of their page, and report whether something else uses the element.

### Approval

- Saving in the element's page is the approval; its validation, permissions and confirmations apply unchanged.
