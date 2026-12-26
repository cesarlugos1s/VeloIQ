import importlib
import os
import sys
from logging.config import fileConfig
from pathlib import Path

from sqlalchemy import engine_from_config, pool
from sqlmodel import SQLModel
from alembic import context

# Load .env so DATABASE_URL is available before importing models
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env", override=False)
except ImportError:
    pass

# Import every framework module that declares tables so autogenerate always includes them.
# Once Alembic owns the database, VeloIQ no longer creates tables on startup, so a table
# missing here never gets created (tests/test_alembic_scaffold.py guards this list).
import veloiq_framework.auth.models  # noqa: F401
import veloiq_framework.help.models  # noqa: F401
import veloiq_framework.access.models  # noqa: F401  (role access policies: veloiq_role_access_*, veloiq_role_feature_*)
import veloiq_framework.personalization_console.personalization_plan_models  # noqa: F401  (personalization plans: veloiq_personalization_plan*)
import veloiq_framework.shared_connection_registry.connection_registry_models  # noqa: F401  (shared registry: veloiq_registry_*)

# Auto-discover and import all app module models so autogenerate can detect them.
_modules_dir = Path(__file__).parent.parent / "app" / "modules"
if _modules_dir.exists():
    _backend_dir = str(_modules_dir.parent.parent)
    if _backend_dir not in sys.path:
        sys.path.insert(0, _backend_dir)
    for _mod_dir in sorted(_modules_dir.iterdir()):
        if (
            _mod_dir.is_dir()
            and not _mod_dir.name.startswith("__")
            and (_mod_dir / "models.py").exists()
        ):
            try:
                importlib.import_module(f"app.modules.{_mod_dir.name}.models")
            except Exception as _e:
                print(f"  ⚠️  alembic env: could not import app.modules.{_mod_dir.name}.models: {_e}")

# --- Extension model discovery ---
# The block above only scans the host app's own app/modules/ — extension
# packages (like iqvigilant) register their models dynamically at app
# runtime, which autogenerate never sees. Import them explicitly here.
try:
    import iqvigilant.modules as _iqv_modules_pkg
    _iqv_modules_dir = Path(_iqv_modules_pkg.__file__).parent
    for _mod_dir in sorted(_iqv_modules_dir.iterdir()):
        if (
            _mod_dir.is_dir()
            and not _mod_dir.name.startswith("__")
            and (_mod_dir / "models.py").exists()
        ):
            try:
                importlib.import_module(f"iqvigilant.modules.{_mod_dir.name}.models")
            except Exception as _e:
                print(f"  ⚠️  alembic env: could not import iqvigilant.modules.{_mod_dir.name}.models: {_e}")
except ImportError:
    pass

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Apply naming convention so all constraints get deterministic names.
# This is required for batch-mode migrations (SQLite) and good practice generally.
SQLModel.metadata.naming_convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}
target_metadata = SQLModel.metadata

# Read DATABASE_URL from environment; fall back to SQLite for safety
_db_url = os.environ.get("DATABASE_URL", "sqlite:///./app.db")
config.set_main_option("sqlalchemy.url", _db_url)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
