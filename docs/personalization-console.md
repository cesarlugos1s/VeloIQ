# Personalization Console

One page (`/personalization-console`) that lists what has been personalized without code for a model, a module or the whole
application, opens each item, and starts new ones. Administrators can add; other users see what they may read.

## Views

- **Explore:** models and modules on the left, one card per element type beside it, under the licence module group of the
  package that provides it. Cards start folded. Lists show name, models, modules and status. Open, Edit and a row click use a
  new tab.
- **Coverage:** a crosstab of models by element type.
- **Map:** a foldable section of Explore, for a chosen model or module: a chart with it in the centre, the module groups beside it and their
  element types beyond, with counts; User Interface types are on the right. Types with no element are left out. Clicking an
  element type opens its list below.

## Listing your own elements (extension packages)

Declare `personalization_element_providers` on your `VeloIQExtension`, with objects from
`veloiq_framework.personalization_console`:

- `PersonalizationElementProvider`: the type's key, label (msgid), lane, listing function, and optionally a creation address,
  licensed module, `administrators_only` and `module_group` (the msgid of the licence module group of the module).
- `PersonalizationElement`: one item, with its models (table names), modules, status and addresses.

A listing function is called on every load of the console and of each open list, so it must **only read stored data**: no
discovery, scanning or writing.

`code_set_protection_badges` declares protections that are set in code, shown as badges on a model.

## Language

Server texts follow the language of the screen: the app's `index.html` sets `window.__appLocale` to the language it loaded.
Apps created before this was added need that one line to match when their default language differs from the browser's.

## Describe what you want

Plans are stored in `veloiq_personalization_plan` and `veloiq_personalization_plan_item`. An application whose database is managed by Alembic (`veloiq db`) does not get them at startup: add `import veloiq_framework.personalization_console.personalization_plan_models` to `backend/alembic/env.py`, then run `veloiq db migrate -m "Add personalization plan tables"` and `veloiq db upgrade`.

Administrators get a sentence box in the Explore view. It works in three steps:

1. **Plan.** A language model turns the sentence into a list of elements with what each should do and needs.
   Edit or remove items, reword the sentence and propose again, then accept. Accepting creates nothing.
2. **Draft.** Each item opens drafted in the page of its type, after the items it needs are saved.
3. **Approve.** Saving in that page is the approval.

While nothing is saved, **Discard plan** removes it. A partly saved plan is shown as incomplete: continue it, keep it as it is, or roll it back. Rolling back
deletes what the plan created, except elements changed since or used elsewhere, which are reported.

The language model is the one an installed extension has configured (`personalization_language_model` on its
manifest). It receives names of models, fields, element types and elements, never records or secrets.

The console drafts the types whose page can show a draft. In VeloIQ these are dashboard cells, saved views, help pages, portals
and role access policies; extension packages add their own. Global search, named queries, banners, webhooks, access relations and
tenant schemas are listed but not drafted.

### Making a type draftable

Give its provider a `PersonalizationDraftingSupport`
(`personalization_console/personalization_drafting_contracts.py`): a description for the model, the drafting,
content, use and deletion functions. Its page loads the draft with `usePersonalizationDraft()` from
`@juicemantics/veloiq-ui` and calls `reportSaved(key)` after saving. The standard create page already does this.

## Move between environments

Administrators export the personalizations of a model, a module or the whole application into one JSON file, and import it in
another application. The preview shows each element as added, changed, unchanged or refused, and nothing changes before the
administrator confirms. Existing elements are overwritten only when selected. The file holds no secret.

In VeloIQ, help pages, saved views, dashboard cells, portals and role access policy entries can move. Elements are matched by a
key that is the same everywhere (a page key, a role name), never by a database identifier.

### Making a type movable

Give its provider a `PersonalizationTransferSupport`
(`personalization_console/personalization_transfer_contracts.py`):

- `export_personalization(element_key)` returns `(transfer_key, definition, model_names)`, or `None` when the element cannot move.
- `find_personalization(transfer_key)` returns the definition stored here, or `None`.
- `import_personalization(transfer_key, definition, context)` creates or overwrites it, with the validation of the type's page.

A definition holds no secret and no database identifier.

