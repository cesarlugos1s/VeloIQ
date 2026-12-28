# Personalization Console

One page (`/personalization-console`) that lists what has been personalized without code for a model, a module or the whole
application, opens each item, and starts new ones. Administrators can add; other users see what they may read.

## Views

- **Explore:** models and modules on the left, one card per element type beside it, under the licence module group of the
  package that provides it. Cards start folded. Lists show name, models, modules and status. Open, Edit and a row click use a
  new tab.
- **Coverage:** a crosstab of models by element type.
- **Map:** a foldable section of Explore, for a chosen model or module: a chart drawn from top to bottom with it in the centre, the module groups above and
  below it and their element types beyond, with counts; User Interface types are at the top. Types with no element are left
  out. The section scrolls sideways on a narrow page. Clicking an element type opens its list below.

## Listing your own elements (extension packages)

Declare `personalization_element_providers` on your `VeloIQExtension`, with objects from
`veloiq_framework.personalization_console`:

- `PersonalizationElementProvider`: the type's key, label (msgid), lane, listing function, and optionally a creation address,
  licensed module, `administrators_only` and `module_group` (the msgid of the licence module group of the module).
- `PersonalizationElement`: one item, with its models (table names), modules, status and addresses.

A listing function is called on every load of the console and of each open list, so it must **only read stored data**: no
discovery, scanning or writing.

`code_set_protection_badges` declares protections that are set in code, shown as badges on a model.

## Ask a question

With a language model available (the one **Describe the personalization to create** uses), a chosen model or module, and the whole
application, have a question box, for every user. `POST /api/veloiq/personalization-console/question` sends the question and
the type, name, status and details of the elements the user may read to the model, once. No chat, sentence or plan is created
and nothing is stored. Each question costs language model tokens; the whole application costs the most.
The answer is shown formatted from Markdown; images and links in it are not loaded or offered.

These element types are described to the model; the others are answered by name and status:

| Package | Element types |
|---|---|
| VeloIQ | Dashboard cells, saved views, named queries, role access policies |
| IQVigilant | Answers, Exception Definitions, Actions, Mechanisms, deterministic plans, API tools, Vigilant process types |
| Advanced Development | Journeys, Journey steps, Business Rules, Page Configurations and their templates, webhooks, data import mappings |
| Integration Hub | Integration flows, catalog flows |

Definitions are sent as stored, including filter values written in views, cells and queries. Credentials, result rows and
imported files are not sent.

To give the details of your elements, set `describe_personalization_elements` on your `PersonalizationElementProvider`:
`(context, element_keys)` returns `{element_key: text}`. It is called only when a question is asked. The text must hold no
secret and no record, and only what `context.user` may read. A type without it is answered by name and status.

The inventory sent with a question is kept within `question_inventory_max_characters` (section `[personalization_console]` of
`jm_config.ini`, 400000 by default). Over it, the details of the types with the most text are left out; choosing a model or a
module sends less.

## Language

Server texts follow the language of the screen: the app's `index.html` sets `window.__appLocale` to the language it loaded.
Apps created before this was added need that one line to match when their default language differs from the browser's.

## Describe the personalization to create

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

## History and restore

Each time a personalization is created, changed or deleted, a revision is kept: what it was, who changed it, when, and
whether a language model drafted it. No secret is kept. Administrators use **History** on an element, or **Changed and deleted
elements** for the chosen model, module or application, compare a revision with the current element and restore it.

- The latest 50 revisions of each element are kept; change it in System Configuration (`personalization_revisions_kept`).
- A restore stores the element as its own page does and is itself a revision. It is refused when the revision names a field that
  no longer exists.
- The first change after installing this keeps what the element was before.
- VeloIQ records help pages, saved views, dashboard cells, portals and role access policy entries. Extension packages record their
  Business Rules, Journeys, Page Configurations and templates, Actions, Exception Definitions, Deterministic plans, API tools,
  integration flows and sign-in providers. Journey steps are part of their journey's history. No
  history is kept for global search entries, named queries, banners, webhooks, Data import mappings, answered questions,
  Mechanisms, Vigilant process types, Catalog flows,
  access relations or tenant schemas, and Actions and Exception Definitions that use Mechanisms have no History action.
- Changes made by editing files or the database outside the application are not recorded.
- An Alembic-managed application needs the table `veloiq_personalization_revision`: with the plan models imported in
  `backend/alembic/env.py`, run `veloiq db migrate -m "Add personalization revisions"` and `veloiq db upgrade`.
  **Read the generated migration before upgrading.** An `env.py` that does not import every framework model makes the migration
  drop their tables, with their data. Compare its imports with `veloiq_framework/alembic_scaffold/env.py`, in particular
  `veloiq_framework.shared_connection_registry.connection_registry_models`, and delete any `drop_table` you did not intend. `veloiq db migrate` removes drops of `veloiq_*` tables itself and says so.

A package records its own types by calling `record_personalization_change(element_type_key, key, before, after, name,
model_names)` of `personalization_console/record_personalization_revisions.py` where it saves them. Restoring uses the type's
`PersonalizationTransferSupport`, or its `restore_personalization` where an import would refuse.
