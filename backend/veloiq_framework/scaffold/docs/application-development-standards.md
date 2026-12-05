# Development standards for applications built with the VeloIQ framework

These standards apply to every application developed with the VeloIQ framework, and to its extension packages. Follow them when
writing application code.

## Development rules

- **All database queries inside the logic of host applications use ORM object notation**, never relation foreign keys
  (`eid_from`, `eid_to`), and run through the existing `jm_execute_orm` function of the data management utils.
    - Code outside the host application's logic, such as database seeding, migration scripts and test cases, does not have to
      follow this rule.
- **Applications do not depend on internet access to start.**
    - Bundle the assets needed for core functionality (scripts, fonts, styles) with the app instead of loading them from a CDN.
    - Defer or lazy-load any feature that needs internet access until it is first used. If the connection fails at that point, show
      the user a message that the feature requires internet access. For a back-end feature, also log the event once in the
      back-end log.
- **Do no hard-coding the requirement does not explicitly ask for**, such as this:
    - `_possessive_pronouns = {'their', 'its', 'his', 'her', 'our', 'my', 'your'}`
    - Natural-language words come from the data sources built for them (synonym vocabularies, i18n catalogs or config). If a fix
      seems to need a hard-coded word, ask the requester.
- **Document functions with docstrings and add code comments** where they help maintenance.
- **Use explicit names** for modules, directories, programs, variables, constants, functions, methods, classes and instances.
  Never use generic short names such as `resource.py`, `virtual.py` or `registry.py`. For example, call a module that manages data
  source CRUD operations `manage_data_sources_crud.py`, not `sources.py`.
- **Everything is created in English:** models, their attributes and relations; all names in the code (including classes,
  methods, parameters, functions, helpers, variables and constants); docstrings, comments, documentation and automated tests. This
  holds even when the data is created in another language because that was requested.
- **Never change a back-end `api.py`:** it is overwritten by `veloiq generate`. Use the module's `custom_api.py`, creating it if it
  does not exist.
- **Never change a front-end file ending in `.gen.ts`:** it is a schema file overwritten by `veloiq generate`. Use a manual schema
  file in the module, creating it if it does not exist.
- **Use `jm_log()` for all logging**, with its existing message format. Do not create other ways of formatting those messages.
- **All texts are internationalized with `_()`**, including tabs, rendered text, button labels and texts inside plots and charts.
  Each has its translations in the `.po` message files and the JSON catalogs of the application, without duplicate entries. The
  VeloIQ framework and the extension packages provide their own standard translations.
- **Reuse the shared functions as much as possible:** `data_mgmt_utils.py`, `views_utils.py` and `i18n_utils.py` in
  `veloiq_framework.utils`, and the application's own extensions or overrides of them.

## Working with the requester

- **Ask when in doubt, do not guess.**
- **Ask with the question tool of the code assistant**, not in the middle of the text that shows the work. If there is no such tool,
  put the questions clearly separated at the end, with the valid options when possible.
- **For work in multiple stages, keep a progress tracker Artifact** that states the stages and the tasks of each one, and update it
  at least once per stage, or once per group of tasks within a stage.

## UI standards for config, builder and tool pages

- **Collapsible side panels.**
    - A page with left or right panels collapses them to a narrow column with an expand arrow and the panel's name written
      vertically.
    - Use `CollapsibleSidePanel`, `CollapsedSpine` and `useRememberedFlag` from `@juicemantics/veloiq-ui`, not local copies.
    - Each panel's state is remembered in the browser under its own storage key.
    - When one panel of a split is collapsed, the other fills the width.
- **Compact groups of controls.**
    - Boxes that group action buttons or status indicators use thin padding (about `2px 6px`). They keep a visible border or
      background so the grouping still reads.
    - This usually applies to sections and sub-sections of a page, and to grouped action buttons or status indicators.
- **Tight spacing.**
    - Page padding is `0 8px 8px`, with no extra space above the title.
    - Gaps between sections and cards are about 6px.
    - Row and column gutters are 8px.
    - Card headers use `minHeight: 28` and `padding: "0 8px"`. Card bodies use `padding: "4px 8px"`.
    - Page titles have a margin of `0 0 2px`.
    - Editors that fill the viewport use `calc(100vh - 56px)`.
- **Framework color scheme.**
    - Wrap every page root in `TonedPage` from `@juicemantics/veloiq-ui`, with the seed `module:<module_name>` (an extension package
      uses `module:<extension_name>`).
    - Titles, section headings, card borders and shadows then follow the scheme and base colour of the system configuration page,
      in light and dark mode.
    - Never hard-code colours for titles, headings, borders or shadows.
    - A header icon uses `color: "var(--jm-table-header-accent)"`.
    - Custom panels and toolbars take the classes `jm-panel-title`, `jm-panel-header`, `jm-toolbar-group` or `jm-panel-box`.
- **Standard view types whenever possible.**
    - Render tables and lists with `DynamicList`, not a bare AntD `Table`.
    - If the data is not a model, register a read-only non-model data resource in the module's `non_model_data_resources.py`.
    - Express row buttons as `RowActionDef` row actions.
    - Filter a list through its URL parameters (`filters[0][field]` and so on), not with custom code.
    - Table headers then take their colours from the framework's tone scope.
- **Translations.** New page text, resource labels and field labels go through `_()` and need entries in the `.po` catalogs and
  the JSON catalogs, without duplicates.
- External portal pages use **the same standard UI components** that the VeloIQ Dynamic Resource pages provide for model-based
  CRUD operations.

## Standard shared model and non-model CRUD UI components (view types)

Model and non-model data is shown and edited with the same reusable components (view types), in a configurable and standard way,
in both the main host application UI and the external portals UI. This includes the non-model pages that the VeloIQ framework and
its extension packages add to host applications. The goals are less custom code, easier maintenance and a consistent user
experience.

- **Non-model data** is any data shown in a page that does not come from an application model, such as JSON configuration files,
  configurable parameters, summary statistics or data from an external service.
- Non-model data is shown with **the same standard view types used for model data**, not with a separate set of components. The
  view types currently include:
    - table and editable table
    - list and editable list
    - totals-details and editable totals-details
    - image and image gallery
    - primary view of a single row
    - csv and editable csv
    - calendar
- With model and non-model data, **the standard reusable view types** let users:
    - show, add, change and delete rows.
    - add, change and delete relations to existing objects or to newly created objects.
    - page, search, sort columns and filter.
    - use the **Analyze** section, with the same charts and statistics as model-based lists and totals-details views.
    - change view types with the view type slider.
    - use light and dark mode.
- This applies to the main host application UI (for example, the configuration pages that maintain configurable parameters) and
  to the external portals UI.
- Non-model views can be placed in a cell of the **Views Grid** and **Sections Grid**, on the Dashboard and on model or non-model
  pages. Each cell is configurable in the cell configuration UI, and its configuration is saved in the views configuration JSON
  file, like model-based cells.
- **If no existing view type fits a need, first evaluate adding a new generic, reusable view type** before building a custom one
  for that case. A new generic view type has one shared implementation, built on what React and AntD already provide, whose
  behavior can change in one place without changing every page that uses it.

## View types in application code

- The only list of view types is the framework's catalog. **Never write a list of view type tokens** in a component, setting,
  validator, template or test fixture: use the catalog functions exported by `@juicemantics/veloiq-ui` (for example
  `getSelectableViewTypes`) or by `veloiq_framework.view_types`.
- Do not derive a view type from field names.
- Do not give a selector its own label for a view type: the label comes from the catalog (`getViewTypeLabel`).
- Non-model data reuses the view types used for model data and only adds new data sources to them.
- Adding a view type is a change to the VeloIQ framework, following its view type development standard.

## Specific custom user experiences

Dynamic Pages are model-oriented: CRUD plus analysis over records. External portal UIs are often **product experiences**, such as
a swipe deck, real-time chat, signup and onboarding, or a storefront checkout: task and conversion optimized flows with no
meaningful list or show equivalent. In those cases:

- Build them as VeloIQ custom pages, and decide case by case, inside each one, whether a standard reusable component can be used.
  For example:
    - Keep custom pages that contain lists for the best user experience, and use the standard components inside them wherever a
      list needs to add rows, or add relations to existing or newly created objects.
    - When an external portal needs an image gallery, use the standard clickable and filterable image gallery view type.
- Custom pages still use the standard shell (menu, color modes, i18n), so they look and behave like the rest of the application.
