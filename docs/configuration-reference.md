# Configuration Reference

All VeloIQ configuration is handled through `VeloIQConfig`.  Every field
reads from an environment variable if not set explicitly, so you can configure
the app entirely through a `.env` file.

## Quick example

```python
from veloiq_framework import create_veloiq_app, VeloIQConfig

app = create_veloiq_app(VeloIQConfig(
    title="Acme Admin",
    database_url="postgresql://user:pass@localhost/acme",
    cors_origins=["http://localhost:5173"],
    admin_title="Acme Back-Office",
))
```

Or rely entirely on environment variables in your `.env`:

```
DATABASE_URL=postgresql://user:pass@localhost/acme
CORS_ORIGINS=http://localhost:5173,https://app.acme.com
VELOIQ_MODULES_DIR=app/modules
AUTH_SECRET=your-secret-key
```

And keep `main.py` to one line:

```python
from veloiq_framework import create_veloiq_app
app = create_veloiq_app()
```

## VeloIQConfig fields

### Database

| Field | Env var | Default | Description |
|---|---|---|---|
| `database_url` | `DATABASE_URL` | — | SQLAlchemy database URL. Required. |
| `echo_sql` | `ECHO_SQL` | `False` | Log all SQL statements to stdout. |
| `create_tables_on_startup` | — | `True` | Call `SQLModel.metadata.create_all()` on startup. Set to `False` when using Alembic migrations. |

### Application

| Field | Env var | Default | Description |
|---|---|---|---|
| `title` | — | `"VeloIQ App"` | FastAPI app title, shown in `/docs`. |
| `modules_dir` | `VELOIQ_MODULES_DIR` | `"app/modules"` | Path to the modules directory, relative to the working directory. |
| `static_dir` | — | `None` | Directory to mount at `/static`. |
| `serve_frontend` | — | `None` | Path to the built frontend dist folder (e.g. `\"../frontend/dist\"`). When set, FastAPI serves the React app at `/` — no separate Vite dev server needed. See **Production mode** below. |
| `extensions` | `VELOIQ_EXTENSIONS` | `None` → resolves from `veloiq.toml` | Allowlist of extension (entry-point) names this app loads. See **Extensions** below. |

### Production mode

When `serve_frontend` points to a directory that contains a built frontend
(`index.html` + `assets/`), FastAPI serves the React app directly at `/` —
no separate Vite dev server needed.  The same process handles both the API at
`/api/` and the user interface at `/`.

**Build the frontend:**

```bash
cd frontend
npm run build          # or:  veloiq build
```

This produces `frontend/dist/`.  The scaffolded `main.py` already wires it up:

```python
from pathlib import Path
from veloiq_framework import create_veloiq_app, VeloIQConfig

_frontend_dist = Path(__file__).parent.parent.parent / \"frontend\" / \"dist\"

app = create_veloiq_app(VeloIQConfig(
    serve_frontend=_frontend_dist if _frontend_dist.exists() else None,
))
```

**Run in production:**

```bash
veloiq run              # single process — API + UI on http://localhost:8000
```

When the dist does **not** exist, `serve_frontend` is `None` and the app starts
in development mode — you need a separate Vite dev server (`npm run dev`) on
port 5173.

In production mode the auth middleware only protects `/api/`, `/auth/me`, and
`/auth/change-password` — all other paths (React routes) pass through to the
SPA handler, which serves `index.html` for any unmatched path.  This means
React Router can handle client-side redirects to `/login` without the backend
interfering.

### Extensions (explicit opt-in)

A VeloIQ extension (e.g. `iqvigilant`) declares a `veloiq.extensions` entry
point, which makes it discoverable to *every* app in the same virtualenv. To
keep each app's surface explicit, an app loads **only** the extensions it opts
into — it does not auto-load whatever is pip-installed.

The enabled list is resolved with this precedence:

1. `VeloIQConfig(extensions=[...])` passed in code (an explicit list, including `[]`, wins).
2. `VELOIQ_EXTENSIONS` env var (comma-separated).
3. `[extensions].enabled` in the project's `veloiq.toml` (at the app root).
4. Empty — **no extensions load** (strict default).

`veloiq.toml` lives at the project root (next to `backend/` and `frontend/`):

```toml
[extensions]
enabled = ["iqvigilant"]
```

Manage it with the CLI (which edits `veloiq.toml` for you):

```bash
veloiq extend-package iqvigilant   # enable
veloiq remove-package iqvigilant   # disable
veloiq list-extensions             # installed vs. enabled
```

The same allowlist gates both app startup and `veloiq generate`, so the running
backend and the generated frontend never disagree about which extensions are
active. After enabling or disabling, run `veloiq generate` and restart.

### Global view settings (`[views]`)

The same `veloiq.toml` can carry a `[views]` table that tunes how the frontend
renders list / show / edit pages across the whole app. The backend serves it at
`GET /config/views`; the UI applies it in `DynamicResource`. Every key is
optional — anything you omit falls back to the framework's built-in default, so
a project with no `[views]` table behaves exactly as before.

```toml
[views]
modules_color_schema = "plain-color"   # or "color-coded"
models_color_schema  = "plain-color"
plain_color_base_hex = "#c2410c"        # base hue for plain-color; blank = grayscale
general_actions_button_position = "top-right"   # or "left" / "right"
relations_max_rows_to_load = 1000
analyze_server_aggregation_threshold = 10000
```

| Key | Default | Description |
|---|---|---|
| `modules_color_schema` | `"plain-color"` | `"color-coded"` gives each module its own color; `"plain-color"` uses one light/dark-aware color. |
| `models_color_schema` | `"plain-color"` | Same options, applied per model. |
| `plain_color_base_hex` | `""` (grayscale) | Base hex color used when a schema is `"plain-color"`. |
| `show_view_type` | framework default | Default view type for show forms (`table`, `editable-table`, `list`, `editable-list`, `csv`, `primary`, `primary-carousel`, `gallery`, `image`, `calendar`, `kanban`, `map`, `totals-details`). |
| `edit_view_type` | framework default | Default view type for edit forms (same options). |
| `list_view_type` | framework default | Default view type for list pages. |
| `file_list_view_type` | framework default | Default view type for file / attachment lists. |
| `gallery_image_width` | `180` | Width (px) of images in gallery views. |
| `gallery_image_height` | `140` | Height (px) of images in gallery views. |
| `relations_max_rows_to_load` | `1000` | Max rows loaded in a relation table, to cap latency on large relations. |
| `max_distinct_column_filter_values_to_ranges` | `20` | Above this many distinct numeric values, a column filter offers ranges instead of individual values. |
| `analyze_server_aggregation_threshold` | `10000` | Above this many rows, a list page's Analyze section aggregates on the server (`POST /api/<resource>/analyze`) and receives only the grouped values, instead of downloading every row into the browser. The chart shows the same numbers either way; charts that plot individual rows (scatter, bubble, 3D scatter, histogram, box plot) draw an evenly spaced sample of this many rows. Relation views are not affected. The `map` view uses the same number: above it, the map groups points into grid cells. |
| `maximum_columns_in_kanban_view` | `10` | The most columns a `kanban` view shows. With more distinct values (or value combinations) of the fields it splits by, the columns with the most records are kept. |
| `personalization_revisions_kept` | `50` | How many revisions of each personalization the [Personalization Console](personalization-console.md) keeps for comparing and restoring. |
| `map_tile_url` | `"https://tile.openstreetmap.org/{z}/{x}/{y}.png"` | Raster tile URL template of the `map` view's base map. The default is the public OpenStreetMap tile server (needs internet access). For an installation without internet access, or with its own tile server, enter that server's URL, for example `https://tiles.example.com/{z}/{x}/{y}.png`. |
| `map_tile_attribution` | `"© OpenStreetMap contributors"` | Credit shown under the map for the tile provider; change it together with `map_tile_url`. |
| `general_actions_button_position` | `"top-right"` | Where general action buttons sit on list / show / edit pages: `"top-right"`, `"left"`, `"right"`. |
| `add_tabs_for_non_configured_relations` | `true` | When `true`, forward relations not configured in `views_preferences.json` each get their own tab in show / edit forms. |
| `panes_layout_mode` | `"stack"` | Layout of the right-side panels opened by following a link: `"stack"`, `"breadcrumb"`, `"overlay"` or `"scroll"` (see [Side panel layouts](#side-panel-layouts)). |
| `panes_max_visible` | `2` | `"stack"` layout: how many panels stay fully visible (the main page counts as one); older ones collapse into narrow spines. |
| `panes_fixed_width` | `480` | Minimum width (px) of each page in the `"breadcrumb"`, `"overlay"` and `"scroll"` layouts; pages use any extra room. It is also the width the `"stack"` layout needs before it falls back to `"breadcrumb"`. |

The scaffolded `veloiq.toml` ships these keys as commented examples with the
same guidance, so you can uncomment and edit the ones you want to change. Apps
that enable an extension (e.g. `iqvigilant`) get the same settings on the
extension's pages automatically — they render through the host's `DynamicResource`.

### Side panel layouts

Following a link inside a list or show page opens the target record in a
right-side panel, so the user keeps their context. `panes_layout_mode` chooses
how those panels are arranged:

| Mode | Behaviour |
|---|---|
| `stack` (default) | Resizable split. Only the last `panes_max_visible` panels stay fully visible; older ones collapse into 40px spines that show the record label rotated. Clicking a spine restores that panel and closes the ones after it. Hovering a visible panel expands it. |
| `breadcrumb` | One side panel at a time next to the main page. The two share the width equally (each at least `panes_fixed_width`, shrinking together only if the window cannot fit both). Following a link replaces the panel's content and adds the previous record to a trail in the panel toolbar (e.g. *Project A › Task 12 › User Ana*); click a crumb to go back to it. |
| `overlay` | The main page and every panel are the same width, as wide as the window allows (never below `panes_fixed_width`), cascaded over each other about 24px apart so the edge of the earlier one stays visible. Click an edge strip to bring that page to the front; nothing is closed. |
| `scroll` | The main page and every panel share the width equally, never narrower than `panes_fixed_width`; beyond that the row scrolls horizontally and snaps to the newest panel. |

The `stack` layout falls back to `breadcrumb` when the viewport cannot fit one
`panes_fixed_width` panel after the spines are subtracted. In every mode the
panel buttons stay: open in full page, minimize, maximize and close. Maximize
and minimize hold until they are toggled off or the visible panel changes.

### System Configuration console

A **System Configuration** page is available in the user dropdown menu under
**Configurations → General Configuration** (route `/system-config`). It provides
an interactive UI for editing application-wide settings without manually editing
configuration files:

- **Logging** — console and log-file verbosity, and the log file's location and
  rotation (see [Logging](#logging) below), grouped into *Verbosity*, *Log file*
  and *File rotation*
- **Appearance** — `modules_color_schema`, `models_color_schema`, `plain_color_base_hex`
  (includes a color swatch preview and preset palette)
- **Views & Layout** — `show_back_of_cards` and all `[views]` table keys listed
  above, grouped into *View types*, *Gallery images*, *Table limits*, *Actions &
  tabs* and *Side panels*

The page reads from both `jm_config.ini` (`[logging]`, `[views]`) and
`veloiq.toml` (`[views]`). When you save, each file is updated atomically and
for `veloiq.toml` keys not yet present, descriptive comments are inserted
automatically. The page and its `GET`/`PUT /api/system-config` endpoints are part
of the framework; run `veloiq generate` to add the page and menu entry to an
existing app.

Extensions and app modules can add their own settings to the page by defining
`register_system_config()` in a module `factory.py` and calling
`veloiq_framework.system_config.register_system_config(entries)`.

> **Permission required:** Access to the System Configuration page requires the
> `CONFIGURE_LAYOUT` permission in the user's role. The built-in `Admin` and
> `Manager` roles include this by default.

### Layered `jm_config.ini`

`jm_obtain_config()` merges these files, each overriding the ones before it:

| Layer | File |
|---|---|
| VeloIQ | `veloiq_framework/jm_config.ini` |
| Enabled extensions, in `veloiq.toml` order | The extension's packaged ini (`VeloIQExtension.config_file`, e.g. IQVigilant's `modules/nlp/jm_config.ini`) |
| Host app | `config/jm_config.ini`, then `jm_config.ini`, in the app's working directory |

An extension's settings therefore have defaults in every host app that enables it, and the host app can override any of them in its own `jm_config.ini`. A few environment variables (`LLM_PROVIDER`, `VELOIQ_NLP_LOG_LEVEL`, `VELOIQ_LOG_DIR`, ...) override all files.

### Logging

Framework and extension code logs through `jm_log(relevance, *message)`. Each
call has a **relevance** level (lower is more important; by convention 1 = errors,
2 = warnings, 3 = info, 4 = debug, 5 = trace). A message is emitted only when its
level is at or below the configured threshold.

`jm_log` always prints to the console. By default it also appends the same message,
without colour codes, to a rotating log file. All settings live in the `[logging]`
section of `jm_config.ini` and are editable on the System Configuration page; changes
apply immediately, without a restart.

| Key | Default | Description |
|-----|---------|-------------|
| `log_up_to_relevance` | `2` | Console threshold. |
| `log_to_file` | `true` | Also write log lines to a file. |
| `file_log_up_to_relevance` | console level | File threshold, independent of the console (e.g. console `2`, file `4`). |
| `log_dir` | `logs` | Directory for the log file (see below). |
| `log_file_name` | `veloiq.log` | File name inside `log_dir`; any directory part is ignored. |
| `log_max_bytes` | `10485760` | Rotate the file at this size (10 MB). `0` disables rotation. |
| `log_backup_count` | `5` | Rotated files kept (`veloiq.log.1`, `.2`, …) before the oldest is deleted. |

**Location.** `<app working directory>/logs/veloiq.log` — the directory uvicorn is
started from, normally the app's `backend/`. A relative `log_dir` must stay inside the
application directory (`../elsewhere` is rejected). An absolute path is accepted only
when set by an operator through the `VELOIQ_LOG_DIR` environment variable, which also
overrides `log_dir` from the ini file. If the file cannot be opened, one warning is
printed to stderr and logging continues on the console only. Add `logs/` to the host
app's `.gitignore`.

**Line format.** The first column is the id of the authenticated user whose request
produced the line, or `0` when there is none (startup, unauthenticated paths, threads
started outside a request), so lines from concurrent users can be told apart.

```text
# console
7 | 85.20 | 0.00 | message
# file
7 | 2026-09-19 10:40:19,036 | rel=2 | 85.20 | 0.00 | message
```

The remaining columns are the process CPU time in seconds, the CPU time since the
previous logged line, and the message. Both are CPU time, not wall-clock time, so
waiting on the database or an LLM does not show up in them; compare the file's
timestamps for that. Multi-line messages (SQL, dumps) carry the prefix on their first
line only.

The user id comes from a context variable set by `auth_middleware` for the duration
of a request (`veloiq_framework.utils.log_context`: `set_log_user`, `reset_log_user`,
`get_log_user`). Code that starts its own thread or background task should copy the
context (for example `contextvars.copy_context().run(...)`) to keep the id.

### CORS

| Field | Env var | Default | Description |
|---|---|---|---|
| `cors_origins` | `CORS_ORIGINS` | `["*"]` | Comma-separated list of allowed origins. |

### Auth

| Field | Env var | Default | Description |
|---|---|---|---|
| `auth_enabled` | `AUTH_ENABLED` | `True` | Enable JWT Bearer token middleware. |
| `auth_secret` | `AUTH_SECRET` | `"change-me"` | Secret key for JWT signing. Change in production. |
| `auth_algorithm` | `AUTH_ALGORITHM` | `"HS256"` | JWT algorithm. |
| `auth_token_expire_minutes` | `AUTH_TOKEN_EXPIRE_MINUTES` | `10080` (7 days) | Token validity in minutes. |

### Admin panel

| Field | Env var | Default | Description |
|---|---|---|---|
| `admin_title` | — | Same as `title` | Title shown in the SQLAdmin back-office. |
| `admin_logo_url` | — | `None` | URL of the logo image in the admin panel. |
| `admin_templates_dir` | — | `None` | Custom Jinja2 templates directory for SQLAdmin. |

## Page layout configuration

VeloIQ stores all layout configuration in a single file: `views_preferences.json` in the backend root.

### Dashboard layout

The dashboard tab/cell grid is stored under the `user:all.__dashboard__` key:

```json
{
  "user:all": {
    "__dashboard__": {
      "tabs": [
        {
          "id": "...",
          "module": "projects",
          "name": "Projects",
          "cells": [
            {
              "id": "...",
              "model": "project",
              "source_type": "model",
              "row": 0,
              "col": 0,
              "view_type": null,
              "html_style": "",
              "min_width": null,
              "max_width": null,
              "min_height": null,
              "max_height": null
            }
          ]
        }
      ]
    }
  }
}
```

`source_type` is one of `"model"`, `"named_query"`, `"field"`, `"relation"`, or `"custom"`.

Use `veloiq add-dashboard` to add or remove models from the dashboard without editing the JSON manually.

### Show and edit page section layout

When a model has view configuration rows (defined via the `GET /views/configurations/{model}` endpoint), the show and edit pages render fields and relations as a configurable grid of named sections. Users can reposition sections by dragging or using the arrow buttons in each section header.

The rows come from the page configurations of VeloIQ, the enabled extensions and the host app's `config/page_configs.json`, merged in that order. A page configuration is keyed `<resource>:show` or `<resource>:edit` (a model's table name or a [non-model data resource](non-model-data-resources.md)'s name). Each section sits at a `grid_row`/`grid_col` of the page and lays out its entries in a table of `row`/`column` cells; several entries in the same cell are stacked in the order listed. The example below puts a product's image in a first column and its data next to it:

```json
{
  "schema_version": "1.0",
  "configs": {
    "storefront_products:show": {
      "model": "storefront_products",
      "view_type": "show",
      "sections": [
        {
          "id": "product", "name": "Product", "grid_row": 1, "grid_col": 1,
          "entries": [
            { "kind": "attribute", "key": "image_url", "row": 1, "column": 1, "show_label": false, "view_type": "read-only-image-url" },
            { "kind": "attribute", "key": "name", "row": 1, "column": 2 },
            { "kind": "attribute", "key": "unit_price", "row": 1, "column": 2 }
          ]
        }
      ]
    }
  }
}
```

An entry's `kind` is `attribute` (a field), `relation`, `view` or `nlsentence`. Its `view_type` is:

- for a relation, the relation view type (`table`, `totals-details`, `gallery`…);
- for a field, a field view type. A `read-only-*` type (e.g. `read-only-image-url`, `read-only-currency`) sets how the value is shown on the show page. An `editable-*` type makes the field editable in place on the show page, for users who may edit the record.

On a record the user may only read, the page's fields are read-only, but its relations' views stay usable (switching views, totals/details, opening related records); what the user may do with the related rows depends on their own permissions.

User position overrides are saved automatically to `views_preferences.json` under the model's resource key:

```json
{
  "user:all": {
    "project": {
      "current_view_name": "default view",
      "views": {
        "default view": {
          "ShowLayoutGrid": {
            "cells": [
              { "id": "general", "row": 0, "col": 0, "min_width": null, "min_height": null }
            ]
          },
          "EditLayoutGrid": {
            "cells": [...]
          }
        }
      }
    }
  }
}
```

`ShowLayoutGrid` is the preference type for show pages; `EditLayoutGrid` is for edit pages.

### Configuration methods

Without the pro version (Vantage), layout can be configured by:

- **JSON editing** — directly edit `views_preferences.json` for dashboard layout, or implement the `GET /views/configurations/{model}` endpoint to return `ViewConfigRow` arrays for show/edit section layout.
- **Section controls** — on any show or edit page that has section layout configured, users can reposition sections using the arrow buttons in each section's header. Changes are saved automatically.
- **Cell config drawer** — accessible from the gear icon in each dashboard cell or section header; controls min/max width, height, and inline styles.

> **Permission required:** The section controls (move arrows, resize handles) and cell config drawer are only shown to users whose role includes the `CONFIGURE_LAYOUT` permission. The built-in `ALL_METHODS` and `WRITE_METHODS` constants include this permission; `READ_METHODS` does not. Roles built from `READ_METHODS` alone (e.g. Viewer) will see the layout without any configuration controls.

### Migrating from legacy layout files

Older projects generated before the unified layout system may have a separate `config/views_configuration.json` file for dashboard configuration. Run the migration command to consolidate it:

```bash
veloiq migrate
```

This reads the dashboard layout from `config/views_configuration.json`, merges it into `views_preferences.json`, and renames the old file to `config/views_configuration.json.bak`.

```bash
veloiq migrate --dry-run   # preview changes without modifying files
```

`veloiq generate` will remind you to run this command if an unmigrated file is detected.

## Database migrations with Alembic

For production use, disable table auto-creation and manage schema changes
with Alembic:

```python
app = create_veloiq_app(VeloIQConfig(
    create_tables_on_startup=False,
))
```

```bash
veloiq db migrate -m "add product table"   # create a new revision
veloiq db upgrade                           # apply pending migrations
veloiq db history                           # show revision history
veloiq db current                           # show current revision
```

## Internationalisation (i18n)

VeloIQ includes a PO-file-based translation system. The same catalogs serve backend code (the `_()` helper) and the UI (`window._`, loaded from `GET /i18n/{locale}.json`).

### Layered catalogs

VeloIQ and every extension ship their own catalogs, one `messages.po` per locale holding both their backend and their frontend UI strings. A host app keeps only its own strings and the ones it wants worded differently. Lookups go through these layers, highest priority first:

| Layer | Catalogs |
|---|---|
| Host app | `i18n_locales_dir` (default `config/internationalization/locales`, relative to `backend/`) |
| Enabled extensions, in `veloiq.toml` order | `<extension package>/locales/` (`VeloIQExtension.locales_dir`) |
| VeloIQ | `veloiq_framework/locales/` |

The first layer with a translation wins, so a host app overrides any VeloIQ or extension string by adding the same `msgid` with its own `msgstr`. A locale is available when any layer has a catalog for it: a host app can add, say, `fr` for its own strings alone, and every string no layer translates to French falls back to the English catalogs, then to the source text. A regional catalog (`es_MX`) needs only the strings that differ from its base language (`es`).

Two commands keep catalogs in step:

```bash
# Package maintainers: add a package's new _() strings (backend .py and frontend .ts/.tsx) to its catalogs
veloiq i18n extract backend/veloiq_framework --source packages/ui/src
veloiq i18n extract backend/iqvigilant --check     # CI: fail on missing or untranslated strings

# Host apps created before layered catalogs: keep only the app's own strings and overrides,
# moved from frontend/public/i18n/<locale>.json into the host app's messages.po
veloiq i18n migrate --dry-run
veloiq i18n migrate
```

Until `veloiq i18n migrate` runs, a host app's legacy `frontend/public/i18n/<locale>.json` is still served, above the packages' catalogs and below the host app's own `messages.po`.

| Field | Env var | Default | Description |
|---|---|---|---|
| `i18n_locales_dir` | `VELOIQ_I18N_LOCALES_DIR` | `config/internationalization/locales` | Path to the directory that contains per-locale subdirectories (resolved relative to the working directory at startup). |
| `i18n_default_locale` | `VELOIQ_I18N_DEFAULT_LOCALE` | `en` | Fallback locale used by `_()` when no request locale has been set (see the note below). |

The expected directory layout is:

```
config/
  internationalization/
    locales/
      en/
        LC_MESSAGES/
          messages.po
      es/
        LC_MESSAGES/
          messages.po
```

Import and call `_()` in any custom endpoint or repository:

```python
from veloiq_framework.utils.i18n_utils import _

def my_function():
    label = _("sales_price")          # looks up msgid in the active locale's catalog
    title = _("Total Amount", locale="es")  # explicit locale override
```

The framework exposes the translation primitives but does **not** install any middleware that auto-detects the request locale. `_()` resolves against the locale set for the current request via `set_request_locale()`; if nothing has set it, `_()` falls back to `i18n_default_locale`. Applications (or modules) that want per-request localization must set the locale themselves at the start of each request:

```python
from fastapi import Query, Request
from veloiq_framework.utils.i18n_utils import (
    set_request_locale, reset_request_locale, resolve_locale_from_accept_language,
)

@router.get("/things/{thing_id}")
def get_thing(thing_id: int, request: Request, lang: str | None = Query(None)):
    locale = lang or resolve_locale_from_accept_language(request.headers.get("accept-language"))
    token = set_request_locale(locale)
    try:
        ...                       # every _() in this call now resolves to `locale`
    finally:
        reset_request_locale(token)
```

> **Streaming caveat:** for `StreamingResponse`, set the locale in the **async** request handler (so each per-chunk `copy_context()` inherits it), **not** inside the body generator — setting/resetting it inside the generator raises `ValueError: <Token …> was created in a different Context` and the locale will not persist across chunks.

The `GET /i18n/{locale}.json` route used by the frontend i18n client serves the merged catalog of all layers for an explicit locale, with the merged English catalog underneath, and is independent of the request-locale context above. Catalog files are parsed on first use and cached; edits on disk are picked up automatically (the cache is keyed on file mtime).

> **Path resolution note:** `VELOIQ_I18N_LOCALES_DIR` is resolved relative to the process working directory when `create_veloiq_app()` is called. If you run `veloiq run` from the `backend/` subdirectory instead of the project root, set an absolute path or a `../`-relative path in your `.env` to point to the shared catalogs:
>
> ```bash
> VELOIQ_I18N_LOCALES_DIR=../config/internationalization/locales
> ```

## Environment variable reference

```bash
# Required
DATABASE_URL=postgresql://user:password@localhost/dbname

# Optional
VELOIQ_MODULES_DIR=app/modules
CORS_ORIGINS=http://localhost:5173,https://yourdomain.com
AUTH_ENABLED=true
AUTH_SECRET=your-secret-key-here
AUTH_ALGORITHM=HS256
AUTH_TOKEN_EXPIRE_MINUTES=60
ECHO_SQL=false
VELOIQ_EXTENSIONS=iqvigilant   # comma-separated; overrides veloiq.toml (usually unset)
VELOIQ_LOG_DIR=/var/log/myapp  # log file directory; the only way to use an absolute path
VELOIQ_NLP_LOG_LEVEL=2         # overrides [logging] log_up_to_relevance

# i18n
VELOIQ_I18N_LOCALES_DIR=../config/internationalization/locales
VELOIQ_I18N_DEFAULT_LOCALE=en
```

### The `primary-carousel` view type

`primary-carousel` is the `primary` view (each record shown as its own page) with a carousel layout: one record at a time, moved with the arrows or the keyboard's left and right keys. It works wherever `primary` does: a list page (`list_view_type`, or `view_type` in a page or view configuration) and a relation on a show or edit page (`showViewType` / `editViewType`).

- A dropdown above the carousel lists the records by title (the same title as their show page); it is searchable and shows more titles as it is scrolled. Choosing one moves the carousel to it.
- The carousel's badge shows the position in the list, as `5 / 250`.
- The title's link opens the record's full page in a new browser tab.
- On a list page the search and filters of the page apply, and the whole list is loaded (500 records per request), so the position, the total and the dropdown cover the filtered list.
- A host application can add content under each record with `registerPrimaryCarouselFooter(resource, Footer)` (from `@juicemantics/veloiq-ui`); the footer receives the `record` and `removeRecord()`, which takes the record out of the carousel (for example after the user decided on it).
- In backend-rendered results (natural language sentences) `primary-carousel` is shown as `primary`, scrolling vertically.
