"""VeloIQ code generator — backend models → api.py + frontend TypeScript schemas + navigation config.

Drives ``veloiq generate``.  Projects can also invoke this directly::

    from veloiq_framework.api_schema_gen import run_api_schema_gen
    run_api_schema_gen()          # auto-discovers paths from CWD

Or from a project-level ``api_schema_gen.py``::

    from veloiq_framework.api_schema_gen import run_api_schema_gen
    run_api_schema_gen(
        modules_dir="app/modules",
        frontend_src="../frontend/src",
    )

For each module that contains a ``models.py`` the generator produces:

Backend (written into the module directory itself):
  ``api.py``  — auto-generated CRUD router using ``create_crud_router()``.
               Do not edit.  Use ``custom_api.py`` for custom endpoints.

Frontend (written into the frontend source tree):
  ``src/pages/{module}/{module}Schema.gen.ts``  — TypeScript field definitions.
  ``src/allModels.gen.ts``                      — barrel that imports all modules.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import warnings
from pathlib import Path


def run_api_schema_gen(
    modules_dir: str | Path | None = None,
    frontend_src: str | Path | None = None,
    project_root: str | Path | None = None,
) -> None:
    """Run the full code-generation pipeline.

    Discovery order for *project_root*:
      1. Explicit *project_root* argument.
      2. CWD (when running ``veloiq generate`` from the project root).
      3. CWD parent (when running from the ``backend/`` subdirectory).

    The generator looks for a project-level ``api_schema_gen.py`` in
    ``{project_root}/backend/`` or ``{project_root}/`` and delegates to it.
    If none is found it runs the built-in generator.
    """
    cwd = Path(project_root).resolve() if project_root else Path.cwd().resolve()
    calling_script = Path(sys.argv[0]).resolve() if sys.argv else None

    candidates = [
        cwd / "api_schema_gen.py",
        cwd / "backend" / "api_schema_gen.py",
        cwd.parent / "api_schema_gen.py",
        cwd.parent / "backend" / "api_schema_gen.py",
    ]
    script = next(
        (p for p in candidates if p.exists() and p.resolve() != calling_script),
        None,
    )

    if script:
        _run_script(script)
    else:
        _run_builtin(
            modules_dir=Path(modules_dir) if modules_dir else _guess_modules_dir(cwd),
            frontend_src=Path(frontend_src) if frontend_src else _guess_frontend_src(cwd),
        )


# ---------------------------------------------------------------------------
# Script delegation
# ---------------------------------------------------------------------------

def _run_script(script: Path) -> None:
    print(f"🔧 Running {script.name} …")
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(script.parent),
    )
    if result.returncode != 0:
        raise SystemExit(result.returncode)


# ---------------------------------------------------------------------------
# Built-in generator
# ---------------------------------------------------------------------------

def _run_builtin(modules_dir: Path, frontend_src: Path) -> None:
    """Scan modules_dir and generate api.py + TypeScript schemas for each module."""
    import importlib

    if not modules_dir.exists():
        print(f"❌ Modules directory not found: {modules_dir}")
        return

    pages_dir = frontend_src / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    backend_dir = modules_dir.parent.parent
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))

    from sqlmodel import SQLModel

    generated: list[str] = []
    # Entity models of each generated module (also the input of the portals' page schemas).
    module_entity_models: dict[str, list] = {}

    # Pre-load auth models so veloiq_user / veloiq_role / veloiq_tenant tables
    # are registered in SQLAlchemy's MetaData before any app module is imported.
    # Without this, FK columns that reference veloiq_user.id cause mapper errors
    # during configure_mappers() even though the FK is column-only (no ORM rel).
    try:
        import veloiq_framework.auth.models  # noqa: F401
    except Exception:
        pass

    # First pass: import every models.py silently so that cross-module forward
    # references (e.g. Optional["TeamMember"] in tasks when team hasn't loaded
    # yet) are resolved before the second pass processes each module.
    mod_dirs = sorted(
        d for d in modules_dir.iterdir()
        if d.is_dir() and not d.name.startswith("__") and (d / "models.py").exists()
    )
    for mod_dir in mod_dirs:
        # Suppress the "already contains a class" SAWarning that SQLAlchemy emits
        # when a module fails mid-import (partially registering some classes) and
        # is then re-imported in the second pass — expected artifact of two-pass loading.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*already contains a class.*")
            try:
                importlib.import_module(f"app.modules.{mod_dir.name}.models")
            except Exception:
                pass  # A later module may satisfy the missing forward ref; retry below.

    # Force SQLAlchemy to resolve all forward-reference relationships now that
    # every module has been imported.  Cross-module back_populates (e.g. Horse →
    # Stall across modules) fail mid-import because the target class doesn't
    # exist yet; calling configure_mappers() here, after all modules are loaded,
    # gives SQLAlchemy the complete picture it needs before introspection begins.
    try:
        from sqlalchemy.orm import configure_mappers
        configure_mappers()
    except Exception as _mapper_exc:
        print(
            f"\n❌  ORM mapper initialization failed — aborting generate to preserve existing schemas.\n"
            f"    Fix the error below, then re-run `veloiq generate`.\n\n"
            f"    {_mapper_exc}\n"
        )
        raise SystemExit(1)

    for mod_dir in mod_dirs:
        module_name = mod_dir.name

        dotted = f"app.modules.{module_name}.models"
        try:
            importlib.import_module(dotted)
        except Exception as exc:
            print(f"  ⚠️  {module_name}: could not import ({exc})")
            continue

        # Collect models belonging to this module, including link/junction
        # tables so that many-to-many relations get their own CRUD endpoints.
        module_models = [
            cls for cls in _iter_subclasses(SQLModel)
            if getattr(cls, "__module__", "") == f"app.modules.{module_name}.models"
            and getattr(cls, "__tablename__", None)
        ]
        if not module_models:
            continue

        # Separate link/junction tables from entity models.
        # Link tables need CRUD endpoints (for RelationsExplorer M2M queries)
        # but must NOT appear as entity models in the frontend schema / navigation.
        entity_models = [m for m in module_models if not _is_link_model(m)]
        module_entity_models[module_name] = entity_models

        # ── Generate backend api.py ───────────────────────────────────────
        api_py = mod_dir / "api.py"
        if not api_py.exists():
            api_py.write_text(_build_api_py(module_name, module_models))
            print(f"  ✅ {module_name}/api.py ({len(module_models)} model(s))")
        else:
            # Regenerate only if it is itself auto-generated (first line marker).
            first_line = api_py.read_text().splitlines()[0] if api_py.stat().st_size else ""
            if first_line.startswith("# AUTO-GENERATED"):
                api_py.write_text(_build_api_py(module_name, module_models))
                print(f"  🔄 {module_name}/api.py (regenerated)")
            else:
                print(f"  ⏭️  {module_name}/api.py is custom — skipped")

        # ── Generate frontend TypeScript schema ───────────────────────────
        # Only entity models (not link tables) appear in the TS schema.
        out_dir = pages_dir / module_name
        out_dir.mkdir(parents=True, exist_ok=True)
        schema_lines = _build_ts_schema_lines(module_name, entity_models)
        # Append any named queries defined in this module's queries.py.
        named_query_lines = _collect_named_query_ts_lines(mod_dir, module_name)
        schema_lines += named_query_lines
        schema_lines += ["];", "", f"export default {module_name}ModelsGen;", ""]
        (out_dir / f"{module_name}Schema.gen.ts").write_text("\n".join(schema_lines))
        print(f"  ✅ {module_name}Schema.gen.ts")
        _write_manual_schema_if_missing(module_name, out_dir)
        _write_merged_schema(module_name, out_dir)

        generated.append(module_name)

    _write_all_models(generated, frontend_src)

    # ── External portals: their own page schemas and (first time) menus ──────
    from veloiq_framework.portals.generate_portal_page_schemas import generate_portal_page_schemas
    generate_portal_page_schemas(backend_dir.parent, module_entity_models)

    # Collect model names per module for navConfig (order matches generated order)
    module_model_names: dict[str, list[str]] = {}
    for mod_dir in mod_dirs:
        module_name = mod_dir.name
        if module_name not in generated:
            continue
        dotted = f"app.modules.{module_name}.models"
        try:
            import importlib as _il
            _mod = _il.import_module(dotted)
            from sqlmodel import SQLModel as _SM
            names = [
                cls.__name__
                for cls in _iter_subclasses(_SM)
                if getattr(cls, "__module__", "") == f"app.modules.{module_name}.models"
                and getattr(cls, "__tablename__", None)
                and not _is_link_model(cls)
            ]
            module_model_names[module_name] = names
        except Exception:
            module_model_names[module_name] = []

    _update_nav_config(generated, module_model_names, frontend_src)

    # ── Sync installed extension schema files ─────────────────────────────────
    _sync_extension_schemas(frontend_src)

    print(f"\n✅ Generation complete — {len(generated)} module(s).")


# ---------------------------------------------------------------------------
# api.py builder
# ---------------------------------------------------------------------------

def _build_api_py(module_name: str, models: list) -> str:
    """Produce the content of an auto-generated api.py for one module."""
    model_names = [m.__name__ for m in models]
    imports = ", ".join(model_names)

    if len(models) == 1:
        body = f"router = create_crud_router({model_names[0]})"
    else:
        sub_routers = "\n".join(
            f"router.include_router(create_crud_router({name}))"
            for name in model_names
        )
        body = f"router = APIRouter()\n{sub_routers}"

    lines = [
        "# AUTO-GENERATED — do not edit. Run `veloiq generate` to update.",
        f'"""Standard CRUD API for the {module_name} module."""',
    ]
    if len(models) > 1:
        lines.append("from fastapi import APIRouter")
    lines += [
        "from veloiq_framework.crud import create_crud_router",
        f"from .models import {imports}",
        "",
        body,
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# TypeScript schema builder
# ---------------------------------------------------------------------------

def _build_ts_schema(module_name: str, models: list) -> str:
    """Compatibility wrapper — returns the complete TypeScript schema file content."""
    lines = _build_ts_schema_lines(module_name, models)
    lines += ["];", "", f"export default {module_name}Models;", ""]
    return "\n".join(lines)


def _build_ts_schema_lines(module_name: str, models: list, portal_roles: list[str] | None = None,
                           generated_header: str = "// AUTO-GENERATED — do not edit. Run `veloiq generate` to update.") -> list[str]:
    """Return the lines of ``{module}Schema.gen.ts`` for *models* (without the closing ``];``).

    :param portal_roles: For an external portal's schema: keep only the fields
        these roles can read (``veloiq_field(read_roles=…)``) and the relations to
        models they can read (``@model_access``), as the server does for them.
    :param generated_header: First line of the file.
    """
    from sqlalchemy.inspection import inspect as sa_inspect
    from veloiq_framework.portals.portal_role_read_access import (
        field_readable_by_roles,
        tablename_readable_by_roles,
    )
    from sqlmodel import SQLModel as _SM_all

    # Build a global set of link/junction table names across ALL loaded modules.
    # This prevents the auto-discover FK loop from adding cross-module link tables
    # as direct relations on entity show pages.
    _all_link_table_names: set[str] = set()
    for _cls in _iter_subclasses(_SM_all):
        if getattr(_cls, "__tablename__", None) and _is_link_model(_cls):
            _all_link_table_names.add(_cls.__tablename__)

    lines = [
        generated_header,
        "import type { ModelDef } from '@juicemantics/veloiq-ui';",
        "",
        f"export const {module_name}ModelsGen: ModelDef[] = [",
    ]

    for model in models:
        model_name = model.__name__
        tablename = getattr(model, "__tablename__", model_name.lower())
        try:
            mapper = sa_inspect(model)
            pk_field = next(
                (p.key for p in mapper.column_attrs if any(c.primary_key for c in p.columns)),
                "id",
            )
            _TIMESTAMP_KEYS = {"created_at", "updated_at", "creation_date", "modification_date"}
            # System-managed fields inherited from StandardEidModel — never shown in the UI.
            _SYSTEM_ONLY_KEYS = {"cwuri", "creation_date", "modification_date"}
            fields = []
            timestamp_fields = []
            for p in mapper.column_attrs:
                if p.key == pk_field:
                    continue
                if p.key in _SYSTEM_ONLY_KEYS:
                    continue
                if portal_roles is not None and not field_readable_by_roles(model, p.key, portal_roles):
                    continue
                col = p.columns[0]
                ts_type = _col_to_ts_type(col, field_key=p.key)
                label = p.key.replace("_", " ").title()
                # If the column is a FK, add reference so the UI renders a dropdown.
                reference_extra = ""
                if col.foreign_keys:
                    fk = next(iter(col.foreign_keys))
                    ref_table = fk.column.table.name
                    reference_extra = f', reference: "{ref_table}"'
                # Emit required: true for non-nullable columns with no default.
                required_extra = ""
                if (
                    not col.nullable
                    and col.default is None
                    and col.server_default is None
                    and p.key not in _TIMESTAMP_KEYS
                ):
                    required_extra = ", required: true"
                # Emit default: value for scalar Python-side defaults (not FK, not timestamps).
                default_extra = ""
                if (
                    not col.foreign_keys
                    and p.key not in _TIMESTAMP_KEYS
                    and col.default is not None
                ):
                    try:
                        import sqlalchemy as _sa
                        if isinstance(col.default, _sa.ColumnDefault):
                            arg = col.default.arg
                            if not callable(arg):
                                default_extra = f", default: {json.dumps(arg)}"
                    except Exception:
                        pass
                # Emit veloiq_field read/write role restrictions if present.
                role_extra = ""
                try:
                    fi = model.model_fields.get(p.key)
                    if fi is not None:
                        jse = getattr(fi, "json_schema_extra", None)
                        if isinstance(jse, dict):
                            if "veloiq_read_roles" in jse:
                                rr = jse["veloiq_read_roles"]
                                role_extra += f', readRoles: {_to_ts_array(rr)}'
                            if "veloiq_write_roles" in jse:
                                wr = jse["veloiq_write_roles"]
                                role_extra += f', writeRoles: {_to_ts_array(wr)}'
                except Exception:
                    pass
                # Emit options, description, and view-type hint from json_schema_extra.
                options_extra = ""
                desc_extra = ""
                view_type_extra = ""
                try:
                    fi = model.model_fields.get(p.key)
                    if fi is not None:
                        jse = getattr(fi, "json_schema_extra", None) or {}
                        if isinstance(jse, dict):
                            if "options" in jse:
                                raw_opts = jse["options"]
                                # FieldDef.options expects { label, value }[] — normalise plain-value
                                # arrays. None marks an Optional field's "no value" (already covered by
                                # clearing the select) and a raw null entry crashes antd's Select.
                                if raw_opts and all(v is None or isinstance(v, (str, int, float, bool)) for v in raw_opts):
                                    ts_opts = "[" + ", ".join(
                                        f'{{ label: {json.dumps(v)}, value: {json.dumps(v)} }}'
                                        for v in raw_opts if v is not None
                                    ) + "]"
                                else:
                                    ts_opts = json.dumps(raw_opts)
                                options_extra = f", options: {ts_opts}"
                            if "veloiq_view_type" in jse:
                                vt = jse["veloiq_view_type"]
                                view_type_extra = f', showViewType: "read-only-{vt}"'
                                if vt not in _SHOW_ONLY_FIELD_VIEW_TYPES:
                                    view_type_extra += f', editViewType: "editable-{vt}"'
                        desc = getattr(fi, "description", None)
                        if desc:
                            desc_extra = f", description: {json.dumps(desc)}"
                except Exception:
                    pass
                # Auto-generate options from Python Literal type annotations.
                if not options_extra:
                    try:
                        fi = model.model_fields.get(p.key)
                        if fi is not None:
                            annotation = getattr(fi, 'annotation', None)
                            if annotation is not None:
                                from typing import get_origin, get_args
                                from typing import Literal as _LiteralType
                                # Check for Literal["A", "B"] directly
                                if get_origin(annotation) is _LiteralType:
                                    lit_args = get_args(annotation)
                                else:
                                    # Check for Optional[Literal[...]] = Union[Literal[...], None]
                                    lit_args = None
                                    for arg in get_args(annotation):
                                        if get_origin(arg) is _LiteralType:
                                            lit_args = get_args(arg)
                                            break
                                if lit_args:
                                    ts_opts = "[" + ", ".join(
                                        f'{{ label: {json.dumps(v)}, value: {json.dumps(v)} }}'
                                        for v in lit_args
                                    ) + "]"
                                    options_extra = f", options: {ts_opts}"
                    except Exception:
                        pass
                # Auto-generate default from SQLModel Field(default=...).
                if not default_extra:
                    try:
                        fi = model.model_fields.get(p.key)
                        if fi is not None:
                            try:
                                from pydantic_core import PydanticUndefined
                            except ImportError:
                                from pydantic.fields import PydanticUndefined
                            pydantic_default = getattr(fi, 'default', PydanticUndefined)
                            if pydantic_default is not PydanticUndefined and not callable(pydantic_default):
                                default_extra = f", default: {json.dumps(pydantic_default)}"
                    except Exception:
                        pass
                field_str = f'{{ key: "{p.key}", label: "{label}", type: "{ts_type}"{reference_extra}{required_extra}{default_extra}{options_extra}{desc_extra}{role_extra}{view_type_extra} }}'
                if p.key in _TIMESTAMP_KEYS:
                    timestamp_fields.append(field_str)
                else:
                    fields.append(field_str)
            fields.extend(timestamp_fields)
            if not fields:
                print(
                    f"  ⚠️  {model.__name__}: no fields found — schema will be empty.\n"
                    f"     Check models.py: use jm_relationship (not Relationship/relationship),\n"
                    f"     do not add 'from __future__ import annotations'."
                )
        except Exception as exc:
            print(
                f"  ❌ {model.__name__}: field introspection failed — {exc}\n"
                f"     Schema will be empty. Check models.py:\n"
                f"     - Use jm_relationship from veloiq_framework (not Relationship/relationship)\n"
                f"     - Do not add 'from __future__ import annotations'\n"
                f"     - Guard cross-module imports with 'if TYPE_CHECKING'"
            )
            pk_field = "id"
            fields = []

        # A many-to-one relation stored in a link table (``jm_relationship(link_model=…, max_items=1)``)
        # becomes a field holding the related row's id, like a foreign-key column, so the UI shows the
        # related row's title and lets the user pick it. Its relation tab is still emitted below.
        from veloiq_framework.link_table_many_to_one import link_table_many_to_one_relations
        for link_relation in link_table_many_to_one_relations(model):
            related_tablename = getattr(link_relation.related_model, "__tablename__",
                                        link_relation.related_model.__name__.lower())
            if portal_roles is not None and not tablename_readable_by_roles(related_tablename, portal_roles):
                continue
            if any(f'key: "{link_relation.field_key}"' in field_str for field_str in fields):
                continue
            link_label = link_relation.field_key.replace("_", " ").title()
            link_required = ", required: true" if link_relation.is_required else ""
            fields.append(
                f'{{ key: "{link_relation.field_key}", label: "{link_label}", type: "string", '
                f'reference: "{related_tablename}", viaLinkTable: true{link_required} }}'
            )

        # Discover SQLAlchemy relationships → RelationDef entries.
        # Three cases are handled:
        #
        # 1. ONETOMANY (direct FK child → parent):
        #       RelationsExplorer queries {child_resource}?{targetKey}={current_record.pk}
        #    where targetKey is the FK column on the child side.
        #
        # 2. MANYTOMANY (via link/junction table):
        #       RelationsExplorer queries {resourcePath}?{targetKey}={current_record.pk}
        #    where resourcePath is the link table name, targetKey is eid_from,
        #    and otherKey / otherResource point to the target entity.
        #
        # 3. MANYTOONE: already represented as FK fields — no relation entry emitted.
        relations = []
        try:
            from sqlalchemy.orm import ONETOMANY, MANYTOMANY
            orm_covered_children: set[str] = set()
            for rel in mapper.relationships:
                rel_label = rel.key.replace("_", " ").title()
                other_cls = rel.mapper.class_
                other_tablename = getattr(other_cls, "__tablename__", other_cls.__name__.lower())
                if portal_roles is not None and not tablename_readable_by_roles(other_tablename, portal_roles):
                    continue
                if rel.direction == ONETOMANY:
                    # Skip link/junction tables — their back-refs are
                    # infrastructure, not meaningful entity relations.
                    if other_tablename in _all_link_table_names:
                        continue
                    orm_covered_children.add(other_tablename)
                    # The FK column is on the remote (child) side.
                    remote_cols = list(rel.remote_side)
                    target_key = remote_cols[0].key if remote_cols else "id"
                    is_recursive = other_cls is model
                    if is_recursive:
                        other_pk = next(
                            (p.key for p in sa_inspect(other_cls).column_attrs if any(c.primary_key for c in p.columns)),
                            "id",
                        )
                        extra = (
                            f', isRecursive: true'
                            f', otherKey: "{other_pk}"'
                            f', otherResource: "{other_tablename}"'
                            f', resourcePath: "{other_tablename}"'
                            f', showViewType: "tree-details"'
                            f', showViewTypeFromCsv: true'
                        )
                    else:
                        extra = ''
                    relations.append(
                        f'{{ resource: "{other_tablename}", targetKey: "{target_key}", label: "{rel_label}"{extra} }}'
                    )

                elif rel.direction == MANYTOMANY and rel.secondary is not None and rel.secondary.name:
                    # Many-to-many via a link/junction table.
                    link_tablename = rel.secondary.name
                    if portal_roles is not None and not tablename_readable_by_roles(link_tablename, portal_roles):
                        continue
                    # Determine which link-table FK column references the local entity
                    # (targetKey — used to query the link table for the current record)
                    # and which references the remote entity (otherKey — the record to show).
                    # We resolve this by inspecting the FK targets on each secondary column.
                    # Determine which link-table column references the local entity
                    # (targetKey) vs the remote entity (otherKey) by checking FK columns
                    # that have the same table as the local entity's PK column.
                    # Fallback: assume eid_from is local, eid_to is remote.
                    target_key = "eid_from"
                    other_key = "eid_to"
                    # The relationship's own join conditions say which link column joins
                    # the local entity and which joins the remote one.  This is the only
                    # reliable source for self-referential links, where both link columns
                    # reference the same table (forward and reverse relations differ only
                    # in the direction of primaryjoin/secondaryjoin).
                    local_link_columns = [link_col for _, link_col in rel.synchronize_pairs]
                    remote_link_columns = [link_col for _, link_col in rel.secondary_synchronize_pairs]
                    if local_link_columns and remote_link_columns:
                        target_key = local_link_columns[0].key
                        other_key = remote_link_columns[0].key

                    # Detect reverse relation name from the other model.
                    other_mapper = sa_inspect(other_cls)
                    reverse_rel_name = ""
                    for other_rel in other_mapper.relationships:
                        if (
                            other_rel.direction == MANYTOMANY
                            and other_rel.secondary is not None
                            and other_rel.secondary.name is not None
                            and other_rel.secondary.name == link_tablename
                        ):
                            reverse_rel_name = other_rel.key
                            break

                    extra = (
                        f', resourcePath: "{link_tablename}"'
                        f', otherKey: "{other_key}"'
                        f', otherResource: "{other_cls.__name__}"'
                    )
                    if other_cls is model:
                        # Self-referential link: forward and reverse relations share the
                        # same secondary table, so the counterpart lookup above would give
                        # both the same name.  Each side is named by its own key instead,
                        # so view configuration resolves them to distinct relations.
                        reverse_rel_name = rel.key
                    if reverse_rel_name:
                        extra += f', relationName: "{reverse_rel_name}"'
                    relations.append(
                        f'{{ resource: "{other_cls.__name__}", targetKey: "{target_key}", label: "{rel_label}"{extra} }}'
                    )

            # Auto-discover FK back-relations not covered by explicit ORM relationship declarations.
            # A bare FK column (e.g. trip_id on trip_manifest) registers in SQLAlchemy's MetaData
            # but not in the mapper's relationship list, so the ORM loop above misses it.
            # This pass closes that gap so parent show pages get linked tables for free.
            from sqlmodel import SQLModel as _SM_all
            
            for child_table in _SM_all.metadata.tables.values():
                if child_table.name == tablename:
                    continue  # skip self
                if child_table.name in orm_covered_children:
                    continue  # already handled by an ORM relationship declaration
                if child_table.name in _all_link_table_names:
                    continue  # skip link/junction tables (M2M handled by ORM relations)
                if portal_roles is not None and not tablename_readable_by_roles(child_table.name, portal_roles):
                    continue
                for col in child_table.columns:
                    if not col.foreign_keys:
                        continue
                    for fk in col.foreign_keys:
                        if fk.column.table.name == tablename and child_table.name not in orm_covered_children:
                            child_label = child_table.name.replace("_", " ").title()
                            relations.append(
                                f'{{ resource: "{child_table.name}", targetKey: "{col.name}", label: "{child_label}" }}'
                            )
                            orm_covered_children.add(child_table.name)
        except Exception:
            pass

        model_label = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', model_name)
        # Extra UI config declared on the model via __veloiq_ui__ = {"listViewType": "gallery", ...}
        veloiq_ui: dict = getattr(model, "__veloiq_ui__", {}) or {}
        extra_props = []
        if "listViewType" in veloiq_ui:
            extra_props.append(f'    listViewType: "{veloiq_ui["listViewType"]}",')
        # Where the gallery / image views take each record's picture from: a URL
        # field of the model, or a relation to File records (__veloiq_ui__["imageSource"]).
        image_source = veloiq_ui.get("imageSource")
        if isinstance(image_source, str) and image_source:
            extra_props.append(f'    imageSource: {json.dumps(image_source)},')
        # The fields the map view takes each record's position from: a latitude and a
        # longitude field of the model (__veloiq_ui__["mapLocation"]).
        map_location = veloiq_ui.get("mapLocation")
        if isinstance(map_location, dict) and map_location.get("latitude") and map_location.get("longitude"):
            extra_props.append(
                f'    mapLocation: {json.dumps({"latitude": str(map_location["latitude"]), "longitude": str(map_location["longitude"])})},'
            )
        # Developer-configured fields whose values compose this model's title /
        # __str__ (set via `veloiq set-title`, stored on __veloiq_ui__["titleFields"]).
        title_fields = veloiq_ui.get("titleFields")
        if isinstance(title_fields, (list, tuple)) and title_fields:
            extra_props.append(f'    titleFields: {_to_ts_array([str(f) for f in title_fields])},')
        # Emit class docstring as description if present.
        raw_doc = getattr(model, "__doc__", None)
        if raw_doc:
            doc = " ".join(raw_doc.split())  # collapse whitespace
            if doc and not doc.startswith(model_name):  # skip Pydantic auto-doc
                extra_props.append(f'    description: {json.dumps(doc)},')

        lines += [
            "  {",
            f'    name: "{model_name}",',
            f'    label: "{model_label}",',
            f'    resource: "{tablename}",',
            f'    pkField: "{pk_field}",',
            *extra_props,
            "    fields: [",
            *[f"      {f}," for f in fields],
            "    ],",
            "    relations: [",
            *[f"      {r}," for r in relations],
            "    ],",
            "  },",
        ]

    return lines


def _to_ts_array(values: list[str]) -> str:
    """Convert a Python list of strings to a TypeScript array literal."""
    inner = ", ".join(f'"{v}"' for v in values)
    return f"[{inner}]"


_IMAGE_URL_FIELD_NAMES = {"avatar_url", "image_url", "photo_url", "thumbnail_url", "cover_url", "picture_url"}

# Field view-type suffixes that only have a read-only renderer (no editable counterpart).
_SHOW_ONLY_FIELD_VIEW_TYPES: frozenset[str] = frozenset({"qrcode", "relative", "truncated-text"})


def _col_to_ts_type(col, field_key: str = "") -> str:
    """Map a SQLAlchemy column type to a DynamicResource field type string."""
    from sqlalchemy import types
    if field_key in _IMAGE_URL_FIELD_NAMES:
        return "image_url"
    t = col.type
    if isinstance(t, (types.Integer, types.BigInteger, types.SmallInteger, types.Numeric, types.Float)):
        return "number"
    if isinstance(t, types.Boolean):
        return "boolean"
    if isinstance(t, types.Date):
        return "date"
    if isinstance(t, types.DateTime):
        return "datetime"
    return "string"


# ---------------------------------------------------------------------------
# Manual schema sidecar + merged schema writers
# ---------------------------------------------------------------------------

#: Where generated schemas get the merge of their overrides (one implementation for every app and portal).
_SCHEMA_MERGE_IMPORT = "import { mergeUiModelSchemas } from '@juicemantics/veloiq-ui';"


def _write_manual_schema_if_missing(module_name: str, out_dir: Path) -> None:
    manual_file = out_dir / f"{module_name}Schema.manual.ts"
    if manual_file.exists():
        return
    lines = [
        "import type { ModelOverride } from '@juicemantics/veloiq-ui';",
        "",
        f"export const {module_name}ManualOverrides: ModelOverride[] = [",
        "    // Add field/relation/model overrides here. This file is never overwritten by veloiq generate.",
        "    // Examples:",
        "    // {",
        "    //     name: 'MyModel',",
        "    //     fields: [",
        "    //         // Override an existing field's view type:",
        "    //         { key: 'description', showViewType: 'read-only-markdown', editViewType: 'editable-markdown' },",
        "    //         // Leave a field out of this model's pages:",
        "    //         { key: 'internal_notes', omit: true },",
        "    //         // Add a new virtual field:",
        "    //         { key: 'custom_field', label: 'Custom', type: 'string' },",
        "    //     ],",
        "    //     relations: [",
        "    //         // Override a relation's label:",
        "    //         { resource: 'task', label: 'Project Tasks' },",
        "    //         // Leave a relation out of this model's pages:",
        "    //         { resource: 'audit_entry', omit: true },",
        "    //     ],",
        "    // },",
        "];",
        "",
    ]
    manual_file.write_text("\n".join(lines))
    print(f"  ✅ {module_name}Schema.manual.ts (created)")


def _write_merged_schema(module_name: str, out_dir: Path, with_extension_overrides: bool = False) -> None:
    """Write ``{module}Schema.ts``: the generated models with the overrides applied by
    ``mergeUiModelSchemas`` (``@juicemantics/veloiq-ui``).

    :param with_extension_overrides: The module comes from an extension that
        ships its own overrides (copied to ``{module}Schema.extensionOverrides.ts``):
        they are applied first, then the host's ``{module}Schema.manual.ts`` on top.
    """
    merged_file = out_dir / f"{module_name}Schema.ts"
    override_lists = [f"{module_name}ManualOverrides"]
    imports = [
        _SCHEMA_MERGE_IMPORT,
        "import type { ModelDef } from '@juicemantics/veloiq-ui';",
        f"import {{ {module_name}ModelsGen }} from './{module_name}Schema.gen';",
        f"import {{ {module_name}ManualOverrides }} from './{module_name}Schema.manual';",
    ]
    if with_extension_overrides:
        imports.append(
            f"import {{ {module_name}ManualOverrides as {module_name}ExtensionOverrides }} "
            f"from './{module_name}Schema.{EXTENSION_OVERRIDES_FILE_SUFFIX}';"
        )
        override_lists.insert(0, f"{module_name}ExtensionOverrides")
    lines = [
        "// AUTO-GENERATED — do not edit. Run `veloiq generate` to update.",
        *imports,
        "",
        "// Overrides in the order they apply (an extension's own first, then the app's).",
        f"export const {module_name}Models: ModelDef[] = mergeUiModelSchemas({module_name}ModelsGen, {', '.join(override_lists)});",
        "",
        f"export default {module_name}Models;",
        "",
    ]
    merged_file.write_text("\n".join(lines))
    print(f"  ✅ {module_name}Schema.ts (merged)")


#: Suffix of the host copy of an extension's own ``{module}Schema.manual.ts``.
EXTENSION_OVERRIDES_FILE_SUFFIX = "extensionOverrides"


#: The main application's per-field overrides, merged into the models by ``allModels.gen.ts``.
APP_PAGE_OVERRIDES_FILE_NAME = "appPageOverrides.json"


# allModels.gen.ts writer
# ---------------------------------------------------------------------------

def _write_all_models(modules: list[str], frontend_src: Path) -> None:
    pages_dir = frontend_src / "pages"
    valid = [m for m in modules if (pages_dir / m / f"{m}Schema.gen.ts").exists()]
    # The Portal Builder's field overrides of the main application; absent until it saves one.
    app_overrides_file = frontend_src / APP_PAGE_OVERRIDES_FILE_NAME
    if not app_overrides_file.exists():
        app_overrides_file.write_text("[]\n")
    lines = [
        "// AUTO-GENERATED — do not edit. Run `veloiq generate` to update.",
        "import { mergeUiModelSchemas } from '@juicemantics/veloiq-ui';",
        "import type { ModelDef, ModelOverride } from '@juicemantics/veloiq-ui';",
        f'import appPageOverrides from "./{APP_PAGE_OVERRIDES_FILE_NAME}";',
        "",
    ]
    for mod in valid:
        lines.append(f'import {{ {mod}Models }} from "./pages/{mod}/{mod}Schema";')
    lines += [
        "",
        "// Applies the application's own per-field overrides (appPageOverrides.json) on top of a module's models.",
        "const withAppOverrides = (models: ModelDef[]): ModelDef[] => {",
        "  const modelNames = new Set(models.map((model) => model.name));",
        "  const own = (appPageOverrides as ModelOverride[]).filter((override) => modelNames.has(override.name));",
        "  return own.length ? mergeUiModelSchemas(models, own) : models;",
        "};",
        "",
        "export const allModuleRegistrations: Array<{ moduleName: string; models: ModelDef[] }> = [",
    ]
    for mod in valid:
        lines.append(f'  {{ moduleName: "{mod}", models: withAppOverrides({mod}Models ?? []) }},')
    lines += [
        "];",
        "",
        "export const allSystemModels: ModelDef[] = allModuleRegistrations.flatMap((r) => r.models);",
        "",
    ]
    (frontend_src / "allModels.gen.ts").write_text("\n".join(lines))
    print(f"📦 allModels.gen.ts updated ({len(valid)} modules)")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _iter_subclasses(base: type) -> list[type]:
    out: list[type] = []
    stack = list(base.__subclasses__())
    while stack:
        cls = stack.pop()
        out.append(cls)
        stack.extend(cls.__subclasses__())
    return out


# Cache of link-table names discovered from SQLAlchemy MANYTOMANY secondary tables.
# Built once lazily — after configure_mappers() has resolved all relationships.
_link_table_names_cache: set[str] | None = None


def _build_link_table_names() -> set[str]:
    """Collect every link/junction table name from resolved MANYTOMANY relationships.

    SQLAlchemy's ORM tracks the ``secondary`` table on every MANYTOMANY
    relationship — this is the *authoritative* source of truth.  The heuristic
    fallback in ``_is_link_model`` is only needed when ``configure_mappers()``
    has not yet been called (e.g. the explorer's minimal scan path).
    """
    from sqlalchemy.orm import MANYTOMANY
    from sqlalchemy.inspection import inspect as sa_inspect
    from sqlmodel import SQLModel as _SM

    link_names: set[str] = set()
    for cls in _iter_subclasses(_SM):
        try:
            mapper = sa_inspect(cls)
        except Exception:
            continue
        for rel in mapper.relationships:
            if rel.direction == MANYTOMANY and rel.secondary is not None and rel.secondary.name:
                link_names.add(rel.secondary.name)
    return link_names


def _is_link_model(cls: type) -> bool:
    """Return ``True`` when *cls* is a link/junction table (M2M intermediary).

    Uses the ORM's resolved MANYTOMANY secondary tables as the authoritative
    source of truth.  The cache must have been populated (by calling
    ``_ensure_link_cache()`` or indirectly via ``_run_builtin``).
    """
    global _link_table_names_cache

    tablename = getattr(cls, "__tablename__", None)
    if not tablename:
        return False

    if _link_table_names_cache is None:
        _link_table_names_cache = _build_link_table_names()

    return tablename in _link_table_names_cache


# ---------------------------------------------------------------------------
# Named query TypeScript helpers
# ---------------------------------------------------------------------------

def _collect_named_query_ts_lines(mod_dir: Path, module_name: str) -> list[str]:
    """Return TypeScript lines for all NamedQuery instances in this module.

    Sources: queries.py (hand-written) and named_queries.json (Studio-generated).
    """
    import importlib

    lines: list[str] = []

    # Hand-written queries.py.
    queries_file = mod_dir / "queries.py"
    if queries_file.exists():
        try:
            from veloiq_framework.queries import NamedQuery
            qs_mod = importlib.import_module(f"app.modules.{module_name}.queries")
            for attr_name in dir(qs_mod):
                obj = getattr(qs_mod, attr_name)
                if isinstance(obj, NamedQuery):
                    lines += _build_ts_named_query(obj)
                    print(f"  ✅ {module_name}/{obj.name} (named query)")
        except Exception as exc:
            print(f"  ⚠️  {module_name}/queries: could not import ({exc})")

    # Declarative named_queries.json.
    json_path = mod_dir / "named_queries.json"
    if json_path.exists():
        try:
            # Ensure models are registered before resolving.
            try:
                importlib.import_module(f"app.modules.{module_name}.models")
            except Exception:
                pass
            from veloiq_framework.query_def import build_named_query, load_defs
            for qdef in load_defs(json_path):
                nq = build_named_query(qdef, module_name)
                if nq is not None:
                    lines += _build_ts_named_query(nq)
                    print(f"  ✅ {module_name}/{nq.name} (named query / json)")
        except Exception as exc:
            print(f"  ⚠️  {module_name}/named_queries.json: could not process ({exc})")

    return lines


def _build_ts_named_query(q: "object") -> list[str]:
    """Return TypeScript lines for a single NamedQuery to insert into the ModelDef array."""
    from veloiq_framework.queries import NamedQuery, NamedQueryField
    from veloiq_framework.models import get_pk_field_name

    assert isinstance(q, NamedQuery)

    pk_field = get_pk_field_name(q.primary_model)
    primary_tablename = getattr(q.primary_model, "__tablename__", q.primary_model.__name__.lower())
    name_pascal = "".join(part.title() for part in q.name.split("_"))
    model_label = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', name_pascal)

    # Build field entries.
    field_lines: list[str] = []
    for f in q.fields:
        parts = [f'key: "{f.key}"', f'label: "{f.label}"', f'type: "{f.type}"']
        if f.reference:
            parts.append(f'reference: "{f.reference}"')
        if f.read_only:
            parts.append("readOnly: true")
        field_lines.append("{ " + ", ".join(parts) + " }")

    # defaultSort
    sort_str = ""
    if q.default_sort:
        sort_str = f'    defaultSort: {{ field: "{q.default_sort[0]}", order: "{q.default_sort[1]}" }},'

    lines = ["  {"]
    lines.append(f'    name: "{name_pascal}",')
    lines.append(f'    label: "{q.label}",')
    lines.append(f'    resource: "{q.name}",')
    lines.append(f'    pkField: "{pk_field}",')
    lines.append("    isNamedQuery: true,")
    lines.append(f'    primaryResource: "{primary_tablename}",')
    lines.append(f'    listViewType: "{q.list_view_type}",')
    if sort_str:
        lines.append(sort_str)
    lines.append("    fields: [")
    for fl in field_lines:
        lines.append(f"      {fl},")
    lines.append("    ],")
    lines.append("    relations: [],")
    lines.append("  },")
    return lines


# ---------------------------------------------------------------------------
# navigation.config.json management
# ---------------------------------------------------------------------------

_ICON_KEYWORD_MAP: list[tuple[re.Pattern, str]] = [
    (re.compile(r"dashboard|overview|home", re.I), "DashboardOutlined"),
    (re.compile(r"user|person|people|member|staff|employee|contact|customer|client", re.I), "UserOutlined"),
    (re.compile(r"team|group|department|division|unit|crew", re.I), "TeamOutlined"),
    (re.compile(r"role|permission|access|security|privilege|policy", re.I), "LockOutlined"),
    (re.compile(r"tenant|organization|company|account|workspace|business", re.I), "BankOutlined"),
    (re.compile(r"task|todo|checklist|backlog|ticket", re.I), "CheckSquareOutlined"),
    (re.compile(r"project|initiative|program|campaign|sprint|epic", re.I), "FolderOpenOutlined"),
    (re.compile(r"invoice|bill|payment|financ|transaction|ledger|accounting|receipt", re.I), "FileTextOutlined"),
    (re.compile(r"product|catalog|inventory|stock|sku|variant", re.I), "ShoppingOutlined"),
    (re.compile(r"order|purchase|sale|cart|checkout|shipment", re.I), "ShoppingCartOutlined"),
    (re.compile(r"setting|config|preference|option|setup", re.I), "SettingOutlined"),
    (re.compile(r"report|analytic|metric|stat|chart|analysis|insight", re.I), "BarChartOutlined"),
    (re.compile(r"document|file|attachment|note|memo|contract|paper", re.I), "FileOutlined"),
    (re.compile(r"calendar|event|schedule|appointment|booking|slot", re.I), "CalendarOutlined"),
    (re.compile(r"message|email|notification|comment|chat|inbox|mail", re.I), "MailOutlined"),
    (re.compile(r"categor|tag|label|class", re.I), "TagOutlined"),
    (re.compile(r"location|address|region|area|country|city|place|site", re.I), "EnvironmentOutlined"),
    (re.compile(r"equipment|asset|machine|hardware", re.I), "ToolOutlined"),
    (re.compile(r"log|audit|histor|trail|activity", re.I), "HistoryOutlined"),
    (re.compile(r"animal|pet|livestock|breed|horse", re.I), "DatabaseOutlined"),
    (re.compile(r"building|room|floor|facility|barn|stable|stall", re.I), "HomeOutlined"),
    (re.compile(r"vehicle|car|truck|fleet|transport|bike", re.I), "CarOutlined"),
    (re.compile(r"health|medical|clinical|treatment|drug|patient", re.I), "MedicineBoxOutlined"),
]


def _guess_icon_py(text: str, is_module: bool = False) -> str:
    normalized = re.sub(r"[_:\-]", " ", text.lower())
    for pattern, icon in _ICON_KEYWORD_MAP:
        if pattern.search(normalized):
            return icon
    return "FolderOutlined" if is_module else "TableOutlined"


def _update_nav_config(
    modules: list[str],
    module_model_names: dict[str, list[str]],
    frontend_src: Path,
) -> None:
    """Upsert entries in navigation.config.json — preserves manual edits."""
    nav_file = frontend_src / "navigation.config.json"

    # Load existing config (developer may have edited icons/sequences manually)
    existing: list[dict] = []
    if nav_file.exists():
        try:
            existing = json.loads(nav_file.read_text())
        except Exception:
            existing = []

    existing_by_key: dict[str, dict] = {e["key"]: e for e in existing if "key" in e}

    new_entries: list[dict] = []

    # ── Dashboard ─────────────────────────────────────────────────────────
    if "dashboard" not in existing_by_key:
        new_entries.append({
            "key": "dashboard",
            "label": "Dashboard",
            "icon": "DashboardOutlined",
            "sequence": 0,
            "type": "module",
        })

    # ── App modules ───────────────────────────────────────────────────────
    for mod_seq, module_name in enumerate(modules, start=1):
        module_key = f"module:{module_name}"
        module_label = module_name.replace("_", " ").title()
        if module_key not in existing_by_key:
            new_entries.append({
                "key": module_key,
                "label": module_label,
                "icon": _guess_icon_py(module_label, is_module=True),
                "sequence": mod_seq * 10,
                "type": "module",
            })
        for model_seq, model_name in enumerate(module_model_names.get(module_name, []), start=1):
            try:
                import importlib as _il
                from sqlmodel import SQLModel as _SM
                model_cls = next(
                    (c for c in _iter_subclasses(_SM)
                     if c.__name__ == model_name
                     and getattr(c, "__module__", "") == f"app.modules.{module_name}.models"),
                    None,
                )
                resource_key = getattr(model_cls, "__tablename__", model_name.lower()) if model_cls else model_name.lower()
            except Exception:
                resource_key = re.sub(r"(?<=[a-z])(?=[A-Z])", "_", model_name).lower()

            if resource_key not in existing_by_key:
                model_label = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", model_name)
                new_entries.append({
                    "key": resource_key,
                    "label": model_label,
                    "icon": _guess_icon_py(model_label, is_module=False),
                    "sequence": mod_seq * 10 + model_seq,
                    "type": "model",
                })

    # ── Access Control (auth) ─────────────────────────────────────────────
    if "module:access_control" not in existing_by_key:
        new_entries.append({
            "key": "module:access_control",
            "label": "Access Control",
            "icon": "LockOutlined",
            "sequence": 900,
            "type": "module",
        })
    for auth_key, auth_label, auth_icon in [
        ("user", "User", "UserOutlined"),
        ("role", "Role", "LockOutlined"),
        ("tenant", "Tenant", "BankOutlined"),
    ]:
        if auth_key not in existing_by_key:
            new_entries.append({
                "key": auth_key,
                "label": auth_label,
                "icon": auth_icon,
                "sequence": 901 + ["user", "role", "tenant"].index(auth_key),
                "type": "model",
            })

    if not new_entries:
        return

    # Merge: preserve existing, append new
    merged = list(existing) + new_entries
    nav_file.write_text(json.dumps(merged, indent=2))
    print(f"  📐 navigation.config.json updated (+{len(new_entries)} entries)")


def _sync_extension_schemas(frontend_src: Path) -> None:
    """Copy installed extension schema files into the host app's frontend/src/pages/.

    For each installed extension that declares a ``frontend_pages_dir``:
    - Copies ``{extension}/frontend/pages/{module}/`` into
      ``frontend_src/pages/{module}/`` (existing files are overwritten so
      the extension stays in sync with the installed version).
    - Writes ``{module}Schema.manual.ts`` stubs only if they don't exist yet
      (preserving any developer customisations).
    - Updates ``allModels.gen.ts`` and ``navigation.config.json`` to include
      the extension's modules.
    """
    from veloiq_framework.extensions import discover_extensions
    from veloiq_framework.extension_registry import read_enabled_extensions
    import shutil

    # Only sync schemas for extensions this app has explicitly enabled
    # (veloiq.toml / VELOIQ_EXTENSIONS) — mirrors the startup opt-in so generate
    # and runtime never diverge.
    enabled = read_enabled_extensions(frontend_src)
    extensions = discover_extensions(enabled)

    # Built-in "Help Content" Configurations menu entry — not a real
    # installed extension, just fed through the same user_menu_items
    # aggregation every other extension's Configurations entry uses.
    from veloiq_framework.help.menu import get_help_menu_manifest
    # Built-in System Configuration page (General Configuration submenu),
    # delivered the same way.
    from veloiq_framework.system_config.menu import get_system_config_menu_manifest
    from veloiq_framework.shared_connection_registry.menu import get_connection_registry_menu_manifest
    # Built-in Portals configuration page (General Configuration submenu) and
    # its "Open portal" Show header button, delivered the same way.
    from veloiq_framework.portals.menu import get_portals_menu_manifest
    # Built-in Personalization Console page (every signed-in user), delivered the same way.
    from veloiq_framework.personalization_console.menu import get_personalization_console_menu_manifest
    extensions = extensions + [
        get_help_menu_manifest(),
        get_system_config_menu_manifest(),
        get_connection_registry_menu_manifest(),
        get_portals_menu_manifest(),
        get_personalization_console_menu_manifest(),
    ]

    pages_dir = frontend_src / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    # Deliver page components, routes, and user-menu items (independent of schemas).
    # Always run — even with zero extensions installed — so extensions.gen.tsx
    # keeps exporting everything the host App.tsx statically imports, and the
    # App.tsx wiring check (_ensure_app_tsx_header_button_wiring) still runs.
    _sync_extension_frontend(extensions, frontend_src)

    if not extensions:
        return

    ext_modules: list[str] = []          # module names added from extensions
    ext_module_label_map: dict[str, str] = {}  # module_name → extension name label

    for ext in extensions:
        src_pages = ext.resolved_frontend_pages_dir()
        if not src_pages or not src_pages.exists():
            continue

        print(f"\n🔌 Syncing extension '{ext.name}' schemas…")

        for mod_dir in sorted(src_pages.iterdir()):
            if not mod_dir.is_dir() or mod_dir.name.startswith("_"):
                continue
            module_name = mod_dir.name
            dest_dir = pages_dir / module_name
            dest_dir.mkdir(parents=True, exist_ok=True)

            # Copy the generated schema (always overwrite — the extension owns it).
            gen_file = mod_dir / f"{module_name}Schema.gen.ts"
            if gen_file.exists():
                shutil.copy2(gen_file, dest_dir / gen_file.name)
                print(f"  ✅ {module_name}/{gen_file.name}")

            # Write manual stub only if missing (developer may have customised it).
            _write_manual_schema_if_missing(module_name, dest_dir)

            # The extension's own overrides (its {module}Schema.manual.ts) reach the
            # host as {module}Schema.extensionOverrides.ts (always overwritten); the
            # merged schema applies them first, then the host's manual file on top.
            extension_overrides_file = mod_dir / f"{module_name}Schema.manual.ts"
            if extension_overrides_file.exists():
                shutil.copy2(extension_overrides_file,
                             dest_dir / f"{module_name}Schema.{EXTENSION_OVERRIDES_FILE_SUFFIX}.ts")
                print(f"  ✅ {module_name}/{module_name}Schema.{EXTENSION_OVERRIDES_FILE_SUFFIX}.ts")
            # The merged schema is always written here, with the shared merge (never the extension's copy).
            if (dest_dir / f"{module_name}Schema.gen.ts").exists():
                _write_merged_schema(module_name, dest_dir, with_extension_overrides=extension_overrides_file.exists())

            # Copy per-model custom_*.tsx overrides (e.g. Benefit/custom_show.tsx) —
            # always overwrite, extension owns these. The later "scan app module
            # pages for custom_*.tsx overrides" pass in _sync_extension_frontend
            # only sees files that physically exist under the host's pages_dir,
            # so these must land here or the override is silently never wired up.
            for model_dir in sorted(mod_dir.iterdir()):
                if not model_dir.is_dir() or model_dir.name.startswith("_"):
                    continue
                dest_model_dir = dest_dir / model_dir.name
                for src_file in sorted(model_dir.glob("custom_*.tsx")):
                    dest_model_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_file, dest_model_dir / src_file.name)
                    print(f"  ✅ {module_name}/{model_dir.name}/{src_file.name}")

            ext_modules.append(module_name)
            ext_module_label_map[module_name] = ext.name

    if not ext_modules:
        return

    # Rebuild allModels.gen.ts including extension modules.
    all_modules: list[str] = []
    seen: set[str] = set()
    for d in sorted(pages_dir.iterdir()):
        if d.is_dir() and not d.name.startswith("_"):
            gen_file = d / f"{d.name}Schema.gen.ts"
            if gen_file.exists() and d.name not in seen:
                all_modules.append(d.name)
                seen.add(d.name)

    _write_all_models(all_modules, frontend_src)

    # Parse (name, resource, label) triples from each extension gen schema file
    # so nav config entries use the correct resource key (e.g. "cw_nlchat", not
    # "nlchat"), bypassing the app.modules.* SQLModel lookup in _update_nav_config.
    import re as _re
    import json as _json

    nav_file = frontend_src / "navigation.config.json"
    existing_nav: list[dict] = []
    if nav_file.exists():
        try:
            existing_nav = _json.loads(nav_file.read_text())
        except Exception:
            existing_nav = []
    existing_keys: set[str] = {e.get("key", "") for e in existing_nav if "key" in e}

    # Parse {name, resource} pairs per module from the gen schema files.
    # Modules with NO models (e.g. bundle-only modules whose UI is delivered as a
    # pre-built JS bundle and reached from the user menu) are intentionally NOT
    # added to the left navigation — they have no schema-driven list resource.
    module_models: dict[str, list[tuple[str, str]]] = {}
    for module_name in ext_modules:
        gen_file = pages_dir / module_name / f"{module_name}Schema.gen.ts"
        if not gen_file.exists():
            module_models[module_name] = []
            continue
        content = gen_file.read_text(encoding="utf-8")
        # Extract {name: "...", resource: "..."} pairs from ModelDef objects,
        # in document order.
        pairs = _re.findall(
            r'name:\s*["\']([A-Za-z][A-Za-z0-9_]*)["\']\s*,\s*'
            r'(?:label:\s*["\'][^"\']*["\']\s*,\s*)?'
            r'resource:\s*["\']([^"\']+)["\']',
            content,
        )
        module_models[module_name] = pairs

    new_nav_entries: list[dict] = []
    for mod_seq, module_name in enumerate(ext_modules, start=500):
        models = module_models.get(module_name, [])
        if not models:
            continue  # bundle-only module — never appears in the left nav

        module_key = f"module:{module_name}"
        if module_key not in existing_keys:
            module_label = module_name.replace("_", " ").title()
            new_nav_entries.append({
                "key": module_key,
                "label": module_label,
                "icon": _guess_icon_py(module_label, is_module=True),
                "sequence": mod_seq * 10,
                "type": "module",
            })

        for model_seq, (model_name, resource_key) in enumerate(models, start=1):
            if resource_key not in existing_keys:
                model_label = _re.sub(r"(?<=[a-z])(?=[A-Z])", " ", model_name)
                new_nav_entries.append({
                    "key": resource_key,
                    "label": model_label,
                    "icon": _guess_icon_py(model_label, is_module=False),
                    "sequence": mod_seq * 10 + model_seq,
                    "type": "model",
                })

    if new_nav_entries:
        merged = list(existing_nav) + new_nav_entries
        nav_file.write_text(_json.dumps(merged, indent=2))
        print(f"  📐 navigation.config.json updated (+{len(new_nav_entries)} extension entries)")

    print(f"\n  🔌 {len(ext_modules)} extension module(s) synced.")


def _sync_extension_frontend(extensions: list, frontend_src: Path) -> None:
    """Deliver extension page components, routes, and user-menu items to the host app.

    For each installed extension:
    - Copies ``.tsx`` files from its ``frontend_components_dir`` into the host
      app's ``frontend/src/pages/{name}/`` (always overwritten — extension-owned).
    - Collects its declared ``routes`` and ``user_menu_items``.

    Then writes a single ``frontend/src/extensions.gen.tsx`` exporting:
    - ``extensionRoutes``         — ``[{ path, element }]`` ready to mount.
    - ``extensionUserMenuItems``  — ``[{ key, label, icon, onClick }]`` for LayoutWrapper.

    The file is always (re)written — even with no contributions — so the host
    app's static import never breaks.
    """
    import shutil

    pages_dir = frontend_src / "pages"

    # (import_name, import_path, export) tuples for the generated imports.
    imports: list[tuple[str, str, str]] = []
    route_entries: list[tuple[str, str, str | None]] = []   # (path, import_name, module)
    show_override_entries: list[tuple[str, str]] = []  # (resource, import_name)
    edit_override_entries: list[tuple[str, str]] = []  # (resource, import_name)
    create_override_entries: list[tuple[str, str]] = []  # (resource, import_name)
    list_override_entries: list[tuple[str, str]] = []  # (resource, import_name)
    menu_entries: list[dict] = []
    icon_names: set[str] = set()
    global_component_entries: list[tuple[str, str, str, str]] = []  # (import_name, export_name, import_path, export)
    list_header_button_export_names: list[str] = []
    show_header_button_export_names: list[str] = []
    dashboard_tab_header_export_names: list[str] = []
    global_header_export_names: list[str] = []
    # export_name -> optional help_text, for the Help drawer to append under a
    # page's own curated content (see global_components' optional "help_text" key).
    global_component_help_text: dict[str, str] = {}

    for ext in extensions:
        comp_dir = ext.resolved_frontend_components_dir()
        # Copy component files into the host pages dir (namespaced by extension).
        if comp_dir and comp_dir.exists():
            dest = pages_dir / ext.name
            dest.mkdir(parents=True, exist_ok=True)
            for src_file in sorted(comp_dir.rglob("*.tsx")):
                rel = src_file.relative_to(comp_dir)
                target = dest / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, target)
                print(f"  ✅ {ext.name}/{rel} (component)")

        # Routes → imports + route entries.
        for route in (getattr(ext, "routes", None) or []):
            path = route.get("path")
            component = route.get("component")
            source = route.get("source", "")
            export = route.get("export", "default")
            if not path or not component or not source:
                continue
            # Strip a trailing .tsx/.ts for the import specifier.
            mod_rel = source[:-4] if source.endswith(".tsx") else (
                source[:-3] if source.endswith(".ts") else source
            )
            import_path = f"./pages/{ext.name}/{mod_rel}"
            import_name = f"{ext.name}_{component}"
            imports.append((import_name, import_path, export))
            route_entries.append((path, import_name, route.get("module")))

        # Page overrides (show / edit / create / list) → imports + resource→component entries.
        _EXT_OVERRIDE_MAP = {
            "show":   show_override_entries,
            "edit":   edit_override_entries,
            "create": create_override_entries,
            "list":   list_override_entries,
        }
        for override_attr, entries_list in _EXT_OVERRIDE_MAP.items():
            for override in (getattr(ext, f"{override_attr}_overrides", None) or []):
                resource = override.get("resource")
                component = override.get("component")
                source = override.get("source", "")
                export = override.get("export", "default")
                if not resource or not component or not source:
                    continue
                mod_rel = source[:-4] if source.endswith(".tsx") else (
                    source[:-3] if source.endswith(".ts") else source
                )
                import_path = f"./pages/{ext.name}/{mod_rel}"
                import_name = f"{ext.name}_{component}"
                imports.append((import_name, import_path, export))
                entries_list.append((resource, import_name))

        # Global components — rendered by the host App.tsx outside route hierarchy.
        for gc in (getattr(ext, "global_components", None) or []):
            component = gc.get("component")
            source = gc.get("source", "")
            export = gc.get("export", "default")
            export_name = gc.get("export_name")
            if not component or not source or not export_name:
                continue
            mod_rel = source[:-4] if source.endswith(".tsx") else (
                source[:-3] if source.endswith(".ts") else source
            )
            import_path = f"./pages/{ext.name}/{mod_rel}"
            import_name = f"{ext.name}_{component}"
            imports.append((import_name, import_path, export))
            global_component_entries.append((import_name, export_name, import_path, export))
            if gc.get("help_text"):
                global_component_help_text[export_name] = gc["help_text"]

        # List/Show header-button components — each entry must reference an
        # export_name already declared in this same extension's global_components
        # (silently skipped otherwise, so a typo can't emit a reference to an
        # undefined TS identifier).
        _declared_export_names = {gc.get("export_name") for gc in (getattr(ext, "global_components", None) or [])}
        for export_name in (getattr(ext, "list_header_button_components", None) or []):
            if export_name in _declared_export_names:
                list_header_button_export_names.append(export_name)
        for export_name in (getattr(ext, "show_header_button_components", None) or []):
            if export_name in _declared_export_names:
                show_header_button_export_names.append(export_name)
        for export_name in (getattr(ext, "dashboard_tab_header_components", None) or []):
            if export_name in _declared_export_names:
                dashboard_tab_header_export_names.append(export_name)
        for export_name in (getattr(ext, "global_header_components", None) or []):
            if export_name in _declared_export_names:
                global_header_export_names.append(export_name)

        # User-menu items.
        for item in (getattr(ext, "user_menu_items", None) or []):
            if not item.get("key") or not item.get("route"):
                continue
            icon = item.get("icon")
            if icon:
                icon_names.add(icon)
            # Grouped items are nested under a single "Configurations" submenu
            # whose parent uses the SettingOutlined icon.
            if item.get("group"):
                icon_names.add("SettingOutlined")
            menu_entries.append(item)

    # ── Scan app module pages for custom_*.tsx overrides ────────────────────
    # Each subdirectory under pages/<module>/<ModelName>/custom_<type>.tsx is
    # registered as a page override keyed by the model's API resource.
    _PAGE_TYPES = ["show", "edit", "create", "list"]
    _OVERRIDE_MAP = {
        "show":   show_override_entries,
        "edit":   edit_override_entries,
        "create": create_override_entries,
        "list":   list_override_entries,
    }
    if pages_dir.exists():
        for mod_dir in sorted(pages_dir.iterdir()):
            if not mod_dir.is_dir() or mod_dir.name.startswith(".") or mod_dir.name.startswith("iqvigilant"):
                continue
            for model_dir in sorted(mod_dir.iterdir()):
                if not model_dir.is_dir():
                    continue
                model_name = model_dir.name
                # Resolve the resource key once per model directory.
                module_gen_file = pages_dir / mod_dir.name / f"{mod_dir.name}Schema.gen.ts"
                resource_key = ""
                if module_gen_file.exists():
                    content = module_gen_file.read_text()
                    m = re.search(rf'name:\s*"{model_name}"[^}}]*resource:\s*"([^"]+)"', content)
                    if m:
                        resource_key = m.group(1)
                if not resource_key:
                    continue
                for page_type in _PAGE_TYPES:
                    custom_file = model_dir / f"custom_{page_type}.tsx"
                    if not custom_file.exists():
                        continue
                    import_path = f"./pages/{mod_dir.name}/{model_name}/custom_{page_type}"
                    import_name = f"{mod_dir.name}_{model_name}_custom_{page_type}"
                    imports.append((import_name, import_path, "default"))
                    _OVERRIDE_MAP[page_type].append((resource_key, import_name))
                    print(f"  📄 Custom {page_type} override: {resource_key} → {import_name}")

    # ── Emit extensions.gen.tsx ───────────────────────────────────────────────
    lines: list[str] = [
        "// AUTO-GENERATED — do not edit. Run `veloiq generate` to update.",
        "// Extension-contributed routes and user-menu items.",
        'import { createElement } from "react";',
    ]
    if icon_names:
        icon_import = ", ".join(sorted(icon_names))
        lines.append(f'import {{ {icon_import} }} from "@ant-design/icons";')
    seen_imports: set[str] = set()
    for import_name, import_path, export in imports:
        if import_name in seen_imports:
            continue
        seen_imports.add(import_name)
        if export == "default":
            lines.append(f'import {import_name} from "{import_path}";')
        else:
            lines.append(f'import {{ {export} as {import_name} }} from "{import_path}";')

    lines += [
        "",
        "export interface ExtensionRoute { path: string; element: React.ReactNode; module?: string; }",
        "export const extensionRoutes: ExtensionRoute[] = [",
    ]
    for path, import_name, mod in route_entries:
        mod_part = f', module: "{mod}"' if mod else ""
        lines.append(f'  {{ path: "{path}", element: createElement({import_name}){mod_part} }},')
    lines += [
        "];",
        "",
        ("export interface ExtensionUserMenuItem { key: string; label: string; "
         "icon?: React.ReactNode; onClick?: () => void; type?: \"group\"; "
         "children?: ExtensionUserMenuItem[]; module?: string; roles?: string[]; }"),
        "export const extensionUserMenuItems: ExtensionUserMenuItem[] = [",
    ]

    def _menu_leaf_ts(menu_item: dict) -> str:
        key = menu_item["key"]
        label = menu_item["label"].replace('"', '\\"')
        route = menu_item["route"]
        icon = menu_item.get("icon")
        mod = menu_item.get("module")
        roles = menu_item.get("roles")
        icon_expr = f"createElement({icon})" if icon else "undefined"
        mod_expr = f', module: "{mod}"' if mod else ""
        roles_expr = (
            ", roles: [" + ", ".join(f'"{r}"' for r in roles) + "]" if roles else ""
        )
        return (
            f'{{ key: "{key}", label: "{label}", icon: {icon_expr}, '
            f'onClick: () => {{ window.location.assign("{route}"); }}{mod_expr}{roles_expr} }}'
        )

    ungrouped_items = [it for it in menu_entries if not it.get("group")]
    grouped_items = [it for it in menu_entries if it.get("group")]

    # Items without a group stay at the top level of the user dropdown.
    for item in ungrouped_items:
        lines.append(f'  {_menu_leaf_ts(item)},')

    # Grouped items are bucketed (preserving first-seen order) into Ant
    # ``type: "group"`` sections nested inside a single "Configurations" submenu.
    if grouped_items:
        group_order: list[str] = []
        groups: dict[str, list[dict]] = {}
        for it in grouped_items:
            grp = it["group"]
            if grp not in groups:
                groups[grp] = []
                group_order.append(grp)
            groups[grp].append(it)

        lines.append(
            '  { key: "configurations", label: "Configurations", '
            'icon: createElement(SettingOutlined), children: ['
        )
        for grp in group_order:
            grp_label = grp.replace('"', '\\"')
            grp_slug = re.sub(r'[^a-z0-9]+', '-', grp.lower()).strip('-')
            lines.append(
                f'    {{ key: "cfg-group-{grp_slug}", type: "group", '
                f'label: "{grp_label}", children: ['
            )
            for item in groups[grp]:
                lines.append(f'      {_menu_leaf_ts(item)},')
            lines.append('    ] },')
        lines.append('  ] },')

    lines += ["];", ""]

    # Per-resource page overrides → maps consumed by the host App.tsx.
    _OVERRIDE_DECLARATIONS = [
        ("show",   show_override_entries,   "DynamicShow",   "/{resource}/show/:id"),
        ("edit",   edit_override_entries,   "DynamicEdit",   "/{resource}/edit/:id"),
        ("create", create_override_entries, "DynamicCreate", "/{resource}/create"),
        ("list",   list_override_entries,   "DynamicList",   "/{resource}"),
    ]
    for page_type, entries, dynamic_name, route_path in _OVERRIDE_DECLARATIONS:
        cap = page_type.capitalize()
        lines += [
            f"// Resource → custom {cap} component. The host App.tsx renders the mapped",
            f"// component at {route_path} instead of the default {dynamic_name}.",
            f"export const extension{cap}Components: Record<string, React.ComponentType<any>> = {{",
        ]
        for resource, import_name in entries:
            lines.append(f'  "{resource}": {import_name},')
        lines += ["};", ""]

    # ── Global components (e.g. sticky banners) ────────────────────────────
    # These two are well-known conventions (see extension.py's global_components
    # docstring) that the host App.tsx statically imports regardless of whether
    # any extension providing them is installed — so they must always be
    # exported, defaulting to null when no extension declares that export_name.
    _WELL_KNOWN_GLOBAL_COMPONENTS = {
        "exceptionAlertBannerComponent": "React.ComponentType<{ resource: string }> | null",
        "exceptionAlertListWrapperComponent": (
            "React.ComponentType<{ resource: string; children: React.ReactNode }> | null"
        ),
    }
    global_by_export_name = {
        export_name: import_name
        for import_name, export_name, _import_path, _export in global_component_entries
    }
    lines.append("// Global components rendered by the host App.tsx outside the route hierarchy.")
    lines.append("// Each export is a React component (or null if no extension provides one).")
    for export_name, ts_type in _WELL_KNOWN_GLOBAL_COMPONENTS.items():
        value = global_by_export_name.get(export_name, "null")
        lines.append(f"export const {export_name}: {ts_type} = {value};")
    for export_name, import_name in global_by_export_name.items():
        if export_name in _WELL_KNOWN_GLOBAL_COMPONENTS:
            continue
        lines.append(f"export const {export_name}: React.ComponentType | null = {import_name};")
    lines.append("")

    # ── Global list/show header-button components ──────────────────────────
    # Any extension can register components here (via list_header_button_components
    # / show_header_button_components, each an export_name from global_components)
    # to have them rendered as extra header buttons on EVERY resource's default
    # DynamicList/DynamicShow page — no per-resource wiring needed. The host
    # App.tsx consumes these two arrays inside its VELOIQ:GLOBAL_LIST_HEADER_BUTTONS
    # / VELOIQ:GLOBAL_SHOW_HEADER_BUTTONS marker blocks (see _ensure_app_tsx_header_button_wiring).
    lines.append(
        "// Components rendered as extra header buttons on every resource's default "
        "DynamicList page (see list_header_button_components in extension manifests)."
    )
    lines.append(
        "export const globalListHeaderButtonComponents: "
        "React.ComponentType<{ resource: string; model: any; allModels: any[] }>[] = ["
        + ", ".join(list_header_button_export_names) + "];"
    )
    lines.append(
        "// Components rendered as extra header buttons on every resource's default "
        "DynamicShow page (see show_header_button_components in extension manifests)."
    )
    lines.append(
        "export const globalShowHeaderButtonComponents: "
        "React.ComponentType<{ resource: string; model: any; record: any; allModels: any[] }>[] = ["
        + ", ".join(show_header_button_export_names) + "];"
    )
    # Parallel, same-order help_text arrays — consumed by the Help drawer
    # (LayoutWrapper's helpButtonTexts prop) to append extension-authored
    # blurbs under a page's own curated content. json.dumps handles quoting/
    # escaping and emits `null` for entries with no help_text declared.
    # (Local import: a later `import json` further down in this same function
    # makes the name local to the whole function scope, so the module-level
    # import isn't visible here without this.)
    import json
    list_header_button_help = [global_component_help_text.get(n) for n in list_header_button_export_names]
    show_header_button_help = [global_component_help_text.get(n) for n in show_header_button_export_names]
    lines.append(
        "// Optional help text for each entry in globalListHeaderButtonComponents, same order."
    )
    lines.append(
        f"export const globalListHeaderButtonHelp: (string | null)[] = {json.dumps(list_header_button_help)};"
    )
    lines.append(
        "// Optional help text for each entry in globalShowHeaderButtonComponents, same order."
    )
    lines.append(
        f"export const globalShowHeaderButtonHelp: (string | null)[] = {json.dumps(show_header_button_help)};"
    )
    lines.append(
        "// Component rendered once per Dashboard tab, in that tab's label area "
        "(see dashboard_tab_header_components in extension manifests)."
    )
    lines.append(
        "export const globalDashboardTabHeaderComponents: "
        "React.ComponentType<{ tab: any; allModels: any[] }>[] = ["
        + ", ".join(dashboard_tab_header_export_names) + "];"
    )
    lines.append(
        "// Components rendered as a persistent icon button in the app's global "
        "header, next to Global Search (see global_header_components in extension "
        "manifests). Rendered on every page, not scoped to a resource — each "
        "receives no props."
    )
    lines.append(
        "export const globalHeaderComponents: React.ComponentType<{}>[] = ["
        + ", ".join(global_header_export_names) + "];"
    )
    lines.append("")

    # ── Alert-aware resources set ──────────────────────────────────────────
    # Read (or create) the host app's alert-aware-resources.json config file.
    alert_aware_json = frontend_src / "alert-aware-resources.json"
    alert_aware_resources: list[str] = []
    if not alert_aware_json.exists():
        alert_aware_json.write_text(
            "// Resources whose List pages display related Exception Alerts.\n"
            "// Add resource names here (e.g. \"proveedor\", \"contrato\").\n"
            "// See: IQVigilant Exception Alert Reporting.\n"
            "[]\n"
        )
    try:
        import json
        alert_aware_resources = json.loads(alert_aware_json.read_text())
    except Exception:
        pass

    # Export the Set from extensions.gen.tsx so host App.tsx can use it as-is.
    if alert_aware_resources:
        escaped = [f'"{r}"' for r in alert_aware_resources]
        lines.append(
            f"// Resources whose List pages display related Exception Alerts "
            f"(from alert-aware-resources.json)."
        )
        lines.append(
            "export const exceptionAlertAwareResources: Set<string> = "
            f"new Set([{', '.join(escaped)}]);"
        )
    else:
        lines.append(
            "// Resources whose List pages display related Exception Alerts "
            "(from alert-aware-resources.json)."
        )
        lines.append(
            "export const exceptionAlertAwareResources: Set<string> = new Set();"
        )
    lines.append("")

    out_file = frontend_src / "extensions.gen.tsx"
    out_file.write_text("\n".join(lines))
    total_overrides = (
        len(show_override_entries) + len(edit_override_entries)
        + len(create_override_entries) + len(list_override_entries)
    )
    print(
        f"  📦 extensions.gen.tsx updated ({len(route_entries)} route(s), "
        f"{len(menu_entries)} menu item(s), {total_overrides} page override(s))"
    )

    _ensure_app_tsx_header_button_wiring(frontend_src)
    _ensure_app_tsx_non_model_data_resource_wiring(frontend_src)
    _ensure_app_tsx_help_wiring(frontend_src)


# Matches the {authSystemModels.map((model) => ( ... ))} route block verbatim
# (both the scaffold template and every host App.tsx generated from it emit
# this exact literal), used as the insertion anchor for the sibling
# {helpSystemModels.map(...)} block below. Non-greedy so it stops at this
# block's own closing `))}` rather than a later one.
_APP_TSX_AUTH_SYSTEM_MODELS_ROUTE_RE = re.compile(
    r"\{authSystemModels\.map\(\(model\) => \(.*?\)\)\}", re.DOTALL
)


def _ensure_app_tsx_help_wiring(frontend_src: Path) -> None:
    """One-time, idempotent patch so an EXISTING host app's ``App.tsx``
    (scaffolded before the framework added ``helpSystemModels``, see commit
    ``0525e190`` "Add framework-wide contextual Help drawer") gets a real
    route for ``HelpDocument``/``HelpAction`` -- without it, the "Help
    Content" menu item (``help/menu.py``) navigates to ``/veloiq_help_document``,
    which matches no route and renders a blank page in every such host app.

    Follows the same idiom as ``_ensure_app_tsx_header_button_wiring``:
    content-sniff before mutate, `.tsx.bak` backup, never raises -- warns and
    leaves the file untouched if the known anchors can't be found.
    """
    import shutil

    app_tsx = frontend_src / "App.tsx"
    if not app_tsx.exists():
        return
    content = app_tsx.read_text()
    original_content = content

    if "helpSystemModels" in content:
        return  # already wired (scaffolded post-0525e190, or already patched)

    # Step A: add helpSystemModels to the "@juicemantics/veloiq-ui" import.
    import_re = re.compile(r'(import\s*\{[^}]*\})(\s*from\s*"@juicemantics/veloiq-ui";)')
    m = import_re.search(content)
    if not m:
        print("  ⚠️  Could not find the \"@juicemantics/veloiq-ui\" import in App.tsx — "
              "skipping automatic Help Content route wiring. The \"Help Content\" menu "
              "item will not work until helpSystemModels is wired in by hand — see "
              "docs/module-authoring.md.")
        return
    import_block = m.group(1)
    patched_import = import_block[:-1].rstrip().rstrip(",") + ", helpSystemModels }"
    content = content[:m.start(1)] + patched_import + m.group(2) + content[m.end():]

    # Step B: append ...helpSystemModels to `const allModels = [...]`.
    all_models_re = re.compile(r"(const allModels = \[)([^\]]*)(\];)")
    content = all_models_re.sub(
        lambda mm: mm.group(1) + mm.group(2).rstrip() + ", ...helpSystemModels" + mm.group(3),
        content, count=1,
    )

    # Step C: register the "help" resource group, right after the existing
    # authSystemModels one in the `resources` array.
    resources_anchor = re.search(r'\.\.\.generateResources\(authSystemModels,[^)]*\),', content)
    if resources_anchor:
        insertion = (
            resources_anchor.group(0)
            + '\n    ...generateResources(helpSystemModels, "help", { moduleLabel: "Help" }),'
        )
        content = content[:resources_anchor.start()] + insertion + content[resources_anchor.end():]
    else:
        print("  ⚠️  Could not find the authSystemModels resources entry in App.tsx — "
              "helpSystemModels won't appear as a navigable resource group. "
              "See docs/module-authoring.md.")

    # Step D: insert a helpSystemModels route block, mirroring the
    # authSystemModels one exactly (list/create/edit/show via Dynamic* against
    # HelpDocument/HelpAction's real ModelDefs).
    route_anchor = _APP_TSX_AUTH_SYSTEM_MODELS_ROUTE_RE.search(content)
    if not route_anchor:
        print("  ⚠️  Could not find the authSystemModels route block in App.tsx — "
              "skipping automatic Help Content route wiring. The \"Help Content\" menu "
              "item will not work until this route is wired in by hand — see "
              "docs/module-authoring.md.")
    else:
        help_route_block = (
            "\n{helpSystemModels.map((model) => (\n"
            "    <Route key={model.name} path={`/${model.resource || model.name}`}>\n"
            "        <Route index element={\n"
            "            <MultiPaneLayout>\n"
            "                <DynamicList key={model.resource || model.name} model={model} allModels={allModels} />\n"
            "            </MultiPaneLayout>\n"
            "        } />\n"
            "        <Route path=\"create\" element={<DynamicCreate model={model} allModels={allModels} />} />\n"
            "        <Route path=\"edit/:id\" element={<DynamicEdit model={model} allModels={allModels} />} />\n"
            "        <Route path=\"show/:id\" element={\n"
            "            <MultiPaneLayout>\n"
            "                <DynamicShow model={model} allModels={allModels} />\n"
            "            </MultiPaneLayout>\n"
            "        } />\n"
            "    </Route>\n"
            "))}\n"
        )
        insert_at = route_anchor.end()
        content = content[:insert_at] + help_route_block + content[insert_at:]

    if content == original_content:
        return

    bak = app_tsx.with_suffix(".tsx.bak")
    shutil.copy(app_tsx, bak)
    app_tsx.write_text(content)
    print("  🔌 App.tsx updated: wired helpSystemModels into allModels/resources/routes "
          f"so \"Help Content\" resolves to a real page (original backed up → {bak.name})")


_APP_TSX_NON_MODEL_DATA_MARKER = "VELOIQ:NON_MODEL_DATA_RESOURCES:START"
#: The route of the non-model data resources' pages, with the extensions' page overrides.
_APP_TSX_NON_MODEL_DATA_ROUTE = (
    '<Route path="/:nonModelDataResource/*" element={<NonModelDataResourcePages pageOverrides={{ list: extensionListComponents, show: extensionShowComponents, edit: extensionEditComponents, create: extensionCreateComponents }} />} />'
)
#: The same route as written by an earlier version (no page overrides).
_APP_TSX_NON_MODEL_DATA_ROUTE_WITHOUT_OVERRIDES = '<Route path="/:nonModelDataResource/*" element={<NonModelDataResourcePages />} />'
#: The route passing the app's global Show header buttons (App.tsx's ``_globalShowHeaderButtons``).
_APP_TSX_NON_MODEL_DATA_ROUTE_WITH_SHOW_HEADER_BUTTONS = _APP_TSX_NON_MODEL_DATA_ROUTE.replace(
    "} />} />", "} showHeaderButtons={_globalShowHeaderButtons} />} />"
)


def _app_tsx_non_model_data_route_with_show_header_buttons(content: str) -> str:
    """Return *content* whose non-model data route passes the global Show header
    buttons, when App.tsx defines them (the ``VELOIQ:GLOBAL_SHOW_HEADER_BUTTONS`` block)."""
    if "const _globalShowHeaderButtons" not in content:
        return content
    return content.replace(_APP_TSX_NON_MODEL_DATA_ROUTE, _APP_TSX_NON_MODEL_DATA_ROUTE_WITH_SHOW_HEADER_BUTTONS)


#: The marker-delimited block computing the Refine resources with the non-model data resources.
_APP_TSX_NON_MODEL_DATA_HOOK_BLOCK_RE = re.compile(
    r"^[ \t]*// VELOIQ:NON_MODEL_DATA_RESOURCES:START.*?// VELOIQ:NON_MODEL_DATA_RESOURCES:END\n",
    re.DOTALL | re.MULTILINE,
)
#: The ``<Refine resources=...>`` prop, before or after the wiring.
_APP_TSX_REFINE_RESOURCES_PROP_RE = re.compile(r"resources=\{resources(?:IncludingNonModelData)?\}")


def _app_tsx_statement_end(content: str, start: int) -> int:
    """Return the offset just past the line ending the statement that starts at *start*
    (the first ``;`` outside brackets, strings and template literals)."""
    depth = 0
    quote = None
    index = start
    while index < len(content):
        char = content[index]
        if quote:
            if char == "\\":
                index += 1
            elif char == quote:
                quote = None
        elif char in "\"'`":
            quote = char
        elif char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
        elif char == ";" and depth == 0:
            newline = content.find("\n", index)
            return len(content) if newline == -1 else newline + 1
        index += 1
    return -1


def _app_tsx_non_model_data_hook_insertion(content: str) -> tuple[int, str] | None:
    """Return where the ``resourcesIncludingNonModelData`` hook goes, and its indentation.

    It goes in the component that renders ``<Refine resources=...>`` (``App()``
    in the scaffold, another component in hosts that split it out): right after
    that component's own ``const resources = ...;`` when it declares one (e.g. a
    ``useMemo`` over the licensed modules), otherwise at the top of its body
    (``resources`` is then module-level). None when no such component is found.
    """
    prop_match = _APP_TSX_REFINE_RESOURCES_PROP_RE.search(content)
    if not prop_match:
        return None
    component_starts = [
        match for match in re.finditer(r"^(?:export\s+default\s+)?function\s+\w+\s*\([^)]*\)\s*\{\n",
                                       content[:prop_match.start()], re.MULTILINE)
    ]
    if not component_starts:
        return None
    body_start = component_starts[-1].end()
    declarations = list(re.finditer(r"^([ \t]*)const resources\s*=", content[body_start:prop_match.start()], re.MULTILINE))
    if declarations:
        declaration = declarations[-1]
        statement_end = _app_tsx_statement_end(content, body_start + declaration.start())
        if statement_end == -1 or statement_end > prop_match.start():
            return None
        return statement_end, declaration.group(1)
    return body_start, "    "


def _ensure_app_tsx_non_model_data_resource_wiring(frontend_src: Path) -> None:
    """Idempotent patch so an existing host app's ``App.tsx`` serves the
    non-model data resources like models, as the scaffold does:

    * the ``@juicemantics/veloiq-ui`` import gets ``NonModelDataResourcePages``
      and ``useRefineResourcesIncludingNonModelData``;
    * the component rendering ``<Refine>`` computes ``resourcesIncludingNonModelData``
      (marker-delimited block, after its own ``resources``) and passes it to
      ``<Refine resources=...>``;
    * the route ``/:nonModelDataResource/*`` renders their list/create/show/edit
      pages, before the extension routes.

    Once wired (the ``VELOIQ:NON_MODEL_DATA_RESOURCES`` marker is present), only
    brings earlier versions' output up to date: a route without the extensions'
    page overrides, or a hook block placed in a component where ``resources`` is
    not defined. All-or-nothing: when an anchor isn't found (a host restructured
    that part of ``App.tsx``), nothing is changed and a warning names the manual
    steps. The original is backed up to ``App.tsx.bak``.
    """
    import shutil

    app_tsx = frontend_src / "App.tsx"
    if not app_tsx.exists():
        return
    original_content = app_tsx.read_text()
    content = original_content
    hook_block_match = _APP_TSX_NON_MODEL_DATA_HOOK_BLOCK_RE.search(content)
    if hook_block_match:
        # Already wired: update the route, and move the hook block where `resources` is defined.
        content = content.replace(_APP_TSX_NON_MODEL_DATA_ROUTE_WITHOUT_OVERRIDES, _APP_TSX_NON_MODEL_DATA_ROUTE)
        content = _app_tsx_non_model_data_route_with_show_header_buttons(content)
        without_hook_block = content[:hook_block_match.start()] + content[hook_block_match.end():]
        insertion = _app_tsx_non_model_data_hook_insertion(without_hook_block)
        if insertion:
            offset, indent = insertion
            with_navigation_pages = _app_tsx_has_navigation_config(without_hook_block)
            content = (without_hook_block[:offset]
                       + _app_tsx_non_model_data_hook_block(indent, with_navigation_pages)
                       + without_hook_block[offset:])
            if with_navigation_pages:
                content = _ensure_veloiq_ui_named_imports(content, ("useRefineResourcesIncludingNavigationPages",))
        if content != original_content:
            shutil.copy(app_tsx, app_tsx.with_suffix(".tsx.bak"))
            app_tsx.write_text(content)
            print("  🔌 App.tsx updated: brought the non-model data resources' wiring up to date "
                  "(page overrides and Show header buttons on the route; resources hook in the component rendering <Refine>; "
                  "navigation \"page\" entries in the menus)")
        return

    import_match = re.search(r'(import\s*\{)([^}]*)(\}\s*from\s*"@juicemantics/veloiq-ui";)', content)
    resources_match = re.search(r"resources=\{resources\}", content)
    routes_match = re.search(r"^([ \t]*)\{extensionRoutes\.map\(", content, re.MULTILINE)
    if not (import_match and resources_match and routes_match and _app_tsx_non_model_data_hook_insertion(content)):
        print("  ⚠️  Could not wire the non-model data resources into App.tsx automatically "
              "(the veloiq-ui import, the component rendering `resources={resources}` "
              "or `{extensionRoutes.map(` was not found). Add `useRefineResourcesIncludingNonModelData` "
              "and the `/:nonModelDataResource/*` route by hand, as in the scaffold's App.tsx.")
        return

    # Apply from the end of the file backwards, so earlier offsets stay valid.
    indent = routes_match.group(1)
    route_block = (
        f"{indent}{{/* VELOIQ:NON_MODEL_DATA_RESOURCES:ROUTE — list/create/show/edit of non-model data resources */}}\n"
        f"{indent}{_APP_TSX_NON_MODEL_DATA_ROUTE}\n"
    )
    content = content[:routes_match.start()] + route_block + content[routes_match.start():]
    content = re.sub(r"resources=\{resources\}", "resources={resourcesIncludingNonModelData}", content, count=1)
    offset, hook_indent = _app_tsx_non_model_data_hook_insertion(content)
    with_navigation_pages = _app_tsx_has_navigation_config(content)
    content = content[:offset] + _app_tsx_non_model_data_hook_block(hook_indent, with_navigation_pages) + content[offset:]
    imported_names = ("NonModelDataResourcePages", "useRefineResourcesIncludingNonModelData")
    if with_navigation_pages:
        imported_names += ("useRefineResourcesIncludingNavigationPages",)
    content = _ensure_veloiq_ui_named_imports(content, imported_names)
    content = _app_tsx_non_model_data_route_with_show_header_buttons(content)

    bak = app_tsx.with_suffix(".tsx.bak")
    shutil.copy(app_tsx, bak)
    app_tsx.write_text(content)
    print("  🔌 App.tsx updated: non-model data resources get Refine resources and the "
          f"/:nonModelDataResource/* route (original backed up → {bak.name})")


#: The ``navigation.config.json`` import App.tsx files have (the scaffold's), used for the menus' "page" entries.
_APP_TSX_NAVIGATION_CONFIG_IMPORT_RE = re.compile(r'^import\s+navConfigData\s+from\s+"\./navigation\.config\.json";', re.MULTILINE)


def _app_tsx_has_navigation_config(content: str) -> bool:
    """True when App.tsx imports ``navConfigData`` and uses the ``NavConfig`` type (as the scaffold does)."""
    return bool(_APP_TSX_NAVIGATION_CONFIG_IMPORT_RE.search(content)) and bool(re.search(r"\bNavConfig\b", content))


def _app_tsx_non_model_data_hook_block(indent: str, with_navigation_pages: bool = False) -> str:
    """Return the marker-delimited hook block, indented with *indent*.

    :param with_navigation_pages: App.tsx imports ``navConfigData``: its "page"
        entries (non-model and custom pages) are listed in the menus too.
    """
    resources_expression = "useRefineResourcesIncludingNonModelData(resources)"
    if with_navigation_pages:
        resources_expression = f"useRefineResourcesIncludingNavigationPages({resources_expression}, navConfigData as NavConfig)"
    return (
        f"{indent}// {_APP_TSX_NON_MODEL_DATA_MARKER} — regenerated by `veloiq generate`, do not hand-edit\n"
        f"{indent}// Non-model data resources (loaded at runtime) get Refine resources and pages like models,\n"
        f"{indent}// and the navigation config's \"page\" entries are listed in the menus.\n"
        f"{indent}const resourcesIncludingNonModelData = {resources_expression};\n"
        f"{indent}// VELOIQ:NON_MODEL_DATA_RESOURCES:END\n"
    )


def _ensure_veloiq_ui_named_imports(content: str, names: tuple[str, ...]) -> str:
    """Return *content* with *names* in its ``@juicemantics/veloiq-ui`` import (unchanged without one)."""
    import_match = re.search(r'(import\s*\{)([^}]*)(\}\s*from\s*"@juicemantics/veloiq-ui";)', content)
    if not import_match:
        return content
    imported = import_match.group(2)
    missing = [name for name in names if not re.search(rf"\b{name}\b", imported)]
    if not missing:
        return content
    separator = "" if imported.rstrip().endswith(",") else ","
    new_names = imported.rstrip() + separator + "".join(f"\n    {name}," for name in missing) + "\n"
    return content[:import_match.start(2)] + new_names + content[import_match.end(2):]


# Anchors the generate-time App.tsx patch below into the exact literal fallback
# lines the scaffold template ships (see scaffold/frontend/src/App.tsx) --
# tolerant of extra whitespace/props a host may have added, but not of the
# tag being renamed or restructured entirely.
_APP_TSX_LIST_MARKER = "VELOIQ:GLOBAL_LIST_HEADER_BUTTONS:START"
_APP_TSX_SHOW_MARKER = "VELOIQ:GLOBAL_SHOW_HEADER_BUTTONS:START"
_APP_TSX_DYNAMIC_LIST_RE = re.compile(r"<DynamicList\b((?:(?!/>).)*?)/>", re.DOTALL)
_APP_TSX_DYNAMIC_SHOW_RE = re.compile(r"<DynamicShow\b((?:(?!/>).)*?)/>", re.DOTALL)
# Exception Alert's own List-page wrapper (AlertAwareListWrapper) pre-empts the
# default <DynamicList> fallback entirely for any resource in a host's
# alert-aware-resources.json -- which, on a host that uses Exception Alerts
# heavily, can be every resource. Without this, list_header_button_components
# would silently never render for those resources at all.
_APP_TSX_ALERT_WRAPPER_RE = re.compile(
    r"(createElement\(exceptionAlertListWrapperComponent,\s*\{)((?:(?!\}\)).)*?)(\}\))", re.DOTALL
)
_APP_TSX_DASHBOARD_TAB_MARKER = "VELOIQ:GLOBAL_DASHBOARD_TAB_HEADER:START"
_APP_TSX_DASHBOARD_PAGE_RE = re.compile(r"<DashboardPage\b((?:(?!/>).)*?)/>", re.DOTALL)
# Matches the LayoutWrapper's opening tag (non-self-closing — it wraps children),
# so the "/>" tail used by the other _RE constants above doesn't apply here.
_APP_TSX_LAYOUT_WRAPPER_RE = re.compile(r"<LayoutWrapper\b((?:(?!>).)*?)>", re.DOTALL)


def _ensure_app_tsx_header_button_wiring(frontend_src: Path) -> None:
    """One-time, idempotent patch so an EXISTING host app's own ``App.tsx``
    (scaffolded before this framework version, and possibly hand-customized
    since) picks up ``globalListHeaderButtonComponents`` /
    ``globalShowHeaderButtonComponents`` -- the same wiring a brand-new
    ``veloiq new`` app gets from the scaffold template directly.

    Detects readiness via the ``VELOIQ:GLOBAL_LIST_HEADER_BUTTONS`` /
    ``VELOIQ:GLOBAL_SHOW_HEADER_BUTTONS`` marker comments (same
    content-sniff-before-mutate idiom the `migrate` command's existing steps
    use — there is no scaffold-version stamp to key off). Safe to run on every
    `generate`: a no-op once the markers are present. Never raises -- prints a
    warning and leaves the file untouched if the known anchor lines
    (the literal ``<DynamicList .../>`` / ``<DynamicShow .../>`` fallback
    tags) can't be found, e.g. because a host already restructured that part
    of ``App.tsx`` beyond recognition; the host then needs the one-time
    manual wiring documented in ``docs/module-authoring.md``.
    """
    import shutil

    app_tsx = frontend_src / "App.tsx"
    if not app_tsx.exists():
        return
    content = app_tsx.read_text()
    original_content = content

    # Step A: wire extraHeaderButtons into Exception Alert's own List-page
    # wrapper (AlertAwareListWrapper), which pre-empts the default <DynamicList>
    # fallback entirely for any resource in alert-aware-resources.json -- on a
    # host that uses Exception Alerts heavily this can be EVERY resource, so
    # this must be able to run even on a host that already has the markers
    # from an older version of this function (hence: NOT gated behind the
    # marker check below, and independently idempotent via its own
    # "already has extraHeaderButtons" check).
    def _add_alert_wrapper_prop(match: re.Match) -> str:
        inner = match.group(2)
        if "extraHeaderButtons" in inner:
            return match.group(0)  # already customized — don't clobber
        return (
            match.group(1) + inner.rstrip().rstrip(",")
            + ", extraHeaderButtons: _globalListHeaderButtons(resource, model, allModels) "
            + match.group(3)
        )
    content = _APP_TSX_ALERT_WRAPPER_RE.sub(_add_alert_wrapper_prop, content, count=1)

    # Step B: the main marker-gated wiring (import extension, helper functions,
    # default DynamicList/DynamicShow fallback props) -- skip entirely once
    # both markers are present, since that part is fully idempotent already.
    if _APP_TSX_LIST_MARKER not in content or _APP_TSX_SHOW_MARKER not in content:
        # B1) Extend the "./extensions.gen" import with the two new arrays.
        import_re = re.compile(r'(import\s*\{[^}]*\})(\s*from\s*"\./extensions\.gen";)')
        m = import_re.search(content)
        if not m:
            print("  ⚠️  Could not find the \"./extensions.gen\" import in App.tsx — "
                  "skipping automatic global-list/show-header-button wiring. "
                  "See docs/module-authoring.md for the one-time manual steps.")
        else:
            new_names = [n for n in ("globalListHeaderButtonComponents", "globalShowHeaderButtonComponents") if n not in content]
            if new_names:
                import_block = m.group(1)
                # Insert before the closing "}" of the import's named-import list.
                patched_import = import_block[:-1].rstrip() + ", " + ", ".join(new_names) + " }"
                content = content[:m.start(1)] + patched_import + m.group(2) + content[m.end():]

            # B2) Insert the marker-delimited helper functions once, right
            #     before the first render helper (`const _renderList`).
            if _APP_TSX_LIST_MARKER not in content:
                helper_block = (
                    f"// {_APP_TSX_LIST_MARKER} — regenerated by `veloiq generate`, do not hand-edit\n"
                    "const _globalListHeaderButtons = (resource: string, model: any, allModels: any[]) => (\n"
                    "    <>{globalListHeaderButtonComponents.map((C, i) => createElement(C, { key: i, resource, model, allModels }))}</>\n"
                    ");\n"
                    f"// VELOIQ:GLOBAL_LIST_HEADER_BUTTONS:END\n"
                    f"// {_APP_TSX_SHOW_MARKER} — regenerated by `veloiq generate`, do not hand-edit\n"
                    "const _globalShowHeaderButtons = (resource: string, model: any, allModels: any[]) => (record: any) => (\n"
                    "    <>{globalShowHeaderButtonComponents.map((C, i) => createElement(C, { key: i, resource, model, record, allModels }))}</>\n"
                    ");\n"
                    "// VELOIQ:GLOBAL_SHOW_HEADER_BUTTONS:END\n\n"
                )
                anchor = re.search(r"const _renderList\b", content)
                if not anchor:
                    print("  ⚠️  Could not find `_renderList` in App.tsx — skipping automatic "
                          "global-list/show-header-button wiring. See docs/module-authoring.md "
                          "for the one-time manual steps.")
                else:
                    content = content[:anchor.start()] + helper_block + content[anchor.start():]

            # B3) Wire extraHeaderButtons into the default DynamicList/DynamicShow
            #     fallback tags, only where not already present.
            def _add_prop(match: re.Match, prop: str) -> str:
                inner = match.group(1)
                if prop.split("=")[0] in inner:
                    return match.group(0)  # host already customized this prop — don't clobber
                return match.group(0)[:-2] + f" {prop} />"

            content = _APP_TSX_DYNAMIC_LIST_RE.sub(
                lambda m: _add_prop(m, "extraHeaderButtons={_globalListHeaderButtons(resource, model, allModels)}"),
                content, count=1,
            )
            content = _APP_TSX_DYNAMIC_SHOW_RE.sub(
                lambda m: _add_prop(m, "extraHeaderButtons={_globalShowHeaderButtons(resource, model, allModels)}"),
                content, count=2,  # _renderShow's fallback + PrimaryShowRenderer's fallback
            )

    # Step C: Dashboard cell/tab suggestion wiring (Stage 4) -- a separate,
    # newer capability that must also reach hosts already fully wired for the
    # List/Show marker blocks above, so it runs unconditionally, independently
    # guarded by its own "already present" checks, same idiom as Step A.
    # Depends on _globalListHeaderButtons existing (either already present, or
    # just added by Step B above) -- if it's still missing (Step B's own
    # anchor wasn't found), the cellExtraActions half is silently skipped.
    if "globalDashboardTabHeaderComponents" not in content:
        import_re2 = re.compile(r'(import\s*\{[^}]*\})(\s*from\s*"\./extensions\.gen";)')
        m2 = import_re2.search(content)
        if m2:
            import_block = m2.group(1)
            patched_import = import_block[:-1].rstrip() + ", globalDashboardTabHeaderComponents }"
            content = content[:m2.start(1)] + patched_import + m2.group(2) + content[m2.end():]

    if _APP_TSX_DASHBOARD_TAB_MARKER not in content:
        dashboard_helper_block = (
            f"// {_APP_TSX_DASHBOARD_TAB_MARKER} — regenerated by `veloiq generate`, do not hand-edit\n"
            "const _globalDashboardTabHeaderActions = (tab: any, allModels: any[]) => (\n"
            "    <>{globalDashboardTabHeaderComponents.map((C, i) => createElement(C, { key: i, tab, allModels }))}</>\n"
            ");\n"
            "// VELOIQ:GLOBAL_DASHBOARD_TAB_HEADER:END\n\n"
        )
        anchor2 = re.search(r"const _renderList\b", content)
        if anchor2:
            content = content[:anchor2.start()] + dashboard_helper_block + content[anchor2.start():]

    def _add_dashboard_page_props(match: re.Match) -> str:
        inner = match.group(1)
        additions = ""
        if "cellExtraActions" not in inner and "_globalListHeaderButtons" in content:
            additions += " cellExtraActions={_globalListHeaderButtons}"
        if "tabExtraActions" not in inner and "_globalDashboardTabHeaderActions" in content:
            additions += " tabExtraActions={_globalDashboardTabHeaderActions}"
        if not additions:
            return match.group(0)
        return match.group(0)[:-2] + f"{additions} />"

    content = _APP_TSX_DASHBOARD_PAGE_RE.sub(_add_dashboard_page_props, content, count=1)

    # Step D: Global header components — a persistent icon button in the app's
    # header, next to Global Search (see global_header_components in extension
    # manifests). No per-page context to thread through (unlike Steps B/C), so
    # the array is passed straight to LayoutWrapper as a prop — no wrapper
    # helper function needed. Runs unconditionally, independently guarded by
    # its own "already present" checks, same idiom as Steps A/C.
    if "globalHeaderComponents" not in content:
        import_re3 = re.compile(r'(import\s*\{[^}]*\})(\s*from\s*"\./extensions\.gen";)')
        m3 = import_re3.search(content)
        if m3:
            import_block = m3.group(1)
            patched_import = import_block[:-1].rstrip() + ", globalHeaderComponents }"
            content = content[:m3.start(1)] + patched_import + m3.group(2) + content[m3.end():]

        def _add_layout_wrapper_prop(match: re.Match) -> str:
            inner = match.group(1)
            if "globalHeaderComponents" in inner:
                return match.group(0)  # host already customized this prop — don't clobber
            return match.group(0)[:-1] + " globalHeaderComponents={globalHeaderComponents}>"

        content = _APP_TSX_LAYOUT_WRAPPER_RE.sub(_add_layout_wrapper_prop, content, count=1)

    if content == original_content:
        return  # already fully wired (or nothing could be matched — warnings already printed above)

    bak = app_tsx.with_suffix(".tsx.bak")
    shutil.copy(app_tsx, bak)
    app_tsx.write_text(content)
    print("  🔌 App.tsx updated: wired globalListHeaderButtonComponents / "
          "globalShowHeaderButtonComponents into DynamicList/DynamicShow/"
          "AlertAwareListWrapper, and globalHeaderComponents into LayoutWrapper "
          f"(original backed up → {bak.name})")


def _guess_modules_dir(cwd: Path) -> Path:
    for candidate in [
        cwd / "app" / "modules",
        cwd / "backend" / "app" / "modules",
        cwd.parent / "app" / "modules",
    ]:
        if candidate.exists():
            return candidate
    return cwd / "app" / "modules"


def _guess_frontend_src(cwd: Path) -> Path:
    for candidate in [
        cwd / "frontend" / "src",
        cwd.parent / "frontend" / "src",
    ]:
        if candidate.exists():
            return candidate
    return cwd / "frontend" / "src"
