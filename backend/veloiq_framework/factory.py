"""create_veloiq_app() — the VeloIQ application factory.

New framework applications call this once and get back a fully-configured
FastAPI instance::

    # myapp/main.py
    from veloiq_framework import create_veloiq_app
    app = create_veloiq_app()          # DATABASE_URL read from env

    # Or with explicit config:
    from veloiq_framework import create_veloiq_app, VeloIQConfig
    app = create_veloiq_app(VeloIQConfig(
        title="Acme Admin",
        database_url="postgresql://user:pass@localhost/acme",
        modules_dir="app/modules",
    ))

The returned ``app`` is a standard FastAPI instance — you can add your own
routes, middleware, or dependencies on top.
"""
import os
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlmodel import SQLModel

# Load .env before anything else so VeloIQConfig field defaults (which read
# os.environ at construction time) see the values from the file.  This must
# run at import time because VeloIQConfig is often constructed as a call
# argument — i.e. evaluated before create_veloiq_app() body executes.
try:
    from dotenv import load_dotenv as _load_dotenv
    _load_dotenv(dotenv_path=".env")
except ImportError:
    pass

from veloiq_framework.config import VeloIQConfig
from veloiq_framework.extensions import discover_extensions, order_extensions
from veloiq_framework.load_app_and_extension_modules import load_factory_events, load_modules


def create_veloiq_app(
    config: VeloIQConfig | None = None,
    **kwargs,
) -> FastAPI:
    """Create and return a fully configured VeloIQ FastAPI application.

    Parameters
    ----------
    config:
        A :class:`VeloIQConfig` instance.  If omitted, one is constructed from
        environment variables and any keyword arguments passed here.
    **kwargs:
        Forwarded to :class:`VeloIQConfig` when *config* is not provided.

    Returns
    -------
    FastAPI
        A configured application ready to be served by uvicorn.

    Raises
    ------
    ValueError
        If no database URL can be determined.
    """
    cfg = config if config is not None else VeloIQConfig(**kwargs)

    # ── Auth-disable guard ────────────────────────────────────────────────────
    if not cfg.auth_enabled or os.environ.get("VELOIQ_AUTH_DISABLED", "").lower() in ("1", "true"):
        raise RuntimeError(
            "VeloIQ: authentication cannot be disabled.\n"
            "Remove auth_enabled=False from VeloIQConfig and VELOIQ_AUTH_DISABLED from your .env,\n"
            "then run:  veloiq migrate"
        )

    if not cfg.database_url:
        raise ValueError(
            "No database URL configured. Set the DATABASE_URL environment variable "
            "or pass database_url=... to create_veloiq_app() / VeloIQConfig()."
        )

    # ── Database engine ───────────────────────────────────────────────────────
    from sqlalchemy import create_engine
    from veloiq_framework.db import _set_engine
    engine_kwargs: dict = {"echo": cfg.echo_sql}
    if cfg.database_url.startswith("sqlite"):
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    engine = create_engine(cfg.database_url, **engine_kwargs)
    _set_engine(engine)

    # ── Discover extensions (explicit per-app opt-in) ─────────────────────────
    # An installed extension loads only if this app enables it — via
    # cfg.extensions, the VELOIQ_EXTENSIONS env var, or veloiq.toml. With none
    # of those configured, no extensions load (strict default).
    from veloiq_framework.extension_registry import read_enabled_extensions
    enabled_extensions = (
        cfg.extensions if cfg.extensions is not None else read_enabled_extensions()
    )
    extensions = discover_extensions(enabled_extensions)

    # ── Translation catalogs ──────────────────────────────────────────────────
    # Layered lowest priority first: VeloIQ's own, each enabled extension's
    # (in the order the app enables them), then the host app's. Configured
    # here, before modules load, since model and module code calls _() at
    # import time.
    from veloiq_framework.utils.i18n_utils import configure_i18n
    _ordered_extensions = order_extensions(extensions, enabled_extensions)
    configure_i18n(
        locales_dir=str(cfg.i18n_locales_dir.resolve()),
        default_locale=cfg.i18n_default_locale,
        extension_locales_dirs=[
            d for d in (ext.resolved_locales_dir() for ext in _ordered_extensions) if d is not None
        ],
    )

    # ── jm_config.ini layers ─────────────────────────────────────────────────
    # Same order as the catalogs: VeloIQ's jm_config.ini, each enabled
    # extension's packaged one, then the host app's (see jm_obtain_config).
    from veloiq_framework.utils.data_mgmt_utils import configure_jm_config
    configure_jm_config([
        f for f in (ext.resolved_config_file() for ext in _ordered_extensions) if f is not None
    ])

    # ── banners.json layers ──────────────────────────────────────────────────
    # Each enabled extension's packaged banners.json, then the host app's own.
    from veloiq_framework.banners.definitions import configure_banner_files
    configure_banner_files([
        f for f in (ext.resolved_banners_file() for ext in _ordered_extensions) if f is not None
    ])

    # ── page_configs.json layers ─────────────────────────────────────────────
    # VeloIQ's own, each enabled extension's packaged one, then the host app's.
    from veloiq_framework.merge_layered_page_configs import configure_extension_page_configs_files
    configure_extension_page_configs_files([
        f for f in (ext.resolved_page_configs_file() for ext in _ordered_extensions) if f is not None
    ])

    # ── Lifespan ──────────────────────────────────────────────────────────────
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # VeloIQ's own System Configuration entries register first, so they lead
        # the console; module/extension factories then add theirs.
        from veloiq_framework.system_config.baseline import register_baseline_system_config
        register_baseline_system_config()
        load_factory_events(cfg.modules_dir)
        yield

    # ── FastAPI app ───────────────────────────────────────────────────────────
    app = FastAPI(title=cfg.title, lifespan=lifespan)

    # ── Static files ──────────────────────────────────────────────────────────
    if cfg.static_dir and Path(cfg.static_dir).exists():
        app.mount("/static", StaticFiles(directory=str(cfg.static_dir)), name="static")

    # ── Core framework assets (/veloiq-assets/) ─────────────────────────────────
    # Unconditional, extension-independent static mount for framework-shipped
    # assets (e.g. the vendored Plotly.js runtime) that shared UI components
    # need regardless of which extensions a host app has enabled.
    _core_assets_dir = Path(__file__).parent / "static_assets"
    if _core_assets_dir.exists():
        app.mount(
            "/veloiq-assets",
            StaticFiles(directory=str(_core_assets_dir)),
            name="veloiq_assets",
        )

    # ── Extension static bundles (/ext/{name}/) ───────────────────────────────
    for ext in extensions:
        static_path = ext.resolved_static_dir()
        if static_path:
            app.mount(
                f"/ext/{ext.name}",
                StaticFiles(directory=str(static_path)),
                name=f"ext_{ext.name}",
            )
            print(f"  📦 Static: /ext/{ext.name}/ → {static_path}")

    # ── CORS ──────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["x-total-count", "content-range"],
    )

    # ── Auth middleware ───────────────────────────────────────────────────────
    _add_auth_middleware(app, cfg, tuple(prefix for extension in extensions for prefix in getattr(extension, "public_path_prefixes", ())))

    # ── Request locale ────────────────────────────────────────────────────────
    app.add_middleware(_RequestLocaleMiddleware)

    # ── SQLAdmin ──────────────────────────────────────────────────────────────
    from sqladmin import Admin

    # Monkey-patch get_object_identifier to use ORM attribute names (Column.key)
    # instead of physical DB column names (Column.name).
    # SQLModel sa_column aliasing means physical column names like 'jm_eid'
    # differ from model attributes like 'eid'; without this patch SQLAdmin's
    # _build_url_for and list views crash with AttributeError.
    # We must patch every module that imports get_object_identifier by name,
    # because `from X import Y` creates a local binding that our helpers.py
    # patch can't reach.
    def _patched_get_object_identifier(obj):
        from sqlalchemy import inspect as _sqa_inspect
        mapper = _sqa_inspect(type(obj))
        pk_cols_physical = {c.name for c in mapper.primary_key}
        values = []
        for prop in mapper.column_attrs:
            if prop.columns[0].name in pk_cols_physical:
                values.append(str(getattr(obj, prop.key)))
        if len(values) == 1:
            return values[0]
        return ";".join(values) if values else "?"
    import sqladmin.helpers as _sqladmin_helpers
    import sqladmin.models as _sqladmin_models
    import sqladmin.application as _sqladmin_application
    import sqladmin.forms as _sqladmin_forms
    import sqladmin.fields as _sqladmin_fields
    import sqladmin.ajax as _sqladmin_ajax
    _sqladmin_helpers.get_object_identifier = _patched_get_object_identifier
    _sqladmin_models.get_object_identifier = _patched_get_object_identifier
    _sqladmin_application.get_object_identifier = _patched_get_object_identifier
    _sqladmin_forms.get_object_identifier = _patched_get_object_identifier
    _sqladmin_fields.get_object_identifier = _patched_get_object_identifier
    _sqladmin_ajax.get_object_identifier = _patched_get_object_identifier

    # Also override in template globals (Jinja2 templates use their own copy)
    _admin_get_object_identifier_patch = _patched_get_object_identifier
    from starlette.middleware.sessions import SessionMiddleware
    from veloiq_framework.auth.sqladmin_auth import VeloIQAdminAuth
    app.add_middleware(SessionMiddleware, secret_key=cfg.auth_secret)
    admin_kwargs: dict = {
        "title": cfg.admin_title or cfg.title,
        "authentication_backend": VeloIQAdminAuth(cfg),
    }
    if cfg.admin_logo_url:
        admin_kwargs["logo_url"] = cfg.admin_logo_url
    if cfg.admin_templates_dir and Path(cfg.admin_templates_dir).exists():
        admin_kwargs["templates_dir"] = str(cfg.admin_templates_dir)
    admin = Admin(app, engine, **admin_kwargs)
    # Fix template get_object_identifier to use Python attr names
    admin.templates.env.globals["get_object_identifier"] = _admin_get_object_identifier_patch

    # ── Auth admin views ──────────────────────────────────────────────────────
    from veloiq_framework.auth.admin import AUTH_ADMIN_VIEWS
    for view in AUTH_ADMIN_VIEWS:
        admin.add_view(view)

    # ── Module loading ────────────────────────────────────────────────────────
    load_modules(app, admin, cfg, extensions=extensions)

    # ── The framework's own UI features (role feature policies and portal profiles name them) ──
    from veloiq_framework.portals import register_framework_ui_features
    register_framework_ui_features()

    # ── Access policies on SQLAdmin views (all modules are registered now) ───
    from veloiq_framework.access.sqladmin import patch_admin_views
    patch_admin_views(admin, cfg)

    # ── Table creation & seeding (after all modules + extensions loaded) ──────
    if cfg.create_tables_on_startup and not _alembic_owns_schema(engine):
        # Ensure auth tables are registered before create_all
        from veloiq_framework.auth import models as _auth_models  # noqa: F401
        from veloiq_framework.help import models as _help_models  # noqa: F401
        from veloiq_framework.access import models as _access_models  # noqa: F401
        from veloiq_framework.personalization_console import personalization_plan_models as _plan_models  # noqa: F401
        from veloiq_framework.shared_connection_registry import connection_registry_models as _registry_models  # noqa: F401
        _create_tables_safe(engine)
        _sync_schema(engine)
    from veloiq_framework.auth.utils import seed_admin_user_if_needed, seed_roles
    seed_roles(engine, cfg.roles)
    # GET is now checked against role methods; give it once to roles that
    # never had it so they keep reading as before.
    from veloiq_framework.access.store import migrate_role_read_methods
    migrate_role_read_methods(engine)
    seed_admin_user_if_needed(engine, cfg.admin_username, cfg.admin_password)
    from veloiq_framework.help.seed import seed_help_documents
    seed_help_documents(engine)

    # ── Core endpoints ────────────────────────────────────────────────────────
    _register_core_endpoints(app, engine, cfg, extensions=extensions)

    # ── VeloIQ Studio ─────────────────────────────────────────────────────────
    _mount_studio(app, cfg)

    # ── External portals' built frontends at /portals/<site>/ ─────────────────
    from veloiq_framework.portals.serve_built_portals import mount_built_portals
    mount_built_portals(app)

    # ── Host app frontend (production) — must be last so API routes win ───────
    _mount_frontend(app, cfg)

    return app


# ---------------------------------------------------------------------------
# Alembic ownership check
# ---------------------------------------------------------------------------

def _alembic_owns_schema(engine) -> bool:
    """True once Alembic has started tracking *this specific database*.

    ``_create_tables_safe``/``_sync_schema`` below create/alter tables
    directly from SQLModel metadata, entirely outside Alembic's tracking.
    If a table gets created this way before ``veloiq db migrate`` ever runs
    for it, the next autogenerate diffs against a DB that already has the
    table — so it only records the *remaining* diff (e.g. a constraint added
    later), never the original ``CREATE TABLE``. Any later ``alembic upgrade
    head`` against a genuinely fresh database then fails, since that
    ``CREATE TABLE`` was silently lost from migration history.

    Detected via the presence of Alembic's own ``alembic_version`` table
    (created by the first-ever ``veloiq db upgrade`` against a database) —
    not by looking for ``alembic.ini`` on disk, since ephemeral test/dev
    databases that intentionally never run migrations (e.g. this framework's
    own test suite) must keep the old auto-create-on-boot convenience.
    Set ``VELOIQ_FORCE_AUTO_SCHEMA=1`` to opt back into the old behavior
    unconditionally.
    """
    import os
    if os.environ.get("VELOIQ_FORCE_AUTO_SCHEMA", "").lower() in ("1", "true", "yes"):
        return False
    from sqlalchemy import inspect as _sa_inspect
    try:
        return "alembic_version" in _sa_inspect(engine).get_table_names()
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Table creation — tolerates pre-existing tables with incompatible schemas
# ---------------------------------------------------------------------------

def _create_tables_safe(engine) -> None:
    """Create all SQLModel tables, skipping tables that already exist.

    Unlike SQLModel.metadata.create_all(), this creates tables one at a time
    so that a FK constraint mismatch on a generated link table (e.g. when the
    app points to an existing database whose PKs don't follow the VeloIQ `id`
    convention) logs a warning instead of crashing the whole application.
    """
    import logging
    from sqlalchemy.exc import NoReferencedTableError
    logger = logging.getLogger("veloiq")

    try:
        tables = list(SQLModel.metadata.sorted_tables)
    except NoReferencedTableError as exc:
        logger.warning(
            "Could not sort tables by FK dependency (%s) — "
            "falling back to unsorted order. Check for dangling foreign_key references in your models.",
            exc,
        )
        tables = list(SQLModel.metadata.tables.values())

    for table in tables:
        try:
            table.create(engine, checkfirst=True)
        except Exception as exc:
            logger.warning(
                "Could not create table '%s': %s — "
                "this table may already exist with a different schema. "
                "Run `veloiq db migrate && veloiq db upgrade` to reconcile.",
                table.name, exc,
            )


# Schema synchronisation — detect & auto-fix table/model drift in dev mode
# ---------------------------------------------------------------------------

def _sync_schema(engine) -> None:
    """Detect tables whose DB columns have fallen behind their model definitions.

    After ``SQLModel.metadata.create_all()`` new tables are created perfectly,
    but existing tables are never altered — even when the developer adds a
    field to the Python model.  In dev mode (``VELOIQ_DEV=1``) this function
    auto-adds the missing columns via ``ALTER TABLE ... ADD COLUMN`` so the
    app doesn't crash with *no such column* at request time.
    """
    import os
    from sqlalchemy import inspect as sa_inspect, text

    inspector = sa_inspect(engine)

    # We only iterate over SQLModel tables (those with ``table=True``).
    # ``SQLModel.metadata.tables`` includes both framework and user tables.
    for table_name, table in SQLModel.metadata.tables.items():
        try:
            db_cols = {c["name"] for c in inspector.get_columns(table_name)}
        except Exception:
            # Table doesn't exist yet — create_all already handled it.
            continue

        model_cols = {c.name for c in table.columns}
        missing = model_cols - db_cols

        if not missing:
            continue

        # Resolve each missing column to its SQLAlchemy Column definition so
        # we can emit a correct DDL statement.
        for col_name in sorted(missing):
            sa_col = table.columns[col_name]

            # Build a minimal ADD COLUMN — type only, no constraints.
            # The ORM/handle defaults and NOT NULL at the application level.
            # Foreign-key constraints are omitted intentionally: they are
            # ORM-level metadata, and including them would complicate the
            # DDL across dialects.
            col_type = sa_col.type.compile(engine.dialect)
            ddl = f"ADD COLUMN {col_name} {col_type}"

            is_dev = os.environ.get("VELOIQ_DEV", "").lower() in ("1", "true", "yes")

            if is_dev:
                try:
                    with engine.connect() as conn:
                        conn.execute(text(f"ALTER TABLE {table_name} {ddl}"))
                        conn.commit()
                    print(f"  🔧 Auto-migrated: {table_name}.{col_name} ({col_type})")
                except Exception as exc:
                    print(f"  ⚠️  Could not auto-add column {table_name}.{col_name}: {exc}")
            else:
                print(
                    f"  ⚠️  Schema drift: {table_name}.{col_name} is in the model "
                    f"but missing from the database.\n"
                    f"      Run `veloiq db migrate -m 'add {col_name}' && veloiq db upgrade` "
                    f"to apply, or set VELOIQ_DEV=1 for automatic migration."
                )



class _RequestLocaleMiddleware:
    """Make ``_()`` use the caller's locale for the whole request.

    Reads ``Accept-Language`` (the frontend sends the app's active locale) and
    sets the request locale context, so server-built text such as record
    titles (``_label``), charts and messages comes from that locale's
    ``messages.po`` on every endpoint, not only on endpoints that set it
    themselves. Pure ASGI, so the context reaches async and threadpool
    endpoints alike.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        from veloiq_framework.utils.i18n_utils import (
            reset_request_locale,
            resolve_locale_from_accept_language,
            set_request_locale,
        )

        header = next((v.decode("latin-1") for k, v in scope.get("headers", []) if k == b"accept-language"), None)
        token = set_request_locale(resolve_locale_from_accept_language(header))
        try:
            await self.app(scope, receive, send)
        finally:
            reset_request_locale(token)


# ---------------------------------------------------------------------------
# Auth middleware
# ---------------------------------------------------------------------------

def _add_auth_middleware(app: FastAPI, cfg: VeloIQConfig, extension_public_paths: tuple[str, ...] = ()) -> None:
    """Add JWT Bearer token validation + RBAC middleware.

    Registration order matters: Starlette executes @app.middleware decorators in
    reverse registration order (last registered = outermost = runs first).
    RBAC is registered FIRST so it runs SECOND (after auth has set request.state.user).
    Auth is registered SECOND so it runs FIRST (validates JWT and sets user).
    """
    from fastapi import Request
    from starlette.responses import JSONResponse

    _auth_exempt = (
        "/auth/login",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/static/",
        "/admin",
        "/favicon.ico",
        "/health",
        "/veloiq-studio",
        "/i18n/",
        # The external portals' built pages (their data calls go to /api/ with the portal's token).
        "/portals/",
    )
    # Framework endpoints read before anyone signs in: an external portal's public settings.
    from veloiq_framework.portals.portal_settings_api_router import PORTAL_PUBLIC_SETTINGS_PATH_PREFIX
    # Paths of extension endpoints that authenticate the caller themselves (a signed webhook, an API key).
    _framework_public_paths = (PORTAL_PUBLIC_SETTINGS_PATH_PREFIX, *extension_public_paths)
    _extension_public_paths = tuple(extension_public_paths)
    _rbac_exempt = ("/auth/", "/admin", "/static/", "/health", "/docs", "/openapi.json", "/redoc", "/veloiq-studio", "/api/debug/ddl-trace", *_framework_public_paths, *cfg.auth_exempt_paths)

    # In production SPA mode only these prefixes require a JWT; everything else
    # (React Router paths, static assets) is served as HTML/JS and the React app
    # handles its own auth redirects.  All data APIs are under /api/ now.
    _spa_protected = ("/api/", "/auth/me", "/auth/change-password")

    # ── RBAC middleware — registered FIRST, runs SECOND (inner) ─────────────
    # auth_middleware (registered second, outermost) runs first and sets
    # request.state.user before this middleware reads it.
    @app.middleware("http")
    async def rbac_middleware(request: Request, call_next):
        method = request.method.upper()
        path = request.url.path

        # OPTIONS (CORS preflight) is never subject to role checks. GET and
        # HEAD are checked like writes: read access is part of the role's
        # methods (evaluation step 3). Module, policy and model rules run at
        # route level through veloiq_framework.access.can_access.
        if method == "OPTIONS":
            return await call_next(request)
        if any(path.startswith(p) for p in _rbac_exempt):
            return await call_next(request)

        # Non-exempt paths: auth_middleware (outermost) must have set user
        # already. Explicit 401 here is defense-in-depth.
        user = getattr(request.state, "user", None)
        if user is None:
            if method in ("GET", "HEAD"):
                # In production SPA mode only data APIs require a JWT; every
                # other GET (React routes, static assets) is served without one.
                return await call_next(request)
            return JSONResponse(
                status_code=401,
                content={"detail": "Authentication required"},
            )

        from veloiq_framework.auth.utils import check_rbac
        roles = user.get("roles", [])
        if not check_rbac(roles, method):
            from veloiq_framework.utils.i18n_utils import _
            return JSONResponse(
                status_code=403,
                content={"detail": _("You do not have permission to perform this action.")},
            )
        return await call_next(request)

    # ── Auth middleware — registered SECOND, runs FIRST (outer) ─────────────
    @app.middleware("http")
    async def auth_middleware(request: Request, call_next):
        path = request.url.path
        # Host-app-declared exemptions bypass auth unconditionally, in both
        # SPA/production and dev mode — checked first since the SPA branch
        # below only consults _spa_protected, never _auth_exempt.
        if any(path.startswith(p) for p in _extension_public_paths):
            # The extension's endpoint authenticates the caller itself. A valid login token is still read, so it can accept one
            # (request.state.user); anything else (a signature, an API key) passes through for the endpoint to check.
            bearer_header = request.headers.get("Authorization", "")
            if bearer_header.startswith("Bearer "):
                try:
                    from veloiq_framework.auth.utils import decode_access_token
                    token_payload = decode_access_token(bearer_header[7:], cfg.auth_secret)
                    token_payload["eid"] = int(token_payload.get("sub", 0) or 0)
                    request.state.user = token_payload
                except Exception:
                    pass
            return await call_next(request)
        if any(path.startswith(p) for p in (*_framework_public_paths, *cfg.auth_exempt_paths)):
            return await call_next(request)
        if cfg.serve_frontend is not None:
            if not any(path.startswith(p) for p in _spa_protected):
                return await call_next(request)
        elif any(path.startswith(p) for p in _auth_exempt):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            # A signed-out visitor of a public portal acts as the portal's anonymous user.
            from veloiq_framework.portals.portal_anonymous_visitors import (
                PORTAL_REQUEST_HEADER,
                anonymous_visitor_user_payload,
            )
            from veloiq_framework.db import get_engine as _get_engine
            anonymous_payload = anonymous_visitor_user_payload(request.headers.get(PORTAL_REQUEST_HEADER, ""), _get_engine())
            if anonymous_payload is None:
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Authentication required"},
                )
            request.state.user = anonymous_payload
            from veloiq_framework.utils.log_context import set_log_user, reset_log_user
            log_user_token = set_log_user(anonymous_payload["eid"])
            try:
                return await call_next(request)
            finally:
                reset_log_user(log_user_token)
        token = auth_header[7:]
        try:
            from veloiq_framework.auth.utils import decode_access_token
            payload = decode_access_token(token, cfg.auth_secret)
            payload["eid"] = int(payload.get("sub", 0) or 0)
            request.state.user = payload
        except Exception:
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid or expired token"},
            )
        from veloiq_framework.personalization_console.record_personalization_revisions import set_revision_user
        set_revision_user(payload)
        # Tag jm_log lines emitted while serving this request with the user id.
        from veloiq_framework.utils.log_context import set_log_user, reset_log_user
        log_user_token = set_log_user(payload["eid"])
        try:
            return await call_next(request)
        finally:
            reset_log_user(log_user_token)


# ---------------------------------------------------------------------------
# Minimal core endpoints every VeloIQ app gets
# ---------------------------------------------------------------------------

def _register_core_endpoints(app: FastAPI, engine, cfg: VeloIQConfig, *, extensions: list | None = None) -> None:
    """Register the minimal set of framework-level REST endpoints."""
    from fastapi import APIRouter as _APIRouter, Depends, Request, HTTPException
    from veloiq_framework.portals import require_framework_ui_feature
    from pydantic import BaseModel

    # Public endpoints served at root — not behind /api prefix.
    @app.get("/health")
    def health():
        return {"status": "ok", "framework": "VeloIQ"}

    @app.get("/i18n/{locale}.json")
    def i18n_catalog(locale: str):
        """Serve the translation catalogue the browser's ``window._`` uses for *locale*.

        The PO catalogs are layered (see ``utils/i18n_utils.py``): VeloIQ's
        own, each enabled extension's, then the host app's, which overrides
        any of them. One catalog per package and locale holds both its
        backend and its frontend UI strings, so a host app keeps no copies of
        VeloIQ's or an extension's translations. The merged English catalog
        sits underneath, so a string no layer translates for *locale* shows
        its English label.

        A host app's legacy frontend catalogue
        (``frontend/public/i18n/{locale}.json``, or the built
        ``dist/i18n/{locale}.json``) is still honoured, above the packages'
        catalogs and below the host app's own PO catalog, until
        ``veloiq i18n migrate`` moves its entries into that PO catalog.

        This route is an explicit FastAPI route, so in production
        (``cfg.serve_frontend`` set) it always wins over the frontend dist's
        own ``i18n/{locale}.json`` static file; in development Vite proxies
        ``/i18n`` here.
        """
        from fastapi.responses import JSONResponse
        from veloiq_framework.utils.i18n_utils import get_frontend_catalog

        return JSONResponse(get_frontend_catalog(locale, cfg.serve_frontend))

    # Auth endpoints (login, me, register, CRUD for user/role/tenant). The
    # "/auth/*" router stays unprefixed (the UI's authProvider calls it
    # directly); the User/Role/Tenant CRUD router is mounted under "/api"
    # since the frontend's generic dataProvider talks to every resource
    # there.
    from veloiq_framework.auth.router import make_auth_router
    _auth_router, _auth_crud_router = make_auth_router(cfg)
    app.include_router(_auth_router)
    app.include_router(_auth_crud_router, prefix="/api")

    # Built-in contextual-help CRUD (generic create_crud_router — no
    # field-stripping needed the way auth's hand-written router requires).
    from veloiq_framework.crud import create_crud_router
    from veloiq_framework.help.models import HelpDocument, HelpAction
    app.include_router(create_crud_router(HelpDocument), prefix="/api")
    app.include_router(create_crud_router(HelpAction), prefix="/api")
    # Shared registry of connections and operations (admin only); its tables are created with the others.
    from veloiq_framework.shared_connection_registry import connection_registry_models as _registry_models  # noqa: F401
    from veloiq_framework.shared_connection_registry.connection_registry_router import make_connection_registry_router
    app.include_router(make_connection_registry_router(cfg), prefix="/api")
    # Which model each reference field of a record points to (admin only), for the tools that connect applications.
    from veloiq_framework.model_relation_metadata.model_relation_metadata_router import make_model_relation_metadata_router
    app.include_router(make_model_relation_metadata_router(cfg), prefix="/api")

    # All data API endpoints live under /api so the frontend's API_URL="/api"
    # works in production without any Vite proxy path-rewriting.
    core_api = _APIRouter()

    # System Configuration Console endpoints (GET/PUT /api/system-config).
    from veloiq_framework.system_config.system_config_api_router import router as _system_config_router
    core_api.include_router(_system_config_router)

    # Non-model data resources: the ModelDef catalog (GET /api/veloiq/non-model-data-resources)
    # and VeloIQ's own System Configuration settings as one (/api/veloiq_system_config).
    # Module non-model data resources are mounted by load_modules() above.
    from veloiq_framework.non_model_data_resources import mount_non_model_data_resource
    from veloiq_framework.non_model_data_resources.non_model_data_resource_api_router import non_model_data_catalog_router
    from veloiq_framework.system_config.system_config_non_model_data_resource import build_system_config_non_model_data_resource
    core_api.include_router(non_model_data_catalog_router)
    mount_non_model_data_resource(core_api, build_system_config_non_model_data_resource(), prefix="")
    # Personalization Console: its scope and map endpoints, and its two read-only lists.
    from veloiq_framework.personalization_console.personalization_console_api_router import router as _personalization_console_router
    core_api.include_router(_personalization_console_router)
    from veloiq_framework.personalization_console.personalization_plan_api_router import router as _personalization_plan_router
    core_api.include_router(_personalization_plan_router)
    from veloiq_framework.personalization_console.personalization_transfer_api_router import router as _personalization_transfer_router
    core_api.include_router(_personalization_transfer_router)
    from veloiq_framework.personalization_console.personalization_history_api_router import router as _personalization_history_router
    core_api.include_router(_personalization_history_router)
    from veloiq_framework.personalization_console.record_veloiq_personalization_revisions import register_help_page_recording
    register_help_page_recording()
    from veloiq_framework.personalization_console.personalization_console_non_model_data_resources import (
        build_personalization_console_non_model_data_resources,
    )
    for console_data_resource in build_personalization_console_non_model_data_resources():
        mount_non_model_data_resource(core_api, console_data_resource, prefix="")
    # The shared connection registry as standard lists with record pages (connections, operations, secrets, usage).
    from veloiq_framework.shared_connection_registry.connection_registry_non_model_data_resources import build_registry_non_model_data_resources
    for registry_data_resource in build_registry_non_model_data_resources():
        mount_non_model_data_resource(core_api, registry_data_resource, prefix="")
    # The external portals' configuration (veloiq.toml [portals.*]), for administrators.
    from veloiq_framework.portals.portal_definitions_non_model_data_resource import build_portal_definitions_non_model_data_resource
    mount_non_model_data_resource(core_api, build_portal_definitions_non_model_data_resource(), prefix="")
    from veloiq_framework.portals.portal_configuration_files_non_model_data_resources import (
        build_portal_field_overrides_non_model_data_resource,
        build_portal_menu_entries_non_model_data_resource,
    )
    mount_non_model_data_resource(core_api, build_portal_menu_entries_non_model_data_resource(), prefix="")
    mount_non_model_data_resource(core_api, build_portal_field_overrides_non_model_data_resource(), prefix="")

    # Collapsible model-based banners defined in banners.json (GET /api/veloiq/banners).
    from veloiq_framework.banners.router import router as _banners_router
    core_api.include_router(_banners_router)
    # Framework UI features of the signed-in user, and the external portals' public settings.
    from veloiq_framework.portals.portal_settings_api_router import portal_settings_router
    core_api.include_router(portal_settings_router)

    # --- UI configuration stubs ---
    # The frontend reads these endpoints on every page load.  When not configured
    # by the application, return safe empty defaults so the frontend uses its
    # built-in defaults rather than logging repeated 404s.

    @core_api.get("/help-documents/by-page/{page_key}")
    async def get_help_document_by_page(page_key: str):
        """Return the curated help content for one page_key, or found=False."""
        from sqlmodel import Session as _SMSession, select as _sm_select
        from veloiq_framework.help.models import HelpDocument as _HelpDoc, HelpAction as _HelpAction
        with _SMSession(engine) as session:
            doc = session.exec(
                _sm_select(_HelpDoc).where(_HelpDoc.page_key == page_key)
            ).first()
            if doc is None:
                return {"found": False}
            actions = session.exec(
                _sm_select(_HelpAction)
                .where(_HelpAction.document_id == doc.id)
                .order_by(_HelpAction.order)
            ).all()
            return {
                "found": True,
                "title": doc.title,
                "body": doc.body,
                "actions": [{"label": a.label, "action_key": a.action_key} for a in actions],
            }

    @core_api.get("/config/search")
    async def config_search():
        """Return which entity/attribute types are globally searchable.
        Reads config/search.json if present; empty lists disable backend search."""
        import json as _json
        candidates = [
            _Path("config") / "search.json",
            _Path("..") / "config" / "search.json",
        ]
        for candidate in candidates:
            if candidate.exists():
                try:
                    data = _json.loads(candidate.read_text(encoding="utf-8"))
                    return {
                        "entity_types": data.get("models", []),
                        "attribute_types": data.get("fields", []),
                    }
                except Exception:
                    break
        return {"entity_types": [], "attribute_types": []}

    @core_api.get("/config/views")
    async def config_views():
        """Return global UI view settings from the ``[views]`` table of the
        project's ``veloiq.toml``. Keys absent from the file are omitted so the
        frontend falls back to its built-in defaults. Empty dict → all defaults."""
        from veloiq_framework.extension_registry import read_views_config
        try:
            return read_views_config()
        except Exception:
            return {}

    # --- View preferences (file-backed persistence) ---
    import json as _json
    from pathlib import Path as _Path
    from pydantic import Field as _Field

    _PREFS_FILE = _Path("views_preferences.json")
    _USER_KEY = "user:all"

    def _load_prefs() -> dict:
        if not _PREFS_FILE.exists():
            return {}
        try:
            return _json.loads(_PREFS_FILE.read_text(encoding="utf-8")) or {}
        except Exception:
            return {}

    def _save_prefs(data: dict) -> None:
        from veloiq_framework.personalization_console.record_veloiq_personalization_revisions import (
            record_view_preference_changes,
        )

        before = _load_prefs()
        tmp = _PREFS_FILE.with_suffix(".json.tmp")
        tmp.write_text(_json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        tmp.replace(_PREFS_FILE)
        record_view_preference_changes(before, data)

    def _default_view_name() -> str:
        return "default view"

    def _normalize_bucket(bucket: dict) -> dict:
        if "views" in bucket or "current_view_name" in bucket or "current_view_names" in bucket:
            bucket.setdefault("views", {})
            names = bucket.get("current_view_names")
            if isinstance(names, list) and names:
                bucket["current_view_names"] = [str(n).strip() for n in names if str(n).strip()]
            else:
                legacy = bucket.get("current_view_name") or _default_view_name()
                bucket["current_view_names"] = [str(legacy).strip() or _default_view_name()]
            if not bucket.get("current_view_name"):
                bucket["current_view_name"] = bucket["current_view_names"][0]
            return bucket
        existing = {k: v for k, v in bucket.items() if isinstance(v, dict)}
        default = bucket.get("current_view_name", _default_view_name())
        return {
            "current_view_name": default,
            "current_view_names": [default],
            "views": {default: {**existing}},
        }

    class _PrefsPayload(BaseModel):
        resource: str
        preferences: dict
        preference_type: str = _Field("Analyze", alias="preferenceType")
        custom_view_name: str | None = None
        model_config = {"populate_by_name": True}

    class _ManageViewPayload(BaseModel):
        resource: str
        action: str
        view_name: str
        view_names: list[str] | None = None
        new_name: str | None = None

    @core_api.get("/views/preferences")
    async def get_view_preferences(resource: str, preference_type: str = "Analyze", custom_view_name: str | None = None):
        data = _load_prefs()
        bucket = data.get(_USER_KEY, {}).get(resource, {})
        if not isinstance(bucket, dict):
            return {"preferences": {}}
        nb = _normalize_bucket(bucket)
        if preference_type.lower() in {"__all__", "all"}:
            return {"preferences": nb}
        names = nb.get("current_view_names") or [nb.get("current_view_name") or _default_view_name()]
        current = custom_view_name or names[0] or _default_view_name()
        views = nb.get("views", {})
        if isinstance(views, dict) and current in views:
            entry = views[current]
            if preference_type in entry:
                return {"preferences": entry[preference_type]}
        if preference_type in bucket:
            return {"preferences": bucket[preference_type]}
        return {"preferences": {}}

    @core_api.post("/views/preferences", dependencies=[Depends(require_framework_ui_feature("saved_views"))])
    async def save_view_preferences(payload: _PrefsPayload):
        data = _load_prefs()
        data.setdefault(_USER_KEY, {})
        bucket = data[_USER_KEY].setdefault(payload.resource, {})
        nb = _normalize_bucket(bucket)
        data[_USER_KEY][payload.resource] = nb
        view_name = (
            payload.custom_view_name
            or (payload.preferences or {}).get("custom_view_name")
            or nb.get("current_view_name")
            or _default_view_name()
        ).strip() or _default_view_name()
        views = nb.setdefault("views", {})
        entry = views.setdefault(view_name, {})
        prefs = dict(payload.preferences or {})
        prefs["custom_view_name"] = view_name
        entry[payload.preference_type] = prefs
        if not nb.get("current_view_names"):
            nb["current_view_names"] = [view_name]
        if not nb.get("current_view_name"):
            nb["current_view_name"] = view_name
        _save_prefs(data)
        return {"status": "ok"}

    @core_api.post("/views/preferences/view", dependencies=[Depends(require_framework_ui_feature("saved_views"))])
    async def manage_view(payload: _ManageViewPayload):
        data = _load_prefs()
        data.setdefault(_USER_KEY, {})
        bucket = data[_USER_KEY].setdefault(payload.resource, {})
        nb = _normalize_bucket(bucket)
        data[_USER_KEY][payload.resource] = nb
        views = nb.setdefault("views", {})
        action = payload.action.lower()
        view_name = payload.view_name.strip()
        if action == "set_current":
            nb["current_view_name"] = view_name
            nb["current_view_names"] = [n.strip() for n in (payload.view_names or [view_name]) if n.strip()]
        elif action == "rename" and payload.new_name:
            new = payload.new_name.strip()
            if view_name in views:
                views[new] = views.pop(view_name)
            if nb.get("current_view_name") == view_name:
                nb["current_view_name"] = new
            nb["current_view_names"] = [new if n == view_name else n for n in nb.get("current_view_names", [])]
        elif action == "delete":
            views.pop(view_name, None)
            remaining = [n for n in nb.get("current_view_names", []) if n != view_name]
            nb["current_view_names"] = remaining or [_default_view_name()]
            nb["current_view_name"] = nb["current_view_names"][0]
        _save_prefs(data)
        return {"status": "ok"}

    _COLOR_MODE_KEY = "__color_mode__"

    @core_api.get("/views/preferences/color-mode")
    async def get_color_mode():
        data = _load_prefs()
        mode = data.get(_COLOR_MODE_KEY, {}).get("colorMode")
        if mode in ("light", "dark"):
            return {"colorMode": mode}
        return {}

    @core_api.post("/views/preferences/color-mode")
    async def save_color_mode(request: Request):
        body = await request.json()
        mode = body.get("colorMode")
        if mode not in ("light", "dark"):
            return {"status": "ignored"}
        data = _load_prefs()
        data[_COLOR_MODE_KEY] = {"colorMode": mode}
        _save_prefs(data)
        return {"status": "ok"}

    @core_api.get("/views/configurations/{model_name}")
    async def view_configurations(model_name: str, view_type: str = ""):
        """Return view layout configuration rows for a model.

        Reads the page configurations of VeloIQ, the enabled extensions and the
        host app's ``config/page_configs.json``, merged in that order (see
        :mod:`veloiq_framework.merge_layered_page_configs`), and converts the
        stored sections/tabs/entries into the ViewConfigRow shape the frontend
        consumes. Returns both the show and edit layouts (the frontend filters by
        ``form_type``). Empty list → the frontend falls back to its schema-driven
        default layout.
        """
        from veloiq_framework.merge_layered_page_configs import (
            apply_section_styles,
            load_merged_page_configs,
            load_merged_section_styles,
        )

        configs = load_merged_page_configs()
        section_styles = load_merged_section_styles()
        rows: list[dict] = []

        def _to_snake(s: str) -> str:
            import re as _re
            s1 = _re.sub(r'(.)([A-Z][a-z]+)', r'\1_\2', s)
            return _re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

        def _find_cfg(vt: str):
            # Exact match first (configs may be keyed however the config tool wrote
            # them), then fall back to a snake_case-normalized match on the model
            # part — the frontend passes model.name (e.g. "ServiceRequest") while
            # configs are typically keyed by resource slug (e.g. "service_request").
            exact = configs.get(f"{model_name}:{vt}")
            if exact:
                return exact
            needle = _to_snake(model_name)
            for key, cfg in configs.items():
                parts = key.rsplit(":", 1)
                if len(parts) == 2 and parts[1] == vt and _to_snake(parts[0]) == needle:
                    return cfg
            return None

        def _emit(sections: list, form: str, tab_name):
            for s in sections or []:
                for e in s.get("entries", []) or []:
                    kind = e.get("kind", "field")
                    art = "attribute" if kind == "field" else kind
                    vt_val = e.get("view_type")
                    key = e.get("key", "")
                    rows.append({
                        "view_type": "PrimaryView",
                        "subject_name": model_name,
                        "relation_name": key if kind == "relation" else "",
                        "object_name": key,
                        "form_type": form,
                        "section": s.get("name", ""),
                        "section_id": s.get("id"),
                        "section_grid_row": s.get("grid_row", 1),
                        "section_grid_col": s.get("grid_col", 1),
                        "section_css_class": s.get("css_class"),
                        "section_html_snippet": s.get("html_snippet"),
                        # Optional look of the section: a description (catalog msgid)
                        # under its title, an AntD icon name and an accent color.
                        "section_description": s.get("description"),
                        "section_icon": s.get("icon"),
                        "section_accent_color": s.get("accent_color"),
                        "tab_name": tab_name,
                        "vid": vt_val,
                        "show_vid": vt_val if form == "show" else None,
                        "edit_vid": vt_val if form == "edit" else None,
                        "limit": e.get("limit"),
                        "row": e.get("row", 1),
                        "column": e.get("column", 1),
                        "show_label": e.get("show_label", True),
                        "attribute_or_relation_type": art,
                        "nl_sentence_eid": int(key) if kind == "nlsentence" and str(key).isdigit() else None,
                        "nl_sentence_title": e.get("label") if kind == "nlsentence" else None,
                        "name": key,
                    })

        for vt, form in (("show", "show"), ("edit", "edit"), ("list", "list"), ("create", "create")):
            cfg = _find_cfg(vt)
            if not cfg:
                continue
            # Named section styles give the sections their look (see merge_layered_page_configs).
            cfg = apply_section_styles(cfg, section_styles)
            _emit(cfg.get("sections", []), form, None)
            for tab in cfg.get("tabs", []) or []:
                _emit(tab.get("sections", []), form, tab.get("name"))

        # A single-record non-model data resource (a settings form) gets fields
        # at run time (e.g. a setting an extension registers): the ones no page
        # configuration places still appear, in a trailing section.
        from veloiq_framework.non_model_data_resources import get_non_model_data_resource
        settings_resource = get_non_model_data_resource(model_name) or get_non_model_data_resource(_to_snake(model_name))
        if settings_resource is not None and settings_resource.single_record and rows:
            settings_resource.refresh_fields()
            for form in sorted({row["form_type"] for row in rows if row["form_type"] in ("show", "edit")}):
                form_rows = [row for row in rows if row["form_type"] == form]
                placed_keys = {row["object_name"] for row in form_rows}
                unplaced_keys = [field.key for field in settings_resource.fields
                                 if field.key not in placed_keys and field.key not in settings_resource.pk_fields]
                if unplaced_keys:
                    trailing_page = apply_section_styles({
                        "default_section_style": (_find_cfg(form) or {}).get("default_section_style"),
                        "sections": [{
                        "id": f"{settings_resource.name}:unplaced",
                        "name": "Other settings",
                        "grid_row": max(row["section_grid_row"] or 1 for row in form_rows) + 1,
                        "grid_col": 1,
                        "entries": [{"kind": "field", "key": key, "row": index + 1, "column": 1}
                                    for index, key in enumerate(unplaced_keys)],
                        }],
                    }, section_styles)
                    _emit(trailing_page["sections"], form, None)

        return rows

    # --- Dashboard configuration (config/views_configuration.json) ---
    _VIEWS_CONFIG_FILE = _Path("config") / "views_configuration.json"
    _DASHBOARD_KEY = "__dashboard__"

    def _load_views_config() -> dict:
        if not _VIEWS_CONFIG_FILE.exists():
            return {"schema_version": "1.0", "user:all": {}}
        try:
            return _json.loads(_VIEWS_CONFIG_FILE.read_text(encoding="utf-8")) or {}
        except Exception:
            return {"schema_version": "1.0", "user:all": {}}

    def _save_views_config(data: dict) -> None:
        _VIEWS_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = _VIEWS_CONFIG_FILE.with_suffix(".json.tmp")
        tmp.write_text(_json.dumps(data, indent=2) + "\n", encoding="utf-8")
        tmp.replace(_VIEWS_CONFIG_FILE)

    @core_api.get("/dashboard/config")
    async def get_dashboard_config():
        """Return the __dashboard__ section.

        Checks views_preferences.json first (unified format), then falls back
        to config/views_configuration.json (legacy separate file).
        """
        # Primary: views_preferences.json
        prefs = _load_prefs()
        dashboard = prefs.get(_USER_KEY, {}).get(_DASHBOARD_KEY)
        if dashboard is not None:
            return {"enabled": True, "dashboard": dashboard}
        # Fallback: config/views_configuration.json
        legacy = _load_views_config()
        dashboard = legacy.get(_USER_KEY, {}).get(_DASHBOARD_KEY)
        if dashboard is None:
            return {"enabled": False}
        return {"enabled": True, "dashboard": dashboard}

    @core_api.put("/dashboard/config")
    async def save_dashboard_config(request: Request):
        """Persist the __dashboard__ section to views_preferences.json."""
        from fastapi import HTTPException as _HTTPException
        body = await request.json()
        dashboard = body.get("dashboard")
        if not isinstance(dashboard, dict):
            raise _HTTPException(status_code=400, detail="Invalid dashboard config")
        prefs = _load_prefs()
        prefs.setdefault(_USER_KEY, {})[_DASHBOARD_KEY] = dashboard
        _save_prefs(prefs)
        return {"status": "ok"}

    # --- Pinned records ---

    def _get_user_id(request: Request) -> int:
        """Return the authenticated user's id, or 0 when auth is disabled."""
        user = getattr(request.state, "user", None)
        if user and isinstance(user, dict):
            return int(user.get("id", 0) or user.get("sub", 0) or 0)
        return 0

    def _resolve_record_label(table, row: dict) -> str:
        for key in ("name", "title", "label", "email", "username", "description", "subject"):
            if key in row and row[key]:
                return str(row[key])
        for k, v in row.items():
            if k in ("id", "eid", "created_at", "updated_at") or k.endswith("_id"):
                continue
            if isinstance(v, str) and v:
                return v
        return str(row.get("id", ""))

    def _can_read_table(request: Request, table_name: str) -> bool:
        """True if the request's user may Read the model stored in *table_name*.

        Indirect read paths (pinned records, recent activity, bulk reads for
        relation tables) go through the shared access decision too (AC-D3).
        """
        user = getattr(request.state, "user", None)
        if user is None:
            return True
        from veloiq_framework.access.decision import can_access
        return can_access(user, None, table_name, "read").allowed

    @core_api.get("/dashboard/pinned-records/check")
    async def check_pinned_record(request: Request, resource: str, record_id: str):
        from sqlmodel import Session as _SMSession, select as _sm_select
        from veloiq_framework.auth.models import VeloIQPinnedRecord as _Pin
        user_id = _get_user_id(request)
        with _SMSession(engine) as session:
            pin = session.exec(
                _sm_select(_Pin).where(
                    _Pin.user_id == user_id,
                    _Pin.resource == resource,
                    _Pin.record_id == record_id,
                )
            ).first()
        return {"pinned": pin is not None, "pin_id": pin.id if pin else None}

    @core_api.post("/dashboard/pinned-records")
    async def pin_record(request: Request):
        from sqlmodel import Session as _SMSession, select as _sm_select
        from veloiq_framework.auth.models import VeloIQPinnedRecord as _Pin
        body = await request.json()
        resource = body.get("resource", "")
        record_id = str(body.get("record_id", ""))
        if not resource or not record_id:
            from fastapi import HTTPException as _HTTPEx
            raise _HTTPEx(status_code=400, detail="resource and record_id are required")
        user_id = _get_user_id(request)
        with _SMSession(engine) as session:
            existing = session.exec(
                _sm_select(_Pin).where(
                    _Pin.user_id == user_id,
                    _Pin.resource == resource,
                    _Pin.record_id == record_id,
                )
            ).first()
            if existing:
                return {"pinned": True, "pin_id": existing.id}
            pin = _Pin(user_id=user_id, resource=resource, record_id=record_id)
            session.add(pin)
            session.commit()
            session.refresh(pin)
        return {"pinned": True, "pin_id": pin.id}

    @core_api.delete("/dashboard/pinned-records/{resource}/{record_id}")
    async def unpin_record(request: Request, resource: str, record_id: str):
        from sqlmodel import Session as _SMSession, select as _sm_select
        from veloiq_framework.auth.models import VeloIQPinnedRecord as _Pin
        user_id = _get_user_id(request)
        with _SMSession(engine) as session:
            pin = session.exec(
                _sm_select(_Pin).where(
                    _Pin.user_id == user_id,
                    _Pin.resource == resource,
                    _Pin.record_id == record_id,
                )
            ).first()
            if pin:
                session.delete(pin)
                session.commit()
        return {"pinned": False}

    @core_api.get("/dashboard/pinned-records")
    async def get_pinned_records(request: Request):
        from datetime import datetime as _dt
        from sqlmodel import Session as _SMSession, select as _sm_select
        from sqlalchemy import select as _sa_select, text as _sa_text
        from veloiq_framework.auth.models import VeloIQPinnedRecord as _Pin
        user_id = _get_user_id(request)

        with _SMSession(engine) as session:
            pins = session.exec(
                _sm_select(_Pin).where(_Pin.user_id == user_id).order_by(_Pin.created_at.desc())
            ).all()

        if not pins:
            return {"groups": []}

        # Group pins by resource and resolve labels from the DB.
        from collections import defaultdict as _dd
        by_resource: dict = _dd(list)
        for pin in pins:
            by_resource[pin.resource].append(pin)

        groups = []
        with _SMSession(engine) as session:
            for resource, resource_pins in by_resource.items():
                table = SQLModel.metadata.tables.get(resource)
                if table is None or not _can_read_table(request, resource):
                    continue
                record_ids = [p.record_id for p in resource_pins]
                try:
                    rows = session.execute(
                        _sa_select(table).where(
                            table.c.id.in_([_try_int(rid) for rid in record_ids])
                        )
                    ).mappings().all()
                except Exception:
                    continue

                row_map = {str(r["id"]): dict(r) for r in rows}
                records = []
                for pin in resource_pins:
                    row = row_map.get(pin.record_id)
                    if row is None:
                        continue  # deleted record — silently skip
                    rec = {
                        k: (v.isoformat() if isinstance(v, _dt) else str(v) if v is not None else "")
                        for k, v in row.items()
                    }
                    rec["_label"] = _resolve_record_label(table, row)
                    rec["_pin_id"] = pin.id
                    records.append(rec)

                if records:
                    display_name = resource.replace("_", " ").title()
                    groups.append({"model_name": display_name, "resource": resource, "records": records})

        return {"groups": groups}

    def _try_int(val: str):
        try:
            return int(val)
        except (ValueError, TypeError):
            return val

    @core_api.get("/dashboard/recent-activity")
    async def get_dashboard_recent_activity(request: Request, days: int | None = None):
        """Return records modified within the last N days, grouped by model."""
        from datetime import datetime, timedelta, timezone
        from sqlalchemy.orm import Session as _SASession
        from sqlalchemy import select as _sa_select, or_ as _sa_or, func as _sa_func, inspect as _sa_inspect

        _SKIP_PREFIXES = ("veloiq_", "alembic_")

        effective_days = days if days is not None else cfg.dashboard_recent_activity_days
        cutoff = datetime.now(tz=timezone.utc) - timedelta(days=effective_days)

        def _to_str(v: object) -> str:
            if isinstance(v, datetime):
                return v.isoformat()
            return str(v) if v is not None else ""

        def _display_label(rec: dict) -> str:
            """Pick the best human-readable field from a raw record dict."""
            for key in ("name", "title", "label", "email", "username", "description", "subject"):
                if key in rec and rec[key]:
                    return str(rec[key])
            # Fallback: first non-id non-timestamp non-FK string value
            for k, v in rec.items():
                if k in ("id", "eid", "created_at", "updated_at") or k.endswith("_id"):
                    continue
                if isinstance(v, str) and v:
                    return v
            return str(rec.get("id", ""))

        def _table_display_name(table_name: str) -> str:
            return table_name.replace("_", " ").title()

        groups = []

        with _SASession(engine) as session:
            for table_name, table in SQLModel.metadata.tables.items():
                if any(table_name.startswith(p) for p in _SKIP_PREFIXES):
                    continue
                if not _can_read_table(request, table_name):
                    continue
                if "created_at" not in table.c or "updated_at" not in table.c:
                    continue

                try:
                    stmt = (
                        _sa_select(table)
                        .where(
                            _sa_or(
                                table.c.updated_at >= cutoff,
                                table.c.created_at >= cutoff,
                            )
                        )
                        .order_by(
                            _sa_func.coalesce(table.c.updated_at, table.c.created_at).desc()
                        )
                        .limit(20)
                    )
                    rows = session.execute(stmt).mappings().all()
                except Exception:
                    continue

                if not rows:
                    continue

                records = []
                for row in rows:
                    rec = {k: _to_str(v) for k, v in dict(row).items()}
                    rec["_label"] = _display_label({k: v for k, v in dict(row).items()})
                    records.append(rec)

                groups.append({
                    "model_name": _table_display_name(table_name),
                    "resource": table_name,
                    "records": records,
                })

        # Sort groups by most-recent record first
        def _group_sort_key(g: dict) -> str:
            recs = g["records"]
            return recs[0].get("updated_at") or recs[0].get("created_at") or "" if recs else ""

        groups.sort(key=_group_sort_key, reverse=True)

        return {"groups": groups, "days": effective_days}

    @core_api.post("/views/model_graph")
    async def model_graph(request: Request):
        """Return an SVG knowledge-graph diagram for a model and its relations."""
        import math as _math
        body = await request.json()
        model_name = body.get("model_name", "")
        model_label = body.get("model_label", model_name)
        relations = body.get("relations", [])

        # Layout constants
        cx, cy = 400, 250          # centre node position
        r_node = 38                # centre node radius
        r_rel = 30                 # satellite node radius
        orbit = 180                # orbit radius for satellites

        def _color(is_reverse: bool) -> str:
            return "#64748b" if is_reverse else "#1677ff"

        def _text_lines(label: str, max_chars: int = 12) -> list:
            """Split label into up to 2 lines."""
            words = label.replace("_", " ").split()
            lines: list = []
            current = ""
            for w in words:
                if len(current) + len(w) + (1 if current else 0) <= max_chars:
                    current = (current + " " + w).strip()
                else:
                    if current:
                        lines.append(current)
                    current = w
            if current:
                lines.append(current)
            return lines[:2]

        nodes_svg = []
        edges_svg = []

        # Centre node
        centre_lines = _text_lines(model_label)
        centre_texts = "".join(
            f"<tspan x='{cx}' dy='{0 if i == 0 else 14}'>{line}</tspan>"
            for i, line in enumerate(centre_lines)
        )
        centre_y0 = cy - (len(centre_lines) - 1) * 7
        nodes_svg.append(
            f"<circle cx='{cx}' cy='{cy}' r='{r_node}' fill='#1677ff' stroke='#0958d9' stroke-width='2'/>"
            f"<text x='{cx}' y='{centre_y0}' text-anchor='middle' dominant-baseline='middle' "
            f"fill='white' font-size='11' font-weight='bold' font-family='sans-serif'>"
            f"{centre_texts}</text>"
        )

        n = len(relations)
        for i, rel in enumerate(relations):
            angle = (2 * _math.pi * i / n) - _math.pi / 2 if n > 0 else 0
            rx = cx + int(orbit * _math.cos(angle))
            ry = cy + int(orbit * _math.sin(angle))
            color = _color(rel.get("is_reverse", False))
            other_label = rel.get("other_label") or rel.get("other_resource", "?")
            rel_label = rel.get("relation_label") or rel.get("relation_name", "?")
            nav_url = rel.get("nav_url", "")

            # Edge line
            # Shorten line so it starts/ends at circle boundaries
            dx = rx - cx; dy = ry - cy
            dist = _math.hypot(dx, dy) or 1
            x1 = cx + dx / dist * r_node
            y1 = cy + dy / dist * r_node
            x2 = rx - dx / dist * r_rel
            y2 = ry - dy / dist * r_rel
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            edges_svg.append(
                f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' "
                f"stroke='{color}' stroke-width='1.5' stroke-dasharray='{'4 2' if rel.get('is_reverse') else 'none'}'/>"
                f"<text x='{mid_x:.1f}' y='{mid_y:.1f}' text-anchor='middle' "
                f"fill='{color}' font-size='9' font-family='sans-serif'>{rel_label}</text>"
            )

            # Satellite node (clickable if nav_url exists)
            sat_lines = _text_lines(other_label)
            sat_texts = "".join(
                f"<tspan x='{rx}' dy='{0 if j == 0 else 13}'>{line}</tspan>"
                for j, line in enumerate(sat_lines)
            )
            sat_y0 = ry - (len(sat_lines) - 1) * 6
            node_html = (
                f"<circle cx='{rx}' cy='{ry}' r='{r_rel}' fill='{color}' opacity='0.85' "
                f"stroke='{color}' stroke-width='1.5' style='cursor:{'pointer' if nav_url else 'default'}'/>"
                f"<text x='{rx}' y='{sat_y0}' text-anchor='middle' dominant-baseline='middle' "
                f"fill='white' font-size='10' font-family='sans-serif'>{sat_texts}</text>"
            )
            if nav_url:
                node_html = (
                    f"<a href='javascript:void(0)' "
                    f"onclick=\"window.parent.postMessage({{action:'metadata_graph_navigate',url:'{nav_url}'}},\"*\")\">"
                    f"{node_html}</a>"
                )
            nodes_svg.append(node_html)

        w, h = 800, 500
        svg = (
            f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' "
            f"style='width:100%;height:auto;min-height:320px;font-family:sans-serif'>"
            f"{''.join(edges_svg)}{''.join(nodes_svg)}"
            f"</svg>"
        )
        if not relations:
            svg = (
                f"<div style='padding:24px;color:#888;text-align:center'>"
                f"No relations defined for <strong>{model_label}</strong>.</div>"
            )
        return {"html": svg}

    @core_api.post("/_meta/bulk-read")
    async def meta_bulk_read(request: Request):
        """Fetch multiple records by ID from any registered resource in one round-trip.

        Body: { "resource": "<table_name>", "ids": [1, 2, 3, ...] }
        Response: { "items": [ ... ] }
        """
        from sqlalchemy.orm import Session as _SASession
        from sqlalchemy import select as _sa_select
        from sqlalchemy.inspection import inspect as _sa_inspect
        from datetime import datetime as _dt, date as _date

        from veloiq_framework.crud import _to_dict, _sanitize
        from veloiq_framework.link_table_many_to_one import add_link_table_related_ids
        from veloiq_framework.models import get_pk_field_name
        from veloiq_framework.query_def import _model_by_tablename

        body = await request.json()
        resource: str = body.get("resource", "")
        ids: list = body.get("ids", [])

        if not resource or not ids:
            return {"items": []}

        # Strip leading slash if present (frontend may include it)
        resource = resource.lstrip("/")
        if not _can_read_table(request, resource):
            from veloiq_framework.access.decision import denied_exception
            raise denied_exception()

        def _to_json(v: object) -> object:
            if isinstance(v, (_dt, _date)):
                return v.isoformat()
            return v

        # ── Preferred path: resolve the mapped ORM model for this resource ──────
        # Serializing through the same ``_to_dict`` the CRUD/list routes use keeps
        # the response shape identical to every other endpoint: clean attribute
        # names (no physical column prefixes such as ``cw_``), a ``_label``, and
        # the primary-key value surfaced under the conventional ``eid`` alias the
        # frontend keys related records by.  The primary key is located by
        # introspection (``get_pk_field_name``) so this works for ANY pk name
        # (``id``, ``eid``, ``model_id``, …) — never assume a hard-coded column.
        model_cls = _model_by_tablename(resource)
        if model_cls is not None:
            pk_field = get_pk_field_name(model_cls)
            pk_attr = getattr(model_cls, pk_field, None)
            if pk_attr is None:
                raise HTTPException(status_code=400, detail=f"No primary key on {resource}")

            # Coerce incoming ids to the pk column's python type where possible.
            try:
                pk_col = _sa_inspect(model_cls).columns.get(pk_field)
                py_type = pk_col.type.python_type if pk_col is not None else None
                typed_ids = [py_type(i) for i in ids] if py_type is not None else list(ids)
            except Exception:
                typed_ids = list(ids)

            items = []
            # Serialize while the session is still open: ``_to_dict`` may lazy-load
            # relations (e.g. the ``imageSource`` relation), which raises
            # DetachedInstanceError once the session has been closed. A SQLModel
            # session is used (not the plain SQLAlchemy one) because title helpers
            # on the models run ``session.exec(...)`` on the record's own session.
            from sqlmodel import Session as _ModelSession
            with _ModelSession(engine) as session:
                objs = session.execute(
                    _sa_select(model_cls).where(pk_attr.in_(typed_ids))
                ).scalars().all()

                for obj in objs:
                    data = _to_dict(obj)
                    # Expose the primary-key value under the conventional ``eid`` alias
                    # so the frontend can correlate related records regardless of how
                    # the developer named the primary key.
                    if data.get("eid") is None:
                        data["eid"] = getattr(obj, pk_field, None)
                    items.append(data)
                # Many-to-one relations stored in a link table, as the list endpoint returns them.
                add_link_table_related_ids(items, model_cls, session)
            return {"items": items}

        # ── Fallback: raw Core table (e.g. unmapped link/junction tables) ──────
        table = SQLModel.metadata.tables.get(resource)
        if table is None:
            raise HTTPException(status_code=404, detail=f"Unknown resource: {resource}")

        # First declared primary-key column — name-agnostic, never hard-coded.
        pk_cols = [c for c in table.c if c.primary_key]
        if not pk_cols:
            raise HTTPException(status_code=400, detail=f"No primary key on {resource}")
        pk_col = pk_cols[0]

        try:
            typed_ids = [pk_col.type.python_type(i) for i in ids]
        except Exception:
            typed_ids = ids

        with _SASession(engine) as session:
            rows = session.execute(
                _sa_select(table).where(pk_col.in_(typed_ids))
            ).mappings().all()

        items = []
        for row in rows:
            data = _sanitize({k: _to_json(v) for k, v in dict(row).items()})
            if data.get("eid") is None:
                data["eid"] = data.get(pk_col.name)
            items.append(data)
        return {"items": items}

    # --- Dev trace sink (Data Detail Level diagnostics) ---
    # Accepts POSTed trace lines from the frontend and appends them to
    # veloiq_ddl_trace.log (in the OS temp dir) so they can be inspected
    # without a browser. Hardcoding "/tmp" broke this on Windows, where
    # that path doesn't exist -- tempfile.gettempdir() resolves correctly
    # on every platform.
    _TRACE_FILE = _Path(tempfile.gettempdir()) / "veloiq_ddl_trace.log"

    @core_api.post("/debug/ddl-trace")
    async def ddl_trace(request: Request):
        from datetime import datetime as _dt
        try:
            body = await request.json()
        except Exception:
            body = {}
        lines = body.get("lines") if isinstance(body, dict) else None
        ts = _dt.now().strftime("%H:%M:%S.%f")[:-3]
        with _TRACE_FILE.open("a", encoding="utf-8") as fh:
            if isinstance(lines, list):
                for ln in lines:
                    fh.write(f"[{ts}] {ln}\n")
            else:
                fh.write(f"[{ts}] {body}\n")
        return {"ok": True}

    @core_api.delete("/debug/ddl-trace")
    async def ddl_trace_clear():
        try:
            _TRACE_FILE.write_text("", encoding="utf-8")
        except Exception:
            pass
        return {"ok": True}

    # ── Licensing status (aggregates host app + all extensions) ─────────────
    @core_api.get("/licensing/status")
    async def licensing_status():
        """Return the combined license pool from the host app and all installed extensions.

        Each extension that follows the ``{pkg}.license.license_registry`` convention
        contributes its ``licensed_modules``, ``write_allowed_modules``, module group
        statuses and definitions. The frontend consumes this endpoint to filter the
        navigation menu to only show licensed modules.
        """
        from veloiq_framework.licensing_utils import aggregate_license_pool
        return aggregate_license_pool(extensions)

    # ── Generate the Help-content-derived user guide PDF (admin only) ──────
    from fastapi import Depends as _Depends
    from veloiq_framework.auth.utils import require_role as _require_role

    @core_api.post("/help/generate-user-guide")
    async def generate_user_guide_endpoint(user: dict = _Depends(_require_role("Admin"))):
        from veloiq_framework.help.user_guide import generate_user_guide
        from veloiq_framework.cli.explorer import _find_project_root

        root = _find_project_root()
        if root is None:
            raise HTTPException(status_code=500, detail="Could not resolve host app root.")
        try:
            path = generate_user_guide(engine, extensions or [], root)
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"User guide generation failed: {exc}")
        return {"success": True, "path": str(path.relative_to(root))}

    # Mount all core data API endpoints under /api so they match API_URL="/api"
    # used by the frontend (both dev proxy and production same-origin).
    app.include_router(core_api, prefix="/api")


# ---------------------------------------------------------------------------
# VeloIQ Studio
# ---------------------------------------------------------------------------

class _SPAFiles(StaticFiles):
    """StaticFiles with SPA fallback: serves index.html for unmatched paths.

    HTML responses (index.html and every SPA-route fallback, including iframe
    documents such as ``/embedded/...``) are sent with ``Cache-Control:
    no-cache`` so browsers revalidate them.  Without it, a heuristically cached
    index.html keeps pointing at hashed ``/assets/index-*.js`` bundles that a
    frontend rebuild has since deleted, leaving the page blank (404 on the
    bundle).  The hashed assets themselves stay cacheable.
    """
    async def get_response(self, path: str, scope):
        from starlette.exceptions import HTTPException as _StarletteHTTPException
        try:
            response = await super().get_response(path, scope)
        except _StarletteHTTPException as ex:
            if ex.status_code != 404:
                raise
            response = await super().get_response("index.html", scope)
        if response.headers.get("content-type", "").startswith("text/html"):
            response.headers["Cache-Control"] = "no-cache"
        return response


def _mount_frontend(app: FastAPI, cfg: VeloIQConfig) -> None:
    """Serve the host app's built frontend dist/ at / for production deployments.

    Uses Starlette's ``default`` router fallback so that explicit mounts like
    ``/admin`` and ``/veloiq-studio`` take precedence over the SPA catch-all.
    """
    if cfg.serve_frontend is None:
        return
    dist = Path(cfg.serve_frontend)
    if not dist.exists():
        return
    # Serve static assets (JS/CSS/...) at /assets/ and / (SPA fallback).
    # Assets must be served by a regular mount so they're direct files.
    assets_dir = dist / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend_assets")
    # The SPA fallback only kicks in when no explicit route or mount matches.
    app.router.default = _SPAFiles(directory=str(dist), html=True)
    print(f"  🌐 Frontend: / → {dist}")


def _mount_studio(app: FastAPI, cfg: VeloIQConfig) -> None:
    """Mount the Studio API router and serve the pre-built frontend."""
    from veloiq_framework.studio import make_studio_router
    app.include_router(make_studio_router(cfg))

    static_dir = Path(__file__).parent / "studio" / "static"
    if static_dir.exists():
        app.mount(
            "/veloiq-studio",
            StaticFiles(directory=str(static_dir), html=True),
            name="veloiq_studio",
        )
        print("  🔬 VeloIQ Studio: /veloiq-studio/")
