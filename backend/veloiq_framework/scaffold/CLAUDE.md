# CLAUDE.md — {{app_title}}

This project was generated with the [VeloIQ™ framework](https://github.com/cesarlugos1s/veloiq).

## Development standards

**Read and follow these standards before writing application code.** They are mandatory.

@docs/application-development-standards.md

## Specifications

**Before creating or changing a specification, or changing code, read and follow `docs/specification-workflow.md`.** It is mandatory.
Propose each change first and wait for approval; apply it without `--product-version` so it is recorded as `unreleased`.

## Project layout

```
backend/
  app/
    main.py               # App entry point — do not edit
    modules/              # Your feature modules live here
      <module>/
        models.py         # SQLModel table definition
        api.py            # Auto-generated CRUD endpoints — do not edit
        custom_api.py     # Custom endpoints (optional)
        admin/
          admin_views.py  # SQLAdmin views (optional)
  alembic/                # Database migrations
  .env                    # Local env vars (not committed)

frontend/
  src/
    allModels.gen.ts      # Auto-generated — do not edit
    pages/
      <module>/
        <module>Schema.gen.ts  # Auto-generated — do not edit
```

## Commands

```bash
# Add a new feature module
veloiq add-module <name>              # includes custom_api.py by default
veloiq add-module <name> --with-admin # also create admin/admin_views.py stub

# After adding or changing any model, or after installing an extension package
veloiq generate            # regenerates api.py + frontend TypeScript schemas;
                           # also syncs schemas from any installed extension packages
veloiq db migrate -m "..." # generates an Alembic revision for the change — skip
                           # this only if you already accepted the interactive
                           # migration prompt from add-model/add-field/add-relation
veloiq db upgrade          # applies the migration — without a revision to apply,
                           # this is a silent no-op and the new table won't exist

# If alembic.ini is missing (project built without `veloiq new`)
veloiq db init             # copies Alembic scaffold into backend/; run once

# Run the app (development)
veloiq run                 # backend at http://localhost:{{backend_port}}
cd frontend && npm run dev  # frontend at http://localhost:5173

# Run the app (production — single port, no Vite server needed)
veloiq build               # builds frontend/dist/ from frontend/src/
veloiq run                 # serves frontend + API at http://localhost:{{backend_port}}

# Extension packages (optional)
pip install <extension>    # e.g. pip install iqvigilant
veloiq generate            # sync the extension's schemas and nav config

# Add license enforcement to this app's own modules (optional)
veloiq add-licensing       # scaffolds app/modules/license/ + frontend/src/pages/license/
```

## How to add a feature

1. `veloiq add-module <name>` — creates the module skeleton
2. Edit `backend/app/modules/<name>/models.py` — define your SQLModel fields
3. `veloiq generate` — regenerates `api.py` and frontend schemas
4. `veloiq db migrate -m "..."` then `veloiq db upgrade` — generates and applies
   the Alembic migration that actually creates the database table (`db upgrade`
   alone does nothing without a revision to apply)
5. Add custom endpoints in `custom_api.py` (import `router` from `api.py`) — file is already created
6. Edit `frontend/src/navigation.config.json` to set menu label, icon, and display order

**Never edit `api.py` or `*.gen.ts` files** — they are overwritten by `veloiq generate`.

## Key conventions

- `TimestampedModel` — base class for all models; adds `id`, `created_at`, `updated_at`
- Table names use snake_case matching the module name (e.g., `inventory`)
- Auth tables use the `safem_` prefix — don't use it for app tables
- `eid` field in API responses equals `id` — used by the frontend for Refine compatibility
- `AUTH_SECRET` env var is required for JWT signing; set a long random string before deploying to production
- `DATABASE_URL` env var controls the database (defaults to SQLite)

## Relationships

Always use `jm_relationship` from `veloiq_framework` — **never** `relationship()` from SQLAlchemy or `Relationship` from SQLModel directly.

```python
from typing import TYPE_CHECKING, List, Optional
from sqlmodel import Field
from veloiq_framework import TimestampedModel, jm_relationship

if TYPE_CHECKING:                                       # avoids circular imports
    from app.modules.other.models import OtherModel
    from app.modules.items.models import Item

class MyModel(TimestampedModel, table=True):
    __tablename__ = "my_model"

    # FK column — always a plain Optional[int] field
    other_id: Optional[int] = Field(default=None, foreign_key="other.id")

    # Many-to-one (nullable)
    other: Optional["OtherModel"] = jm_relationship(back_populates="my_models")

    # One-to-many
    items: List["Item"] = jm_relationship(back_populates="my_model")

    # Self-referential
    parent_id: Optional[int] = Field(default=None, foreign_key="my_model.id")
    children: List["MyModel"] = jm_relationship(
        back_populates="parent",
        sa_relationship_kwargs={"foreign_keys": "[MyModel.parent_id]"},
    )
    parent: Optional["MyModel"] = jm_relationship(
        back_populates="children",
        sa_relationship_kwargs={
            "foreign_keys": "[MyModel.parent_id]",
            "remote_side": "[MyModel.id]",
        },
    )
```

Rules:
- `jm_relationship` accepts `back_populates`, `link_model`, and `sa_relationship_kwargs` — nothing else
- The FK column (`other_id`) and the relationship attribute (`other`) are **separate** fields
- Cross-module model references must be inside `if TYPE_CHECKING` to avoid import cycles
- Self-referential and multi-FK relationships need `sa_relationship_kwargs={"foreign_keys": [...]}` on both sides
- **Never add `from __future__ import annotations` to models.py** — it makes all annotations lazy strings, which breaks SQLModel's relationship resolution

## Access control

The framework supports four layers of access control — all opt-in per model:

**Layer 1 — Configurable roles** (defined in `main.py` via `VeloIQConfig(roles=[...])`).
Roles map to HTTP methods.  They are seeded on startup and editable in the admin UI.

**Layer 2 — Model-level exceptions** (`@model_access`): restrict which actions a role
may perform on one specific model.

```python
from veloiq_framework import model_access, TimestampedModel

@model_access(Viewer=["list", "show"])
class Invoice(TimestampedModel, table=True):
    ...
```

**Layer 3 — Field-level exceptions** (`veloiq_field`): control which roles can read
or write a specific field.

```python
from veloiq_framework import veloiq_field, TimestampedModel

class Employee(TimestampedModel, table=True):
    salary: float = veloiq_field(default=0.0, read_roles=["Admin"], write_roles=["Admin"])
```

**ReBAC — Row-level access** (`@rebac`): filter which rows a user can access.

```python
from veloiq_framework import rebac, rebac_subquery, TimestampedModel

@rebac(owner_field="created_by")          # user sees only their own rows
class Note(TimestampedModel, table=True):
    created_by: int = Field(foreign_key="veloiq_user.id")

@rebac(filter=lambda user, cls, session:  # inherit access from parent
           cls.folder_id.in_(rebac_subquery(Folder, user, session)))
class Document(TimestampedModel, table=True):
    folder_id: int
```

**Role access policies** (runtime, Admin-managed on the Role pages): each role can
have an allowlist or a blocklist of modules and models (Access Policy tab) and of
registered features (Feature Access tab). Don't re-implement these checks in app
code. Extension code checks a feature with
`veloiq_framework.access.feature_is_enabled(feature_key, config_section=..., config_key=...)`,
which combines its `jm_config.ini` switch with the user's role access.

After changing any model annotations run `veloiq generate` to update the API and
frontend schemas.

## Contextual help

Every List/Show/Create/Edit page automatically shows a "Help" drawer (top-right
of the app shell, non-modal), and the Dashboard page, each Dashboard cell, and
each Dashboard tab get their own small Help affordance too (the Dashboard cell/
tab ones are compact Popovers, not the main drawer, since many render at once).
Content is authored per page in the `veloiq_help_document` model (`page_key` =
`"<resource>:list"`, `"<resource>:show"`, `"<resource>:edit"`,
`"<resource>:create"`, `"<resource>:dashboard-cell"`, the fixed
`"_dashboard:main"`, or `"dashboard-tab:<tab id>"`), editable via its own
auto-generated admin page (username menu → Configurations → Help Content).

Some features also get a runnable action button (a `veloiq_help_action` row —
`action_key` from a fixed catalog like `create_new`, `go_to_edit`,
`pin_to_dashboard`, `export_csv`) that executes the same thing clicking the
real button would. Only safe, single-target actions are in the catalog —
Delete, Save, Duplicate, and settings-style panels are deliberately excluded
and stay description-only.

Every page already starts with a generic page-type template (covering shared
mechanics: view switching, bulk row actions, right-panel navigation, field
types, save/cancel) auto-seeded on first boot — so no page ever opens to an
empty drawer. When personalizing a specific page's doc, add only what's
actually specific to that page (its fields, its business meaning, any custom
actions) — don't rewrite the generic bullets. Use the document's related
"Actions" list (`veloiq_help_action` rows) for anything that should render as
a clickable button; never embed action buttons inline in the markdown body.
See `llms.txt` for the exact authoring contract for code assistants.

## Environment variables

See `.env.example` for all available variables. Copy it to `.env` before running:

```bash
cd backend && cp .env.example .env
```
