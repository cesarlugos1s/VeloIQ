# Changelog

All notable changes to **veloiq-framework** and **@juicemantics/veloiq-ui** are documented here.

## [Unreleased]

### Added

- **History and restore in the Personalization Console** — each creation, change and deletion of a personalization keeps a
  revision, which an administrator compares and restores; extension packages record their own element types. The number kept is
  `personalization_revisions_kept`. See [docs/personalization-console.md](docs/personalization-console.md).
  **Upgrading:** this adds the table `veloiq_personalization_revision`; on an Alembic-managed database run `veloiq db migrate` and
  `veloiq db upgrade`, and read the migration first.

### Changed

- The implementation status page of the documentation site has separate tables for partially implemented, planned, implemented and
  pending elements. The partially implemented ones name the missing requirements or features (run `index-code` once to record them).

### Fixed

- `veloiq docs spec index-code` no longer drops `# spec:` markers silently. A marker is also read above a decorator of several lines,
  above a TypeScript `interface`, `type` or `enum`, inside a definition, above a Python module-level assignment and in a stack of
  any length. A marker that belongs to no code is reported with its file and line. Markers that were dropped before now count:
  review them after upgrading.
- `veloiq db migrate` no longer writes drops of `veloiq_*` tables. An `alembic/env.py` that did not import every framework model
  produced a migration that deleted their data; the command now removes those drops and says what to import.

## [0.10.0] — 2026-12-15

The first release since 0.9.11 on npm and 0.9.10 on PyPI. From this version the Python package `veloiq-framework` and the npm package
`@juicemantics/veloiq-ui` are published together under the same number. The scaffold pins the UI package to `^0.10.0`: for a version
below 1.0 a caret range stays within one minor version, so a new application gets the UI package that matches its framework.
**Upgrading:** the shared connection registry adds tables and columns (see below) and the role feature policy adds two tables; on an
Alembic-managed database run `veloiq db migrate` and `veloiq db upgrade`, then `veloiq generate` and `veloiq build`.

### Highlights

- **Documentation workflow (`veloiq docs`)** — change proposals, epics, user stories, technical designs and the Product Specification
  under `openspec/`, with entity definitions and data references, implementation status read from `# spec:` markers, changes stamped
  `unreleased` until a version is named, and a generated documentation site (entity relationship diagrams, pending elements, change
  history of each requirement, offline diagrams and search). See [docs/documentation-workflow.md](docs/documentation-workflow.md).
- **Kanban board of the specification changes (`veloiq docs board`)** — Pending, Applied and Implemented columns derived from
  `openspec/`, filterable by module, progress and date; also in the project explorer and VeloIQ Studio.
- **Shared connection registry** — connections, encrypted secrets, operations and usage selection (see the entries below).
- **External portals and non-model data resources** — `veloiq new-portal`, the `[portals.<site>]` configuration, public portals, and data
  that is not a model shown with the standard list, show and Analyze pages. See [docs/external-portals.md](docs/external-portals.md) and
  [docs/non-model-data-resources.md](docs/non-model-data-resources.md).
- **View types** — a map view type, kanban columns that show their records as Analyze, Analyze as a standard view type, one view
  state shared across the view types of a page block, a view type switch on relation blocks, and one view type catalog shared by the
  backend and the UI.
- **Every chart drawn with Plotly** from one catalogue, theme and set of summary rules, and server-side aggregation for large lists.
- **Collapsible banners**, **feature access per role** and **contextual help** (see the entries below and
  [docs/banners.md](docs/banners.md), [docs/contextual-help.md](docs/contextual-help.md)).

### Fixed

- **`veloiq docs` and entity names with acronyms** — relation names keep the capitals of an acronym together: an entity
  `NLSentence` is `nl_sentence` in a relation name, not `n_l_sentence`.

### Added

- [documentation] Each requirement on a documentation site element page shows the change that introduced it and the later changes that modified it, as links to the change pages, read from the archived delta specifications.
- **Modules in specifications** — specification elements and changes can be grouped in modules (OpenSpec areas), with
  `--module` options, `veloiq docs element move`, a module-first site menu and a Module column in the traceability tables.
- **No font downloads on the documentation site** — the site uses the reader's system fonts instead of Google Fonts.
- **Pending counts and notices on the documentation site** — the home page counts the new elements of pending changes, and the
  pending change notice is shown as a warning box.
- **Pending specification elements on the documentation site** — the capabilities, features and other elements of changes that
  are not applied yet have pages, marked as pending.
- **Diagrams without internet access on the documentation site** — a site with diagrams includes the Mermaid library, which also
  keeps search working on those pages offline.
- **Easier reading of the documentation site** — search works when the site is opened from disk, secondary properties are
  folded, there is a light and dark switch, a back to top button and previous and next page links.
- **Titles first on the documentation site** — element pages show their title above the properties table, like the pages of a
  change.
- **Name always in view on the documentation site** — element pages and change pages keep a bar with the name under the header
  while scrolling.
- **Collapsible side panels on the documentation site** — the left menu and the table of contents of the site built by
  `veloiq docs site build` can each be collapsed and expanded, the browser remembers the state, and the page uses the full
  window width.
- **Specification writing rule: full names** — specifications write the full name of each thing, never a shortened one.
- **`veloiq docs` and names that already exist in the code** — `[documentation] existing_names` in `veloiq.toml` lists
  `Entity.name` entries for relations and fields that keep their names; the naming conventions are not applied to them.
- **Shared connection registry** — connections to other systems with encrypted secrets, their operations (by hand, from an
  OpenAPI description or discovered from a URL), a REST connection test, and which usages (AI agents, the Integration Hub) may
  use each item. It is managed from **Connections** and **Operations** under Configurations › General Configuration
  (administrators), with the standard lists, record pages and relation tabs; the API is under `/api/registry`. Secrets are
  encrypted with a key from `[registry] secret_key` of `jm_config.ini` or the environment variable
  `VELOIQ_REGISTRY_SECRET_KEY`. **Apps that manage their schema with Alembic** need a migration for the eight `veloiq_registry_*`
  tables: add `import veloiq_framework.shared_connection_registry.connection_registry_models` to `alembic/env.py` (the scaffold
  of a new app already has it) and create the migration. On a database with legacy tables, autogenerate may list unrelated
  differences; keep only the registry's tables in the migration. Until the tables exist, the two registry lists show an error.
- **REST connections: basic and API-key authentication, and paging** — a REST connection can authenticate with basic
  authentication (`user_name` and the `password` secret) or an API key sent in a header or a query parameter (names settable,
  defaults `X-API-Key` and `api_key`), and an operation can be read page after page with the offset, page number, cursor, link in
  the body or `Link` header styles, with a page limit that fails the read instead of returning part of the records (in the Integration
  Hub this is done by dlt; the registry's own paging function was removed once the hub no longer used it). Packages that use registry items can register a check (`register_item_in_use_check`) so the registry refuses to delete
  an item that is in use and names what uses it. **Existing registry tables need the new columns** of
  `veloiq_registry_rest_connection_settings` (see the migration of the test host).
- **Database connections in the shared registry** — a connection of the endpoint type `database` keeps its settings
  (`DatabaseConnectionSettings`: type, server, port, database, user, read-only, query timeout, most rows, cursor column) with the
  password as a secret, can be tested from the connection page (a trivial read), and is read with `run_read_query`: one SELECT, checked
  token by token, with the session set read only where the database supports it, a query timeout and a row limit that fails the read.
  The 12 database types of IQVigilant's connections are offered; their drivers are not installed by the framework. **Existing
  registry tables need two new tables** (`veloiq_registry_database_connection_settings` and its link table).
- **Extensions can open endpoints that check their callers themselves** — a manifest lists `public_path_prefixes` (full paths); the
  auth middleware then skips the login-token and role checks for them, still reading a valid login token into `request.state.user`.
  The extension's endpoint must authenticate the caller. Nothing is opened unless an extension declares it.
- **Incoming webhooks and inbound API endpoints in the shared registry** — connections of the types `incoming_webhook`,
  `outgoing_webhook` and `incoming_api_endpoint` keep their settings (`WebhookEndpointSettings`, `InboundApiEndpointSettings`); the
  shared secret of a webhook is the connection's new secret key `signing_secret`. `incoming_call_verification` checks an HMAC-SHA256
  signature and an API key in constant time. **Existing registry tables need four new tables** (two settings tables and their link tables).
- **File and SFTP connections in the shared registry** — connections of the types `file` (a local folder) and `sftp_folder` keep their
  settings (`FileConnectionSettings`: location, folder, pattern, format csv/excel/json, encoding, separator, header, SFTP server, port,
  user and the expected host key fingerprint; the SFTP password or private key are secrets). A package can supply the test of an
  endpoint type the registry cannot test itself with `register_connection_tester`. **Existing registry tables need two new tables**
  (`veloiq_registry_file_connection_settings` and its link table).
- **Connection pages show only the settings of their type** — the show, edit and create pages of a registry connection hide the settings
  of the other endpoint types (a file connection no longer shows the REST paging fields); the new connection page first asks for the type.
  `GET /registry/choices` lists the fields each endpoint type shows (`fields_by_endpoint_type`). After `veloiq generate` the host app has
  the new edit and create overrides.
- **Many-to-one relations through a link table behave like foreign keys** — a relation
  declared with `jm_relationship(link_model=…, max_items=1)` now gets a field in the generated
  schema (`viaLinkTable: true`, value = the related row's id). Lists, relation rows and show/edit
  pages show the related title as a link or an editable dropdown, the column selector offers it,
  and, like a foreign key, it is a default column of lists only among a model's first six fields. The model's REST endpoints return
  and accept the related id. See `docs/module-authoring.md`.
- **Collapsible banners** — badges over the page content that expand into a list
  of rows, defined only in `banners.json` (an extension's packaged file, named by
  the new manifest attribute `banners_file`, merged by key below the host app's
  `config/banners.json`). A banner lists a model, a named query or an ORM query
  (the `jm_build_orm_query_from_spec` dict spec, raw SQL rejected), selected by the
  List page's Advanced-filter rules (a list value matches any of its values; rules
  on an ORM source apply before `group_by`). It shows on all pages, on the pages of
  some models or modules, or on external websites (`show_on.sites`), at one of nine
  positions of the content area, with collapsed and expanded sizes in percent of
  that area; banners sharing a position stack instead of overlapping, and arrows
  move a banner for the session. Endpoint: `GET /api/veloiq/banners`. The host app
  shows banners through `LayoutWrapper` (new props `showBanners`, `bannerModels`);
  external websites import `BannerHost` from the new light entry point
  `@juicemantics/veloiq-ui/banner` (React and Ant Design only). Also exported:
  `CollapsibleBanner`, `ModelBanner`, `AppBannerHost`, `useContentRect` and the
  layout helpers. See [docs/banners.md](docs/banners.md).
- **`get_named_query(name)`** — every loaded named query (host app and extensions,
  `queries.py` and `named_queries.json`) can be found by name.

- **Feature access per role** — besides modules and models, a role's access can
  now name **features**: capabilities extensions register with
  `register_feature(source, name, label, group=, description=)`, such as
  IQVigilant's NLP answering methods. On the new **Feature Access** tab of the Role
  Show/Edit pages, an Admin gives a role an allowlist or a blocklist of features,
  separate from its module and model policy, or none (unrestricted). Changes are
  audited in the same trail, with `feature_save`/`feature_delete` events. Admin
  endpoints: `PUT`/`DELETE /auth/access-policies/{role_id}/features`; the
  resources listing and role rows now include features and `feature_policy`, and
  `/auth/resource-permissions` returns `effective.features`.
- **`feature_is_enabled(feature_key, config_section=, config_key=, fallback=,
  jm_config=, user=)`** — the one function feature code calls. It is true only
  when the feature's `jm_config.ini` switch is on and `can_use_feature` allows it
  for the user set with `set_feature_user` (with no user, only the switch
  applies). Also exported: `can_use_feature`, `evaluate_feature_access`,
  `set_feature_user`, `reset_feature_user`, `current_feature_user`.
- New tables `veloiq_role_feature_policy` and `veloiq_role_feature_entry`, created on
  startup; on an Alembic-managed database run `veloiq db migrate` and
  `veloiq db upgrade`.

### Changed

- `@juicemantics/veloiq-ui`: a list's row actions (`DynamicList` `rowActions`, or
  those registered for the resource) also show on the cards of the gallery and
  list views, under each card's label, not only in the table's Actions column.
  Clicking an action doesn't open the card's record.
- `@juicemantics/veloiq-ui`: the Refine, react-query, router, axios and dayjs peer
  dependencies are optional, so an external website using only
  `@juicemantics/veloiq-ui/banner` doesn't install them. Host apps already list them.

- **Every chart is drawn with Plotly, with one catalogue, theme and set of
  summary rules** — the Analyze section of list pages and relation views
  replaces its hand-drawn SVG charts with Plotly.js (the vendored
  `/veloiq-assets/plotly.min.js`): clicking a legend entry shows or hides its
  series, values show on hover, and the chart-type selector is searchable.
  Backend charts (NL answers, dashboards' NL Sentence cells, extension pages)
  use the same chart-type IDs, palette, legend, number format (`,.2f`) and
  empty-state message, and follow the page's dark theme.
- **Same numbers in both layers** — the default summary function is Sum
  everywhere (the backend used Average); Std Dev is the sample standard
  deviation (divisor n − 1) and a single value has a standard deviation of
  0; empty values are skipped rather than counted as 0. This applies to the
  chart, crosstab, statistics and totals boxes. `test-fixtures/charts.json`
  checks the TypeScript and Python implementations against the same cases
  (`npm test` in `packages/ui`, `backend/tests/test_chart_fixtures.py`).
- **Chart-type IDs** — one ID per chart type in both layers: `bar`,
  `bar_stacked`, `bar_h`, `bar_h_stacked`, `line`, `area`, `area_h`, `pie`,
  `donut`, `scatter`, `bubble`, `histogram`, `box`, `waterfall`, `heatmap`,
  `scatterpolar`, `combo`, `crosstab`, `scatter3d`, plus the backend-only
  `seasonal` and `trend`. Saved Analyze preferences and stored text with the
  old IDs (`3d`, `boxplot`, `stacked`, `bar-horizontal`…) are converted when
  read.
- **Backend 3D chart** — takes three numeric series as its X, Y and Z axes
  (categories only group and label); bubble size is proportional to the third
  series' value, as in the frontend.
- **`views_utils.py`** — takes IQVigilant's newer chart, table and
  flipping-card fixes, so extensions import it instead of keeping copies.
  `jm_render_views` accepts a `card_header_extras_renderer` callback;
  `jm_pretty_df(reformat_column_names=True)` translates or humanizes column
  names; `jm_plot_chart_from_DataFrame` draws its `plot_chart_title`;
  `jm_satinize_custom_html` returns the HTML unchanged by default (without
  the appended note).
- **`InlinePlotlyHtml`** is the single host component for backend Plotly HTML:
  it waits for a sized container before drawing, de-duplicates resizes,
  re-runs flip-card sizing, re-colours charts for the dark theme and takes a
  `scaleToFit` prop.

### New

- **Category 3** in the Analyze section (and crosstab views): added to the
  category labels, or to the column labels on heatmap and crosstab. Bubble
  size and the 3D Z axis come from Series 3.
- **Server-side aggregation for large lists** — above the new
  `analyze_server_aggregation_threshold` view setting (default 10000, in the
  System Configuration console), a list's Analyze section asks
  `POST /api/<resource>/analyze` for the aggregated values instead of
  downloading every row. The server applies the list's filters, search text
  and column filters, permissions and row-level rules; charts that plot
  individual rows draw an evenly spaced sample and say so.
- **Chart helpers for extensions** — `JM_CHART_TYPES`,
  `jm_normalize_chart_type_id`, `jm_chart_type_label`, `jm_summarize_values`,
  `jm_group_and_summarize`, `JM_CHART_COLORWAY` and the other theme constants
  in `veloiq_framework.utils.views_utils` (see "Charts in custom endpoints and
  pages" in the module authoring guide).
- The scaffold's `vite.config.ts` proxies `/veloiq-assets` to the backend, so
  charts load Plotly.js under `npm run dev`. Existing apps can add the same
  line.

## [0.9.11] — 2026-08-25

### New

- **Dashboard-aware landing page** — host apps now land on the Dashboard on
  login/root navigation when it has at least one cell configured in any tab;
  otherwise they fall back to the first model page in the first module shown
  in the menu, as before. New `LandingRedirect` component in
  `@juicemantics/veloiq-ui`, wired into the scaffold's `App.tsx` `/` route.

## [0.9.10] — 2026-08-22

### New

- **Fail-fast database driver validation** — `veloiq new` and
  `veloiq configure-db` now verify the chosen dialect's SQLAlchemy driver
  is actually importable right after building `DATABASE_URL`, aborting
  immediately with an actionable `pip install <package>` message. Previously
  an unsupported/uninstalled dialect (e.g. `--db-type informix` without
  `IfxAlchemy`) looked like a normal, successfully scaffolded app and only
  failed much later, at `veloiq db upgrade` or `veloiq run` time, with an
  opaque `NoSuchModuleError` deep in a stack trace.
- **`veloiq new` auto-generates and applies the initial migration** — a
  freshly scaffolded app previously had an empty `alembic/versions/`, so
  `veloiq db upgrade` silently applied nothing and the very first
  `veloiq run` crashed with `no such table: veloiq_role`. `veloiq new` now
  runs `veloiq db migrate -m "initial"` and `veloiq db upgrade`
  automatically, matching its existing auto-generate/auto-build steps.
- **Storage Field UI widget** — upload/download widget for Advanced
  Development's declarative `StorageField`, supporting both its local
  direct-upload and S3 presigned-upload backends.
- **`veloiq worker` CLI command** — canonical entrypoint that delegates to
  the installed job-queue extension's worker loop.
- **Offline chart rendering** — `@juicemantics/veloiq-ui`'s Plotly-based
  charts (dashboard cells, Analyse views, custom HTML views) previously
  loaded Plotly.js from `cdn.plot.ly` at render time, so any host app
  without internet access had charts silently fail to render. Plotly.js is
  now vendored and served locally via a new unconditional `/veloiq-assets`
  static mount.
- **Full CLI-lifecycle end-to-end test** (`test_full_cli_lifecycle.py`,
  `e2e` marker, run by `run_tests.sh`) drives an entire app lifecycle
  through `veloiq` CLI commands only — `new`, `add-module`/`add-model`,
  `add-field`, `add-relation`, `add-dashboard`, `search`, `generate`,
  `db migrate`/`db upgrade`, `build`, and a real `veloiq run` subprocess
  verified over HTTP and in a real Playwright browser — plus a regression
  test for the driver-validation fix above.

### Fixes

- **`veloiq run`'s `serve_frontend` wiring** — `veloiq build` promised
  "the UI is now served at `/`", but nothing actually set `serve_frontend`,
  so `GET /` always returned 401 on a built app.
- **Generated `*Schema.ts` merge order** — the template spread `...o`
  *before* the merged fields/relations instead of after, silently
  discarding any manually-overridden model field and breaking `tsc` during
  `veloiq build`.
- **`jm_log()` no longer crashes its caller** when the `[logging]` config
  section is missing — previously a bare diagnostic logging call could
  raise `configparser.NoSectionError` and take down whatever called it
  (observed on every `veloiq run --reload` dev-server start).
- Module/factory load failures now print the full traceback instead of
  just the exception's `str()`, which was too little to identify the call
  site for errors like a bare `NoSectionError` raised deep in a shared
  helper.
- Threaded a Show page's own record into an embedded `NLSentenceBlock` as
  its target entity, so it can answer as related to that page's record
  instead of always being unscoped.

### Docs

- Corrected the scaffolded `CLAUDE.md`, `getting-started.md`, and
  `cli-tools.md`: `veloiq db migrate -m "..."` is required before
  `veloiq db upgrade` for **any** model change, including brand-new
  models, not just new columns on existing tables. The previous claim that
  new tables auto-create on startup only held before Alembic ever tracked
  the database — which, as of the auto-migration fix above, now happens
  from the very first `veloiq new`.

## [0.9.9] — 2026-07-31

### New

- **Framework-wide contextual Help drawer** — a non-modal Help drawer on
  every List/Show/Edit/Create page, the Dashboard page, and each Dashboard
  cell/tab. Content is curated markdown (`veloiq_help_document`/
  `veloiq_help_action`), auto-seeded with generic per-page-type templates on
  first boot so no page opens empty, and editable via its own
  auto-generated admin page under the username dropdown's Configurations
  menu. Ships with 10 runnable `action_key`s (create_new, export_csv,
  open_import, open_metadata, open_view_config, go_to_list/show/edit,
  pin_to_dashboard, open_explore), each with an i18n description shown as a
  button tooltip — destructive/live-form-state actions (Delete, Save,
  Duplicate) and the Actions-preferences gear are deliberately excluded and
  stay description-only. Dashboard cells/tabs use small self-contained
  Popovers instead of the shared drawer, since many render concurrently.
  Extension-contributed header buttons can add `help_text` to their
  manifest entry, surfaced under the page's own curated content.
- **Enterprise Extension Packages upsell** — the CLI (`build`, `check`,
  `list-extensions`), VeloIQ Studio (Command Panel, Extensions page), and
  the website now surface IQVigilant plus three new Enterprise Extension
  Packages (Governance/Compliance/Audit, Integrations/Assets/Event
  Pipelines, DevOps/Automated Infrastructure). The pricing page is
  restructured into three cards (Free / IQVigilant / Enterprise Extension
  Packages).

### Fixes

- **Alembic scaffold: auto-discover extension-package models for
  autogenerate** — extension packages (e.g. IQVigilant) register their
  models dynamically at app runtime, which autogenerate previously never
  saw since it only scanned the host app's own `app/modules/`. The
  scaffolded `alembic/env.py` now also imports an installed extension's
  `modules/*/models.py` files, so migrations generated against a host app
  with an extension installed no longer silently miss its tables.

## [0.9.8] — 2026-07-29

### New

- **Extension points: header buttons and Dashboard tab headers** — extensions
  can now register components to render as extra header buttons on every
  resource's default `DynamicList`/`DynamicShow` page via
  `list_header_button_components`/`show_header_button_components`, and as
  per-tab headers on Dashboard cells via `dashboard_tab_header_components`.
  `veloiq generate` wires all three into a host app's `App.tsx`
  (marker-delimited, idempotent) and patches the alert-aware list wrapper so
  alert-aware resources don't lose the extra buttons. `DynamicShow` gains a
  matching `extraHeaderButtons` render-prop, and `DashboardPage`/`ViewsGrid`
  thread `cellExtraActions`/`tabExtraActions` down to
  `DashboardGridCell`/`DashboardTabContent`. Frontend extension sync now
  always runs — even with zero installed extensions — so the well-known
  exports a host `App.tsx` statically imports
  (`exceptionAlertBannerComponent`, `exceptionAlertListWrapperComponent`)
  default to `null` instead of going missing.
- **`auth_exempt_paths` config** — host apps can declare additional endpoint
  path prefixes that are reachable without a JWT (self-service signup, an
  inbound payment-gateway webhook), matched the same `startswith` way as the
  framework's own hardcoded exemptions, in both dev and production mode.
- **Admin bypasses row-level ReBAC filtering** — `model_access` restrictions
  already leave Admin with full access by default since they only ever list
  roles to *restrict*; `@rebac`'s row-level filtering now gets the same
  bypass, restoring Admin's ability to browse any ReBAC-protected model's
  rows for oversight/support.

### Fixes

- **CLI: self-referential many-to-many relations** — `add-relation`
  generated a link table with a collapsed/duplicate column name and no
  `primaryjoin`/`secondaryjoin` disambiguation whenever source and target
  model were the same (e.g. `ProductHierarchy.subhierarchies`); now
  disambiguates with a `related_` prefix and explicit join conditions.
- **CLI: acronym-leading model names** — `add-model`'s `_to_pascal` mangled
  names like `VIPClient` into `Vipclient`; now shares the same
  acronym-boundary split `_to_snake` already used. `_update_nav_config` also
  now keys a model's nav entry by its own resource name instead of the
  module slug, fixing stale duplicate nav entries.
- **CLI: `dashboard.py` model-name resolution** — no longer picks a
  many-to-many link table's name over the intended model when
  `add-relation` inserted the link class earlier in the same `models.py`.
- **CLI: many-to-many link-class ordering** — `add-relation` now anchors the
  new link class before whichever of the source/target classes appears
  first in the file, fixing a `NameError` at import time when the target
  model was defined earlier.
- **CLI: `add-field` table-name matching** — snake_case table names (which
  the CLI's own help text says are accepted) no longer silently fall
  through to a blind end-of-file append; matched by class the same way
  PascalCase names are.
- **CLI: `add-field`'s duplicate-field guard** — scoped to the target class
  instead of the whole file, so two unrelated classes sharing a field name
  (e.g. both having `performed_by`) no longer false-positive block the
  second one.
- **CLI: `veloiq check` search-enrollment hint** — compared a squashed
  lowercase class name against `config/search.json`'s snake_case table
  names, flagging every multi-word model as "not enrolled" even when it was.
- **`factory.py`: auto-schema-sync now gated behind Alembic ownership** —
  once a database has an `alembic_version` table, `_create_tables_safe()`/
  `_sync_schema()` stop creating/altering tables directly from SQLModel
  metadata, so a later `alembic upgrade head` against a fresh database
  can't lose the original `CREATE TABLE` to a partial autogenerate diff.
  `VELOIQ_FORCE_AUTO_SCHEMA=1` opts back into the old behavior.
- **`@juicemantics/veloiq-ui`: dashboard Plotly `chart_url` double `/api`
  prefixing** — `ViewsGrid`'s `PlotlyChartContent` now strips a leading API
  base the same way `NLAnalyticalQueriesReporting` already did, fixing
  seeded dashboard cells whose `chart_url` was already API-prefixed.
- **`@juicemantics/veloiq-ui`: streamed `<script>` tags no longer throw** —
  `InlinePlotlyHtml`/`ExecutableHtml`'s inline-script re-execution now
  checks that `<script>`/`</script>` tags are balanced before touching any
  script node, fixing an uncaught `SyntaxError` (and a resulting
  "not defined" cascade) when a streaming HTML chunk boundary landed inside
  a script tag, e.g. `NLChatShow` rendering a chart card mid-stream.
- **`@juicemantics/veloiq-ui`: removed leftover debug `console.log`s** —
  `DynamicList` polling, `DataDetail`, `useStandardShowTabs`, and
  `renderRelationBlock` were logging unguarded on every render/poll tick.

## [0.9.7] — 2026-07-25

### New

- **Zero-config CSV import/export ("Basic" tier)** — every `create_crud_router`
  generated `api.py` now exposes `POST {prefix}/import-csv?dry_run=true|false`
  and `GET {prefix}/export-csv` with no per-model setup. Import requires an
  exact header match against the model's fields (no fuzzy matching at this
  tier), validates and inserts each row in its own isolated `Session` so one
  bad row never sinks the batch, and supports a `dry_run` preview that
  validates and rolls back without committing. Export streams every row
  matching the current list view's filters (same filtering as the list
  route) with raw FK IDs, so an export round-trips straight back through
  import. Named-query routers (`create_query_router`) get the matching
  `export-csv` route. See
  [docs/module-authoring.md](docs/module-authoring.md#csv-import--export--the-basic-tier)
  for the full reference, including the `register_import_loaders()` override
  hook for models that need custom upsert logic instead of the generic
  insert-only path.
- **`@juicemantics/veloiq-ui`** — `DynamicList` header gains **Import** and
  **Export** buttons wired to the new routes automatically; a
  `SampleRowsTable` component is now exported for anything that needs to
  render a preview table from an array of records.
- Licensed extensions (e.g. IQVigilant) can build a richer import experience
  — AI/fuzzy column mapping, FK resolution, dry-run-with-suggested-fixes,
  progress-tracked bulk loads — on top of this same infrastructure; the
  "Basic" tier documented here deliberately stays simple (exact headers,
  insert-only, no AI).

### Fixes

- **`numpy`, `pandas`, and `requests` moved to core dependencies** —
  `utils/data_mgmt_utils.py` and `utils/views_utils.py` import all three
  unconditionally at module level (both utils modules are core,
  always-imported helpers; `jm_log` in particular is used for all logging
  per convention), but `numpy`/`pandas` previously lived only under the
  `[analytics]` extra and `requests` was never declared anywhere. A host
  app installing only the base package hit `ModuleNotFoundError` the
  moment any module reached one of these utils — confirmed via a full
  import sweep of every module in a licensed extension against a
  base-only install: `pandas` alone broke 29 of them. `statsmodels` stays
  `[analytics]`-only since its one call site already guards the import in
  a `try`/`except`.

## [0.9.6] — 2026-07-23

### Fixes

- **`/i18n/{locale}.json` served backend-only translations** — the route
  always won over the frontend dist's own `i18n/{locale}.json` static file,
  which is only reachable via the SPA fallback router and therefore never
  matched once the explicit route existed. In production (`serve_frontend`
  set) this made the frontend's built translation catalog completely
  unreachable — only backend PO-catalog strings ever translated, no matter
  what the frontend catalog contained. The route now merges both sources
  before responding.

- **New apps' scaffold shipped the same translation catalogue race** —
  `veloiq new`'s generated `frontend/index.html`/`main.tsx` loaded the
  catalogue asynchronously and assigned `window._` only after that
  resolved, but `@juicemantics/veloiq-ui` captures `window._` once at its
  own module-load time — which happens before that async load could ever
  finish, since `main.tsx` imports `App` (and everything it depends on)
  synchronously at the top of the file. The catalogue now loads with a
  deliberately synchronous `XMLHttpRequest` directly in `index.html`,
  before the module bundle is even requested.

- **`field.options` null-guard crashes (`@juicemantics/veloiq-ui`)** —
  several `DynamicResource` components read a field's `options` array with
  an unguarded predicate/callback (`option.value`, `option.label`); a
  `null`/`undefined` element in that array threw inside the callback
  instead of being caught by the surrounding optional-chaining, crashing
  the whole Show/List page. Guarded every consumer found: `statistics.tsx`
  (`buildStatsSummary`), `index.tsx` (column stats + bulk action labels),
  `colors.tsx` (`renderOptionTag` + `getFieldValueColors`),
  `RelatedObjectsTable.tsx`, `RelatedObjectPreview.tsx`, `RelationSelect.tsx`.

- **List-view page-config fetch always 401'd (`@juicemantics/veloiq-ui`)** —
  `StandardCrud.tsx` used a raw, unauthenticated `fetch()` against an
  endpoint that requires auth.

### Improvements

- **Markdown fields show Preview first** — `MarkdownEditor`'s tab order
  now defaults to Preview, then Edit, since markdown fields are read far
  more often than they're edited.

## [0.9.5] — 2026-07-18

### Features

- **Online Retail extension pattern** — the framework now documents a
  standard architecture for adding e-commerce capabilities to existing
  vertical applications.  New modules (online_store, shopping_cart,
  orders, payments, customers) follow the GoodRelations Product →
  Individual → Offering model separation with Schema.org structured
  data support.

- **Payment gateway abstraction** — `PaymentGateway` ABC with Stripe
  and PayPal adapters.  Authorize/capture/refund with a unified
  `GatewayResult` return type.  Adding a new gateway requires only a
  single adapter class.

- **Segment-aware pricing and promotions** — `customer_segment` field
  on `ProductPrice` and `ActivePromotion` models supports per-segment
  pricing without a loyalty app.  `loyalty_only` flag gates promotions
  behind future loyalty integration.  DateTime-precise effective
  windows per ARTS ODM.

- **JuiceMantics webhook integration** — `/webhooks/juicemantics/price-update`
  and `/webhooks/juicemantics/promo-update` endpoints receive pricing
  and promotion pushes from the JuiceMantics merchandising engine.
  GS1 GTIN/GLN identifiers resolve to internal product/store IDs.

### Standards

- **Schema.org** — Product, Offer, PriceSpecification structured data
  on the customer-facing storefront for SEO and marketplace syndication.
- **GoodRelations** — Product (abstract SKU) → Individual (physical
  item) → Offering (business promise per store) model separation.
- **UNSPSC** — Product category classification taxonomy.
- **ARTS ODM** — RetailPrice and RetailPriceModifier mapping for
  datetime-precise price/promotion windows.
- **GS1** — GTIN product identifiers, GLN store location identifiers,
  EPCIS inventory events.

### Website

- **Omnichannel Retail solutions card** — updated to reflect Online
  Commerce capabilities (Shopping Cart, Online Payments, Schema.org).
- **Omnichannel Retail website** — hero, standards badges, module
  cards, and standards table updated with e-commerce features.

## [0.9.4] — 2026-07-17

### Features

- **License-aware menu filtering** — the navigation sidebar now automatically hides
  modules whose license has expired or is not entitled for the current tenant.
  The module disappears from the nav and its routes become inaccessible — fully
  transparent to end users.  Works with the built-in licensing resolver and
  custom entitlement providers.  Applies only when the licensing system has been
  activated; the framework never filters unlicensed modules by default.

- **`useStandardEditTabs` hook** — the tab-generation logic from `DynamicEdit`
  has been extracted into a reusable hook.  Extension and custom Edit pages can
  call `useStandardEditTabs(resource, record)` to obtain the same tab
  definitions (Details, Relations, Configurations, Timeline, etc.) that
  `DynamicEdit` uses, then mix in their own custom tabs without duplicating the
  standard set.

- **`section_html_snippet` rendering** — `SectionCellContent` now renders the
  `html_snippet` field from section configs on Show pages.  Embedded `<style>`
  blocks are extracted and injected into the document head, letting page-config
  sections ship self-contained rich HTML snippets with scoped CSS.

- **`section_css_class` pipeline** — page config templates gain a
  `section_css_class` property that flows through the factory and into
  `StandardCrud`, allowing per-section CSS class overrides directly from
  configuration without touching frontend code.

- **Growth KPIs — historical comparison with outlier replacement** — the KPI
  comparison engine now compares current-period values against the historical
  mean (instead of only a fixed target), with automatic outlier detection and
  replacement.  Thresholds are relaxed by default, producing more stable KPI
  signals in noisy data.

- **Custom HTML sanitization control** — `jm_satinize_custom_html` now accepts
  an `apply_sanitization` parameter, giving callers explicit control over
  whether HTML sanitization is applied.  The SQLAdmin `column_list` also uses
  title resolution for improved readability in the back-office.

- **Business Applications hub** — a new `solutions.html` page showcases
  VeloIQ-powered applications organised by vertical (Retail & Distribution,
  Supply Chain, Financial Services, Government & Public Sector, Healthcare
  & Life Sciences, and Education), with nav links across all website pages.

### Fixes

- **`view_configurations` endpoint** — the `/views/configurations` endpoint
  now supports `list` and `create` view types in addition to `show` and
  `edit`, and resolves a case-mismatch issue in configuration lookups.

- **PyInstaller onedir compatibility** — the framework now resolves the
  project root from `sys._MEIPASS` when running inside a PyInstaller onedir
  bundle, so the CLI and runtime work correctly in packaged desktop
  distributions.

- **Windows compatibility** — `veloiq new` and `veloiq build` now resolve
  `npm` via `shutil.which` instead of relying on POSIX path assumptions,
  making the CLI work out-of-the-box on Windows.

- **Core dependency declarations** — `dateparser` and `plotly` are now
  declared as unconditional core dependencies, fixing `ModuleNotFoundError`
  crashes in host apps that only installed the base package.

- **Scaffold extension registry** — generated apps now check extension
  Show/Edit/Create/List registries before falling back to `Dynamic*` pages,
  preventing custom extension overrides from being silently ignored.

- **`section_css_class` vs `css_class`** — `StandardCrud.tsx` now reads the
  correct `section_css_class` property (not the deprecated `css_class`),
  matching the factory pipeline behaviour.

- **MultiPane panel sizing on refresh** — replaced the fragile imperative
  resize effect with `PanelGroup`'s declarative `defaultLayout` prop, so
  panel sizes persist correctly across page refreshes.  Also fixed DTS build
  errors (non-null assertions, optional chaining on `allModels`, type cast
  for `setFilters`).

- **MultiPaneLayout scrollbar** — the layout no longer renders an unnecessary
  vertical scrollbar when all content fits within the viewport.

- **Duplicate relation blocks** — when a Show and Edit page share the same
  custom tab configuration, relation blocks are no longer rendered twice.

- **`/debug/ddl-trace` sink path** — the debug endpoint now writes DDL trace
  output to a `tempfile`-managed sink instead of a hardcoded `/tmp` path,
  avoiding cross-platform permission issues.

- **SectionCellContent `<style>` blocks** — `<style>` blocks embedded in
  `html_snippet` fields are now parsed and extracted by `SectionCellContent`,
  preventing them from being rendered as visible text inside the section body.

### Website

- **Google Analytics 4 tracking** — all website pages now include GA4
  measurement tags (G-FV2WK2VW5K).

- **Answers Showcase nav link** — the Answers Showcase navigation link now
  appears on all website pages.

- **Trademark and branding polish** — VeloIQ now includes the ™ symbol
  across all pages, and app names carry the "VeloIQ" prefix on the
  solutions hub.

- **Solutions page styling** — compact layout with 3 solution cards per row,
  reduced whitespace, and smaller cards.  The hero CTA buttons were removed
  in favour of a CTA band at the bottom; copy refinements across the page.

- **JuiceMantics on Solutions page** — JuiceMantics moved from the index
  page to the Solutions hub as the first card under Retail & Distribution.
  Private GitHub repo links were removed from the hub.

- **iqvigilant showcase link** — corrected the iqvigilant showcase URL from
  `.dev` to `.ai` across all website pages.

### Documentation

- **System Configuration console** — a new section in the configuration
  reference covers the System Configuration console, its available settings,
  and how to override them via environment variables.

### Sample App

- **Business rules and journey configuration** — the task-manager sample app
  now ships with fully populated business rules, journey instances, journey
  configurations, and an updated API tools registry, providing realistic
  fixture data for testing and demonstration purposes.

---

## [0.9.3] — 2026-07-03

### Features

- **Expanded database engine support** — the framework now ships first-class
  support for **12 database engines**: SQLite, PostgreSQL, MySQL, MariaDB,
  SQL Server, Oracle, Snowflake, DuckDB, ClickHouse, BigQuery, DB2, and
  Informix.  All 12 appear in the TUI selector, the CLI `--help` text, the
  Schema Browser dropdowns, and the documentation.  Any other SQLAlchemy
  dialect is accepted via a custom value (press `Enter` on the *DB type* field
  in the TUI, or pass `--url` on the CLI).  Driver hints now cover every
  supported engine.
- **Oracle driver updated to `oracledb`** — the obsolete `cx_Oracle` driver
  is replaced by `python-oracledb` (package `oracledb`).  This fixes macOS
  compatibility and aligns with Oracle's current recommendation.  The
  `veloiq new`, `veloiq configure-db`, `veloiq import-schema` commands, the
  TUI, and the Studio all generate `oracle+oracledb://...` URLs automatically.
- **`veloiq configure-db` and `veloiq new` auto-resolve drivers** — passing
  a bare dialect name (`--db-type oracle`, `--db-type mssql`) now
  automatically expands to the full dialect+driver form
  (`oracle+oracledb`, `mssql+pyodbc`) and adds the ODBC query parameter
  for MSSQL.  Previously only `import-schema` did this.
- **Navigate to related** — a new bulk action on every list page. Select one or
  more rows, then choose a relation from the dropdown (with search/filter by
  relation name or target model name) to navigate to the related model's list
  page, automatically filtered to show only records connected to your selection.
  Works with both forward (ONETOMANY) and reverse (FK reference) relations,
  supports recursive list-to-list navigation, and includes a pre-filter banner
  with a "Clear filter" button and right-click browser-native
  "open in new tab/window" support via standard hyperlink URLs.
- **Append related list** — stack filtered related-model list pages directly
  below the current one; each appended list is fully functional and can
  itself append further lists, enabling multi-level drill-down without
  leaving the page.
- **Right-click context menu** — right-click any list row to access bulk
  actions (change field value, export CSV, navigate/append related, clone,
  pin/unpin, delete) plus *Open show page*, *Open in new tab*, and *Open in
  new window* — with theme-aware contrast.
- **Backend `__in` query operator** — the CRUD list endpoint now supports
  `?field__in=1,2,3` for comma-separated IN-clause filtering on any column.

### Fixes

- **Self-referential relationships via `add-relation`** — calling
  `veloiq add-relation Habitacion Habitacion` now correctly generates
  `sa_relationship_kwargs={"foreign_keys": "...", "remote_side": "..."}`
  on the many-to-one side, fixing the ORM mapper error *"both of the same
  direction ONETOMANY"*.
- **Self-referential disambiguation patches sibling models** — when a
  self-referential FK is added, the disambiguation logic now correctly finds
  the owning class for every existing relationship in the file (not just the
  source/target class), preventing *"Could not determine join condition"*
  errors on unrelated models.
- **Studio Model Detail prefill** — navigating between models in the Schema
  Browser no longer shows stale values in the Add Field / Add Relation /
  Scaffold Page cards.  Each card now carries a `key` tied to the model's
  resource so React re-mounts it with the correct prefill.
- **Scaffold `extensions.gen.tsx` exports** — added missing
  `exceptionAlertBannerComponent`, `exceptionAlertListWrapperComponent`, and
  `exceptionAlertAwareResources` exports to the scaffold template, fixing
  `veloiq build` failures on newly created apps.

### Documentation

- **Database support tables** — the README, website, `getting-started.md`,
  and `cli-tools.md` now list all 12 supported engines with driver
  installation commands.
- **Custom dialect examples** — the TUI, Studio, and CLI help texts now
  include concrete examples of custom dialect+driver strings (e.g.
  `cockroachdb+psycopg2`).
- **Self-referential relation examples** — the `add-relation` CLI docs now
  include self-referential FK examples.

---

## [0.9.2] — 2026-06-26

### Features

- **Adaptive Detail slider expanded to 7 levels** — the Data Detail Level slider
  on show and edit pages grew from 5 to 7 levels with two new modes and a redesigned
  behaviour for custom pages:

  | Level | Label | Behaviour |
  |---|---|---|
  | 0 | Original | Restores each relation to its originally configured view type — no slider overrides applied |
  | 1 | Minimal | All relations forced to CSV view — ideal for quick summary scanning |
  | 2 | Compact | All relations forced to List view — good for rapid browsing |
  | 3 | Summary | Relations shown as Crosstab — designed for trend analysis |
  | 4 | Expandable | Totals-Details view — expand from summaries down to individual records |
  | 5 | Expanded | Full Tables — suited for heavy editing and deep-dive exploration |
  | 6 | Analyze | List view with the Analyze (chart) panel open by default — dashboard-style overviews |

  Each level now has a descriptive tooltip in English and Spanish.

- **Adaptive Detail slider now appears on custom pages** — a new
  `DataDetailLevelContext` (React context) and `DataDetailLevelStore` (module-level
  singleton) carry the slider state from `useStandardShowTabs` (which owns the state) to
  `StandardShow` / `StandardEdit` (which render the slider). Custom pages that wrap
  their content in `StandardShow` or `StandardEdit` automatically inherit the slider
  without any per-page code changes.

- **Level 6 "Analyze" controls list table visibility** — relations at level 6 open the
  Analyze panel by default and hide the list table. A new `defaultListVisible` property
  on `RelationDef` controls this behaviour, and `RelatedObjectsTable` polls the
  module-level store to react to level changes even when rendered inside a cached Ant
  Design tab pane.

- **`applyToRelations` no longer mutates input** — the function that applies slider
  overrides to relation definitions now returns fresh copies instead of mutating the
  originals, preventing stale overrides from leaking between renders.

### Fixes

- **Scaffold pinned old UI version** — `veloiq new` was copying a scaffold
  template that pinned `@juicemantics/veloiq-ui` to `^0.8.4`, causing new
  apps to miss the menu color inversion feature introduced in v0.9.0. The
  scaffold now pins `^0.9.0` so new apps get the inverted menu
  header/sidebar contrast by default. Also bumped the `_FALLBACK_UI_VERSION`
  in `migrate.py` to stay in sync.

---

## [0.9.1] — 2026-06-26

### Fixes

- **Search input text invisible in header** — when `plain_color_base_hex` is
  configured in `veloiq.toml`, the framework injects CSS overrides that force
  all header elements to a single text color. The search `Input` has its own
  background from the Ant Design theme, causing the text to match the background
  in both light and dark modes. Fixed with two layers: (1) CSS wildcard selectors
  now exclude `input`, `textarea`, `.ant-input`, and similar form elements via
  `:not()` so they keep their native theme colors, and (2) `GlobalSearch` sets
  `color: token.colorText` directly on the `Input` as a runtime guard.

- **SQLAdmin NLChat/DbConnector/NLAnswer list crash** — models that use
  `sa_column=Column("jm_eid", primary_key=True)` with a Python attribute name
  different from the DB column name (e.g. `eid` → `jm_eid`) crashed SQLAdmin
  list/detail pages with `AttributeError: 'NLChat' object has no attribute
  'jm_eid'`. The existing fix only patched Jinja2 template globals; the internal
  `_build_url_for` method called `get_object_identifier` via a module-level
  `from X import Y` binding that was not updated. Now monkey-patched across all
  six SQLAdmin modules that import the function by name.

- **SQLAdmin auto-sort crash** — auto-generated admin views that reference a
  sort column defined only as a `column_property` (not a real table column)
  no longer crash on list pages. Sort columns are now restricted to real
  SQLAlchemy `Column` objects.

- **Admin SPA blank page** — the admin single-page application fallback route
  now uses `router.default` instead of `mount` for the static file handler,
  preventing blank pages in certain deployment configurations.

### Improvements

- **Visual polish** — inverted menu header/sidebar
  colors for better contrast, switched the default theme color to teal
  (`#1e708a`), reduced field borders to single lines, and increased page title
  sizes.

### Documentation

- **`import-schema` tutorial** — added TUI/Studio alternatives for every CLI
  step; revised to use CLI/TUI/Studio commands instead of manual edits.

---

## [0.9.0] — 2026-06-26

### Features

- **Convention-based page overrides for all page types** — drop a
  `custom_show.tsx`, `custom_edit.tsx`, `custom_create.tsx`, or `custom_list.tsx`
  into a model's subdirectory under `pages/<module>/<Model>/` and re-run
  `veloiq generate`. The generator detects the file, registers it in
  `extensions.gen.tsx` under the corresponding resource key, and `App.tsx`
  renders the custom component instead of the default `Dynamic*` page at
  runtime. Extensions can now declare `edit_overrides`, `create_overrides`,
  and `list_overrides` in their manifest alongside the existing
  `show_overrides`.

- **Literal type → dropdowns** — the API-schema generator now detects
  `Literal["a", "b"]` type annotations on SQLModel fields and emits them as
  enumerated dropdown selects in the generated form. Fields with
  `Field(default=...)` also now pre-populate the Create form with the
  declared default value.

- **`DynamicShow` `beforeTabs` slot** — `DynamicShow` accepts an optional
  `beforeTabs?: React.ReactNode` prop rendered between the sticky header
  (breadcrumbs, title, action buttons) and the form tabs. Allows custom show
  pages to place content (e.g. an NL conversation panel) above the Details /
  relation tabs while keeping the standard header chrome.

- **Bulk-read API** — `POST /api/_meta/bulk-read` accepts a JSON array of
  record IDs and returns the full serialized representation for each.
  Serialization flows through the ORM model so relations resolve correctly.

- **Configurable model title fields** (`titleFields`) — models can declare
  which fields compose their display title (e.g. `first_name` + `last_name`),
  with `{model_name}` and `{pk}` tokens supported. Falls back to
  `dc_title`/`__str__` before the first string field.

- **`veloiq import-schema`** — new CLI command with a guided Studio UI that
  imports an existing database schema into VeloIQ module stubs, preserving
  foreign keys, column types, and defaults.

- **Crosstab chart backend renderer** — backend-rendered crosstab charts with
  fixes for 3D and bubble column resolution in Plotly.

### Fixes

- **Security — removed auth-disable escape hatches** — `VELOIQ_AUTH_DISABLED`
  and `auth_enabled=False` are no longer accepted. All authentication,
  role-based access control, and admin guards are always active. New apps must
  run `veloiq migrate` to seed the admin user before first start.

- **UI — inline Plotly charts** — `ExecutableHtml` strips the external Plotly
  CDN `<script>` tag when rendering inline HTML. The sanitized inline init
  script loads Plotly itself, fixing the race where a slow CDN stalled the
  sequential script runner and charts reserved space but never drew.

- **DynamicResource non-array dataSource** — `filteredDataSource`,
  `columnFilters`, crosstab data derivation, and `currentPageData` now guard
  with `Array.isArray()` instead of `|| []`, preventing `TypeError: X.map is
  not a function` on List, Show, Analyze, and crosstab pages.

- **List page search** — uses the `contains` operator so partial text matches
  work in the default list filter, not just exact-prefix matches.

- **Import-schema multi-FK disambiguation** — junction/link models with
  multiple foreign keys are now ordered correctly during import.

- **Solo sections in configured pages** — now span the full grid width instead
  of being constrained to a single column.

- **CLI — `veloiq run`** — works from the repository root, not just the
  `backend/` subdirectory.

- **i18n — `main.tsx` locale override** — scaffolded `main.tsx` now honors
  the `?lang=` query parameter and `localStorage` locale override.

- **NLP — entity title resolution** — entity titles are resolved via
  `build_model_str_label` and PK columns are properly renamed.

### Documentation

- **i18n request-locale behavior** — clarified that the active locale is set
  per-request via `set_request_locale()`, not automatically from
  `Accept-Language` headers. Documented the `StreamingResponse` caveat.

- **`import-schema`, `add-field` view types, and `bulk-read`** — new
  documentation pages for schema import, extended field view types, and the
  bulk-read endpoint.

### Studio

- Model-name dropdowns, searchable combo-box selectors, and token-expiry
  handling in the Studio UI.
- Build Frontend advisory note split into two paragraphs with per-link support.
- IQVigilant production-hardening nudges at five framework touchpoints plus
  advisory when installed-but-disabled.
- JuiceMantics (Commerce Optimization AI) brand promoted across the website,
  Studio, and CLI.
- IQVigilant URL corrected from `iqvigilant.dev` to `iqvigilant.ai` in all
  touchpoints.

---

## [0.8.5] — 2026-06-16

### Features

- **Dev-mode auto-migration** — `create_veloiq_app()` now calls `_sync_schema()` after
  `SQLModel.metadata.create_all()`. When `VELOIQ_DEV=1`, it detects columns present in the
  model but missing from the database table and issues `ALTER TABLE … ADD COLUMN` automatically,
  so adding a field to a model no longer causes a "no such column" crash at request time or
  requires a manual `veloiq db migrate` / `veloiq db upgrade` cycle in development. Outside dev
  mode the function logs a warning and points at the migration commands instead.

### Fixes

- **Auth CRUD routing** — `/user`, `/role`, `/tenant`, `/user_role`, and `/user_tenant` were
  registered without the `/api` prefix, while the frontend's generic dataProvider always
  requests resources under `/api`. New apps showed empty User/Role/Tenant lists with no error
  (the SPA static-file fallback silently served `index.html` for the mismatched path instead of
  404ing). `make_auth_router()` now returns `(auth_router, crud_router)`; the factory mounts
  `/auth/*` unprefixed and the CRUD router under `/api`, matching every other resource.
- **`veloiq new`** — the automatic `veloiq generate` step after scaffolding was invoking
  `python -m veloiq_framework.cli`, a package with no `__main__.py`, so it always failed
  silently. It now locates the real `veloiq` binary (falling back to the sibling of
  `sys.executable` when it's not on `$PATH`). `veloiq new` also now runs `veloiq build`
  automatically afterward, so a freshly scaffolded app's frontend is built and the app works
  immediately with just `veloiq run` — no manual `generate`/`build` step required.
- **UI — `DynamicResource` crash on non-array dataSource** — `filteredDataSource`,
  `columnFilters`, the crosstab data derivation, and `currentPageData` now all check
  `Array.isArray(tableProps.dataSource)` instead of `|| []`. The previous guard only caught
  `null`/`undefined`; other non-array truthy shapes still triggered
  `TypeError: e.map is not a function` in `buildStatsSummary` and `Y.forEach` in `chartData`
  on List, Show, Analyze, and crosstab pages.

---

## [0.8.3] — 2026-06-16

### Fixes

- **Menu rendering** — `CustomSider`, `HorizontalMenu`, `LayoutWrapper`, and
  `CommandCenterPortal` now guard every menu/journey transform with
  `Array.isArray()` checks. Previously, a transient non-array shape from
  `useMenu()` or a 403 from an unlicensed extension's `/api/journeys`
  endpoint (e.g. an installed-but-not-yet-licensed extension) could throw
  `X.forEach is not a function` and crash the whole layout.

---

## [0.8.2] — 2026-06-15

### Features

#### Named Query Creator — zero-code cross-model queries in Studio
A new dev-mode panel on every model's detail page in the Schema Browser lets developers
define cross-model read queries entirely in the browser — no Python coding required.

- **Declarative JSON storage** — queries are saved to `named_queries.json` in the module
  directory alongside `models.py`. The file is committed to source control and loaded by
  the framework at startup and code-generation time.
- **Relation-based JOINs** — joins are resolved via SQLAlchemy ORM relationships, not raw
  SQL. The framework discovers the correct relationship attribute automatically.
- **Field projection** — toggle individual columns from the root model and any joined model.
  Column aliases and display labels are customisable per-query; field types are read-only
  (inferred from the schema to avoid display inconsistencies).
- **Primary key guarantee** — the root model's pk column is always injected into the SELECT,
  ensuring every result row has a valid `eid` for show/edit navigation. The pk chip in the
  field picker is shown as locked and cannot be deselected.
- **Cross-model default filters** — SQL WHERE clauses baked in at query definition time,
  referencing any selected output column by its alias. Supports `eq`, `ne`, `contains`,
  `gt`, `gte`, `lt`, `lte`.
- **Multi-field sort** — an ordered list of `{field, asc/desc}` entries, fully applied as
  `ORDER BY col1 ASC, col2 DESC …` at the database level.
- **Auto-generate** — after every create or update, the studio automatically runs
  `veloiq generate` and streams the output. The new resource appears in the frontend as soon
  as generation completes, with no manual step required.
- **Light/dark mode toggle** — a theme toggle added to the Studio sidebar persists the
  preference in `localStorage` and respects `prefers-color-scheme` on first load.

#### i18n translation catalogue endpoint
- Added `GET /i18n/{locale}.json` endpoint served by the framework (no host-app code
  needed). Returns the compiled `.po` catalogue as a flat JSON object for the frontend
  i18n client.
- Added `/i18n/` to the auth-exempt path list so translation requests are never blocked by
  JWT middleware.

---

## [0.8.1] — 2026-06-15

### Features

#### VeloIQ Studio — browser-based developer dashboard
A new browser UI mounted automatically at `/veloiq-studio/` by `create_veloiq_app()`.
No host-app changes required; available whenever the server is running.

- **Schema Browser** — module/model tree with field and relation detail. Many-to-one FK
  parent references are shown in the Relations section alongside one-to-many and
  many-to-many ORM relations.
- **Contextual commands** — Add Model appears on the module page; Add Field, Add Relation,
  and Scaffold Page appear on the model page, all pre-filled with the selected context.
- **Add Field** — optional literals (`--options`), default value (`--default`), and
  nullable/required toggle.
- **Add Relation** — relation type selector (`many-to-one` / `many-to-many`) and optional
  min/max item cardinality inputs.
- **Dashboard and Search pages** — view current config and toggle models/fields.
- **Extensions page** — view installed extensions and enable/disable them.
- **Auto-generate** — every successful command automatically runs `veloiq generate` and
  refreshes the schema in the browser without a page reload.
- **Reload recovery** — when `uvicorn --reload` restarts the worker mid-command, the
  studio detects the dropped SSE stream, polls until the server is back, then completes
  the generate and refresh cycle.
- **Access control** — read access requires the `Admin` role; write access additionally
  requires `VELOIQ_DEV=true` in the environment.

### Fixes

- **`add-relation`** — disambiguation check now scopes FK detection to the specific model
  class body rather than the whole file, preventing false disambiguation when sibling
  models in the same file already reference the target table.
- **`veloiq generate`** — aborts immediately (with a clear error message) if
  `configure_mappers()` fails, preserving existing `*Schema.gen.ts` files instead of
  overwriting them with empty arrays.
- **`veloiq run`** — adds `--reload-delay 2` so watchfiles waits 2 seconds before
  reloading, giving multi-file CLI writes (e.g. `add-relation`) time to complete both
  file writes before the worker restarts.

---

## [0.8.0] — 2026-06-14

### Features

#### Model Builder CLI — `veloiq add-model`, `add-field`, `add-relation`
Three new interactive CLI commands let you grow your schema from the terminal
without hand-editing Python files or migration scripts:

- **`veloiq add-model`** — interactively define a new SQLModel class (name, table
  name, fields, base class) and write it directly into the right `models.py`; also
  handles models that live in the same file as existing ones
- **`veloiq add-field`** — add a field to an existing model and immediately run
  Alembic `autogenerate` + `upgrade` so the column lands in the database without
  a separate migration step
- **`veloiq add-relation`** — wire up a FK or many-to-many relation between any
  two models; auto-disambiguates `foreign_keys=` when multiple FK paths exist
  between the same pair of models; TUI integration via `[r]` on any model screen

All three commands are also launchable from the TUI.

#### `veloiq scaffold-page` — custom page overrides
- `veloiq scaffold-page <module> <model>` generates a custom React page component
  (list, show, or both) pre-wired to the framework's data hooks, so you can
  override DynamicList / DynamicShow for any resource without boilerplate
- The scaffold patches `custom_pages.ts` and `App.tsx` automatically

#### `veloiq check` — project health checks
- Scans the project for common issues: missing dashboard config, unindexed search
  models, models without descriptions; reports errors vs. hints with actionable
  suggestions
- Accessible from the TUI home screen and as a standalone CLI command

#### TUI — richer model inspection
- Model detail screen shows the **path to `models.py`**, field defaults, options
  (as `{label, value}[]` objects), and model docstrings
- Many-to-one FK relations now appear in the **Relations** section, not Fields
- Reverse references, endpoint summary, filter, and follow-relation navigation added
- `[a]` shortcut on a model screen opens `add-field` inline
- Horizontal dividers between sections for readability
- Custom page overrides (scaffolded via `scaffold-page`) are listed in model detail

#### Schema generator improvements
- Field `options` are now emitted as `{label, value}[]` typed objects instead of
  plain strings — no manual conversion needed in `{module}Schema.manual.ts`
- Model docstrings and field descriptions flow through to generated TypeScript comments
- Richer field defaults and inherited-base metadata included in generated schemas

#### Friendlier interactive app creation
- The "create new project" form shows each field's effective default as a dim hint
  (`admin`, `veloiq`, ports `8000`/`5173`, etc.) before you type
- **DB type** is now a ←/→ selector; press Enter to type any custom SQLAlchemy dialect
- DB host/port/user/password fields dim out automatically when SQLite is selected

#### Expanded database engine support
- `--db-type` (on `veloiq new` and `veloiq configure-db`) and the TUI selector now
  accept `sqlite`, `postgresql`, `mysql`, `mariadb`, `mssql`, `oracle`, `db2`,
  `informix`, and any other SQLAlchemy dialect string (e.g. `postgresql+asyncpg`)
- `dialect+driver` forms resolve the default port from the base dialect
- SQLite and PostgreSQL drivers ship with the framework; other engines require their
  driver (`pymysql`, `pyodbc`, `oracledb`, `ibm-db-sa`, `IfxAlchemy`)

### Fixes

- **UI** — relation tables now display the related entity's label instead of raw `eid`/`eid_to` values
- **UI** — config relations resolve correctly by `resourcePath` when `relationName` is absent
- **Alembic scaffold** — `naming_convention` added to `env.py` so constraint names are deterministic across databases
- **Alembic scaffold** — `render_as_batch=True` added so `ALTER TABLE` works on SQLite during migrations
- **Schema generator** — options emitted as `{label,value}[]` objects (was plain strings)

---

## [0.7.0] — 2026-06-11

### Features

#### Internationalisation (i18n)
- `veloiq_framework.utils.i18n_utils._()` — PO-file-based translation helper available in all custom endpoints and repositories
- Locale resolved per request from the `Accept-Language` header; per-catalog caching keyed on file mtime so edits are picked up without restart
- `VELOIQ_I18N_LOCALES_DIR` and `VELOIQ_I18N_DEFAULT_LOCALE` env vars (and matching `VeloIQConfig` fields) control catalog location and fallback locale
- Catalog lookup normalises underscores to spaces and strips extra whitespace, so `_("total_amount")` matches `msgid "total amount"`

#### Utilities package
- `veloiq_framework.utils` — new `i18n_utils`, `data_mgmt_utils`, and `views_utils` sub-modules available for use in custom endpoints and repositories
- `jm_config.ini` defaults wired in; i18n integration configurable via `VeloIQConfig`

#### Schema generator: system fields excluded from UI schemas
- `cwuri`, `creation_date`, and `modification_date` (fields inherited from `StandardEidModel`) are now excluded from all generated TypeScript schemas — they no longer appear as table columns or form inputs
- Fields that should remain hidden can be overridden per-model in `{module}Schema.manual.ts`

#### M2M relation schema generation
- `veloiq generate` now produces full TypeScript schemas for many-to-many relations, including automatic link-table discovery across all modules
- FK back-relations for link tables are filtered from generated schemas to avoid duplicate relation tabs

#### TUI improvements
- Interactive new-app creation from inside the TUI — answer prompts and the framework scaffolds, installs deps, and opens the project automatically
- Various TUI bug fixes

#### Error handling
- `_OrmModelUnavailable` exception raised when a model references a missing table or model class; prevents silent failures in generated API code

### Fixes

- **Primary key access** — `id` and `eid` fields both resolve correctly across CRUD operations
- **Command Center / menu** — many-to-many junction models are excluded from Command Center and sidebar menu
- **Schema generator** — models are matched by exact module path (not `startswith`) preventing cross-module class leakage when module names share a prefix
- **MultiPaneLayout** — panel sizes persist correctly on page refresh; legacy `pane[0]=...` search-param format handled to avoid layout reset

---

## [0.6.0] — 2026-06-05

### Features

#### Modular Extension Architecture
Pip-installable extension packages can now add modules, schemas, frontend pages,
and licensing to any host app **without modifying the host app's code**.

- `VeloIQExtension` base class + `veloiq.extensions` entry-point discovery — an
  extension declares itself in `pyproject.toml` and is loaded at app startup
- `veloiq new-extension <name>` scaffolds a complete extension package; each
  extension ships its own license module (RS256 JWT enforcement with grace period)
- `veloiq add-licensing` scaffolds license enforcement into a host app's own modules
- **Explicit per-app opt-in** via `veloiq.toml` `[extensions] enabled = [...]` —
  only listed extensions load, at both startup and `veloiq generate`, regardless
  of what is pip-installed. Manage with `veloiq extend-package` / `list-extensions`
- Extension frontend delivery: `veloiq generate` copies extension routes, page
  components, and user-menu items into the host app (`extensions.gen.tsx`)
- Per-resource Show-page overrides — extensions can replace `DynamicShow` for a
  specific resource via a generated `extensionShowComponents` map
- Extension user-menu items are grouped into a **Configurations** submenu

#### Journeys in Navigation & Command Center
- Journeys are auto-listed under their owning module in the sidebar and top menu,
  rendered with the Journey Runner icon (`NodeIndexOutlined`)
- Journeys are injected into the **Command Center** (Ctrl+G) via a recursive,
  generic injection pass

#### Crosstab View Types
- New `crosstab` and `editable-crosstab` view types for pivot-style display and
  inline editing of tabular data

#### Configurable Global View Settings — `veloiq.toml` `[views]`
- Tune how `DynamicResource` renders list / show / edit pages across the whole
  app: color schemas, default view types, gallery image sizes, relation row
  limits, action-button position, and more — served to the frontend via
  `GET /config/views`. Every key is optional and falls back to framework defaults

#### Frontend Configuration Context
- `NavConfigContext` exposes the navigation config to any component via
  `useNavConfig()` / `useNavModules()`
- Saved page-layout configurations now render in `DynamicShow` / `DynamicEdit`

#### Generator & CLI
- `veloiq add-module` always scaffolds `custom_api.py` and updates
  `navigation.config.json`
- Schema generator auto-discovers FK back-relations
- `publish-pypi.sh` — version-guarded release script that refuses to publish
  unless the Python and npm package versions match

### Fixes

- Backend error detail is now surfaced in frontend failure notifications instead
  of a generic message
- `DynamicList` reference cells no longer nest `<a>` inside `<a>`
- License enforcement and navigation config corrected for extension modules
- `license` field in `pyproject.toml` now uses an SPDX string

### Docs & Website

- New "Upgrading an existing app" guide in `getting-started.md`
- UI showcase gallery and documentation screenshots added to the website
- Documented the `crosstab` / `editable-crosstab` view types
- Scaffolded apps now pin `@juicemantics/veloiq-ui ^0.6.0`

---

## [0.5.0] — 2026-05-28

### Features

#### Command Center — Ctrl+G
A full-screen command palette and global search portal, triggered anywhere in
the app with **Ctrl+G**.

- Three-column layout: pinned navigation shortcuts, object search results, and command actions
- Fuzzy search across all enrolled models — results are ranked and navigable with the keyboard
- Pinned items and recent history shown in the empty state so common destinations are one keystroke away
- Keyboard-first: arrow keys select results, Enter navigates, Escape dismisses

#### Unified Page Layout Configuration
Dashboard, Show, and Edit pages now have a live drag-and-drop layout builder built in.

- Drag cells to reorder, resize panels, and configure which relations appear on each page
- Layout preferences are persisted per user
- Relations can be configured even when no layout has been explicitly set up yet
- New `CONFIGURE_LAYOUT` permission gates the builder UI: Admins and Managers can
  configure layouts; Viewers see the configured result but cannot change it

#### Interactive Project Explorer TUI — `veloiq` (no arguments)
Running `veloiq` bare inside a project directory launches a curses-based terminal UI
for exploring the full project structure without reading source files.

- Five screens: Home, Modules list, Module detail, Model detail, Search config
- Surfaces modules, models, fields, relations, dashboard cells, search enrollment,
  permissions, and ReBAC status
- Contextual CLI launcher: highlight any action and press Enter to run the corresponding
  `veloiq` command with a Y/N confirmation prompt

#### Three-File Manual Schema Override
`veloiq generate` now produces three files per module instead of one, making it safe
to customize frontend schemas without losing changes on the next regeneration.

| File | Lifecycle | Purpose |
|---|---|---|
| `{module}Schema.gen.ts` | Always overwritten | Raw generated output from model definitions |
| `{module}Schema.manual.ts` | Created once, never overwritten | Your hand-written overrides and additions |
| `{module}Schema.ts` | Always overwritten | Merged result — what the app consumes |

Override any field property (`showViewType`, `editViewType`, `label`, `options`, `valueColors`),
add virtual fields, or define synthetic models — all changes survive future `veloiq generate` runs.

### Tests

- Added a pytest automation suite (32 fast tests) covering API auth, CRUD endpoints,
  relation traversal, generator file output, and a CLI smoke test (`veloiq new` end-to-end)
- HTML report (`tests/results.html`) and JUnit XML generated on every run
- `run_tests.sh` at the repo root for one-command execution

### Sample App

- Configured rich field view types across all task-manager models:
  currency for cost fields, progress bar for `actual_progress`, star rating for `rating`,
  Markdown for description fields, colored tags for status / priority / role, and
  relative timestamps for `created_at` / `updated_at`

---

## [0.4.1] — 2026-04-xx

- Scaffold fix: generated frontend now installs `@juicemantics/veloiq-ui ^0.3.0`

## [0.4.0] — 2026-04-xx

- Bubble chart auto-sizes bubbles by the first numeric series value in Analyze views
- Global Module Portal (Ctrl+G predecessor) and centralized `navigation.config.json` system

## [0.3.4] — 2026-03-xx

- Required field validation and asterisk indicators on Create, Edit, and Show forms
- `veloiq generate` cross-module back-populate and `veloiq_user` FK resolution fix
- Return HTTP 422 (not 500) when a create payload fails model validation
