"""VeloIQ Studio API router.

Mounted at /veloiq-studio/api/ by create_veloiq_app().
All endpoints require the Admin role.
Write endpoints additionally require VELOIQ_DEV=true.
"""
from __future__ import annotations

import dataclasses
import json
import os
import re
import shlex
import subprocess
import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from veloiq_framework.config import VeloIQConfig


# ── Helpers ───────────────────────────────────────────────────────────────────

def _is_dev_mode() -> bool:
    return os.environ.get("VELOIQ_DEV", "").lower() in ("1", "true", "yes")


def _make_require_admin(cfg: VeloIQConfig):
    """Returns a callable that validates the JWT and enforces the Admin role."""
    def _check(request: Request) -> dict:
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Authentication required")
        try:
            from veloiq_framework.auth.utils import decode_access_token
            payload = decode_access_token(auth[7:], cfg.auth_secret)
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        if "Admin" not in (payload.get("roles") or []):
            raise HTTPException(status_code=403, detail="Admin role required")
        return payload
    return _check


def _require_dev() -> None:
    if not _is_dev_mode():
        raise HTTPException(status_code=403, detail="VELOIQ_DEV mode is not enabled")


def _to_dict(obj: Any) -> Any:
    """Recursively convert dataclasses / Path / set objects to JSON-safe types."""
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return {f.name: _to_dict(getattr(obj, f.name)) for f in dataclasses.fields(obj)}
    if isinstance(obj, Path):
        return str(obj)
    if isinstance(obj, set):
        return sorted(obj)
    if isinstance(obj, (list, tuple)):
        return [_to_dict(i) for i in obj]
    if isinstance(obj, dict):
        return {k: _to_dict(v) for k, v in obj.items()}
    return obj


def _get_root() -> Path:
    from veloiq_framework.cli.explorer import _find_project_root
    root = _find_project_root()
    if root is None:
        raise HTTPException(status_code=503, detail="Project root not found")
    return root


# ── Command whitelist ─────────────────────────────────────────────────────────

_ALLOWED_PREFIXES = (
    "veloiq add-module ",
    "veloiq add-model ",
    "veloiq add-field ",
    "veloiq add-relation ",
    "veloiq set-title ",
    "veloiq add-dashboard ",
    "veloiq search add-model ",
    "veloiq search remove-model ",
    "veloiq search add-field ",
    "veloiq search remove-field ",
    "veloiq scaffold-page ",
    "veloiq generate",
    "veloiq build",
    "veloiq check",
    "veloiq migrate",
    "veloiq db upgrade",
    "veloiq extend-package ",
    "veloiq remove-package ",
    "veloiq import-schema ",
    "veloiq docs init",
    "veloiq docs change new ",
    "veloiq docs epic new ",
    "veloiq docs story new ",
    "veloiq docs element new ",
    "veloiq docs change validate ",
    "veloiq docs change apply ",
    "veloiq docs spec generate-data-model",
    "veloiq docs spec index-code",
    "veloiq docs spec check",
    "veloiq docs board",
    "veloiq docs help sync ",
    "veloiq docs help screenshots",
    "veloiq docs help import",
    "veloiq docs site build",
)

_SHELL_METACHARACTERS = (";", "|", "&", "`", "$", ">", "<", "\n", "\r")

_runs: dict[str, subprocess.Popen] = {}


_DOCUMENTATION_ARGUMENT = re.compile(
    r"^(?:[A-Za-z0-9][A-Za-z0-9._-]*|https?://[A-Za-z0-9.:_-]+|--product-version|--git-tag|--base-url|--username|--dry-run|--overwrite|--change|--epic|--story|--capability)$")


def _is_allowed_command(cmd: str) -> bool:
    if any(c in cmd for c in _SHELL_METACHARACTERS):
        return False
    if not any(cmd == p.strip() or cmd.startswith(p) for p in _ALLOWED_PREFIXES):
        return False
    if cmd.startswith("veloiq docs"):
        # Documentation commands take names and versions only: no other option may be smuggled in.
        return all(_DOCUMENTATION_ARGUMENT.match(token) for token in cmd.split()[1:])
    return True


# ── Router factory ────────────────────────────────────────────────────────────

def make_studio_router(cfg: VeloIQConfig) -> APIRouter:
    router = APIRouter(prefix="/veloiq-studio/api")
    _admin = _make_require_admin(cfg)

    @router.get("/info")
    def info(request: Request):
        _admin(request)
        try:
            from veloiq_framework._version import __version__ as fv
        except Exception:
            fv = "unknown"
        return {
            "app_name": cfg.title,
            "framework_version": fv,
            "dev_mode": _is_dev_mode(),
        }

    @router.get("/documentation")
    def documentation(request: Request):
        """The documentation workflow's actions with their explanations, and the project's status."""
        _admin(request)
        from veloiq_framework.documentation_workflow.documentation_workflow_guide import (
            DOCUMENTATION_ACTIONS, read_documentation_status,
        )
        return {
            "actions": _to_dict(list(DOCUMENTATION_ACTIONS)),
            "status": _to_dict(read_documentation_status(_get_root())),
        }

    @router.get("/schema")
    def schema(request: Request):
        _admin(request)
        from veloiq_framework.cli.explorer import _load_app_data
        return _to_dict(_load_app_data(_get_root()))

    @router.get("/config/dashboard")
    def config_dashboard(request: Request):
        _admin(request)
        from veloiq_framework.cli.explorer import _load_app_data
        data = _load_app_data(_get_root())
        return {
            "models": [
                {
                    "name": m.name,
                    "label": m.label,
                    "resource": m.resource,
                    "tab": m.dashboard_tab,
                    "module": m.module_name,
                }
                for mod in data.modules
                for m in mod.models
                if m.in_dashboard
            ]
        }

    @router.get("/config/search")
    def config_search(request: Request):
        _admin(request)
        from veloiq_framework.cli.explorer import _load_app_data
        data = _load_app_data(_get_root())
        return {"models": data.search_models, "fields": data.search_fields}

    @router.get("/upsells")
    def upsells(request: Request):
        _admin(request)
        from veloiq_framework.upsells import load_upsell_messages
        return load_upsell_messages()

    @router.get("/extensions")
    def extensions(request: Request):
        _admin(request)
        from veloiq_framework.cli.explorer import _load_app_data
        data = _load_app_data(_get_root())
        return {
            "extensions": [
                {"name": e.name, "installed": e.installed, "enabled": e.enabled}
                for e in data.extensions
            ]
        }

    @router.get("/health")
    def health(request: Request):
        _admin(request)
        _require_dev()
        result = subprocess.run(
            ["veloiq", "check"], capture_output=True, text=True, timeout=30
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }

    @router.post("/commands/run")
    async def commands_run(request: Request):
        _admin(request)
        _require_dev()
        body = await request.json()
        cmd = (body.get("command") or "").strip()
        if not _is_allowed_command(cmd):
            raise HTTPException(status_code=400, detail=f"Command not allowed: {cmd!r}")
        run_id = str(uuid.uuid4())
        _runs[run_id] = subprocess.Popen(
            shlex.split(cmd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=True,  # survive uvicorn --reload worker restarts
        )
        return {"run_id": run_id}

    @router.get("/commands/stream/{run_id}")
    def commands_stream(run_id: str, request: Request):
        _admin(request)
        _require_dev()
        proc = _runs.get(run_id)
        if proc is None:
            raise HTTPException(status_code=404, detail=f"Run not found: {run_id}")

        def _generate():
            try:
                for line in proc.stdout:  # type: ignore[union-attr]
                    yield f"data: {json.dumps({'line': line.rstrip()})}\n\n"
            finally:
                proc.wait()
                _runs.pop(run_id, None)
                yield f"data: {json.dumps({'done': True, 'returncode': proc.returncode})}\n\n"

        return StreamingResponse(_generate(), media_type="text/event-stream")

    # ── Named query CRUD ──────────────────────────────────────────────────────

    def _nq_path(module: str) -> Path:
        return _get_root() / "backend" / "app" / "modules" / module / "named_queries.json"

    def _all_module_names() -> list[str]:
        modules_dir = _get_root() / "backend" / "app" / "modules"
        if not modules_dir.exists():
            return []
        return sorted(
            d.name for d in modules_dir.iterdir()
            if d.is_dir() and not d.name.startswith("__")
        )

    @router.get("/named-queries")
    def named_queries_list(request: Request):
        _admin(request)
        from veloiq_framework.query_def import load_defs, _def_to_dict
        result = []
        for module in _all_module_names():
            for qdef in load_defs(_nq_path(module)):
                d = _def_to_dict(qdef)
                d["module"] = module
                result.append(d)
        return {"named_queries": result}

    @router.post("/named-queries")
    async def named_queries_create(request: Request):
        _admin(request)
        _require_dev()
        from veloiq_framework.query_def import load_defs, save_defs, _parse_one
        body = await request.json()
        module = body.get("module", "")
        if not module:
            raise HTTPException(status_code=400, detail="module is required")
        path = _nq_path(module)
        if not path.parent.exists():
            raise HTTPException(status_code=404, detail=f"Module '{module}' not found")
        body["module"] = module
        try:
            new_def = _parse_one(body)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        defs = load_defs(path)
        if any(d.name == new_def.name for d in defs):
            raise HTTPException(status_code=409, detail=f"Named query '{new_def.name}' already exists")
        defs.append(new_def)
        save_defs(path, defs)
        return {"ok": True, "name": new_def.name}

    @router.put("/named-queries/{module}/{name}")
    async def named_queries_update(module: str, name: str, request: Request):
        _admin(request)
        _require_dev()
        from veloiq_framework.query_def import load_defs, save_defs, _parse_one
        path = _nq_path(module)
        body = await request.json()
        body["module"] = module
        try:
            updated = _parse_one(body)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        defs = load_defs(path)
        idx = next((i for i, d in enumerate(defs) if d.name == name), None)
        if idx is None:
            raise HTTPException(status_code=404, detail=f"Named query '{name}' not found")
        defs[idx] = updated
        save_defs(path, defs)
        return {"ok": True}

    @router.delete("/named-queries/{module}/{name}")
    def named_queries_delete(module: str, name: str, request: Request):
        _admin(request)
        _require_dev()
        from veloiq_framework.query_def import load_defs, save_defs
        path = _nq_path(module)
        defs = load_defs(path)
        new_defs = [d for d in defs if d.name != name]
        if len(new_defs) == len(defs):
            raise HTTPException(status_code=404, detail=f"Named query '{name}' not found")
        save_defs(path, new_defs)
        return {"ok": True}

    @router.get("/import-schema/tables")
    def import_schema_tables(url: str, request: Request):
        """Connect to the given DB URL and return table names suitable for import."""
        _admin(request)
        _require_dev()
        try:
            from sqlalchemy import create_engine, inspect as sa_inspect
            from veloiq_framework.cli.import_schema import _detect_junctions
            engine = create_engine(url, connect_args={"connect_timeout": 10} if "postgresql" in url or "mysql" in url else {})
            inspector = sa_inspect(engine)
            all_tables = inspector.get_table_names()
            skip = {t for t in all_tables if t.startswith("veloiq_") or t == "alembic_version"}
            tables = [t for t in all_tables if t not in skip]
            junctions = _detect_junctions(tables, inspector)
            return {
                "tables": sorted(t for t in tables if t not in junctions),
                "junctions": sorted(junctions.keys()),
            }
        except Exception as exc:
            from fastapi import HTTPException as _HTTPException
            raise _HTTPException(status_code=400, detail=str(exc))

    @router.get("/env/database-url")
    def env_database_url_get(request: Request):
        """Return the current DATABASE_URL from the project .env file."""
        _admin(request)
        _require_dev()
        import re
        root = _get_root()
        env_file = root / "backend" / ".env"
        if not env_file.exists():
            env_file = root / ".env"
        if not env_file.exists():
            return {"database_url": None, "env_file": None}
        text = env_file.read_text(encoding="utf-8")
        m = re.search(r'^DATABASE_URL\s*=\s*(.+)$', text, re.M)
        url = m.group(1).strip() if m else None
        return {"database_url": url, "env_file": str(env_file.relative_to(root))}

    @router.post("/env/database-url")
    async def env_database_url_set(request: Request):
        """Update DATABASE_URL in the project .env file."""
        _admin(request)
        _require_dev()
        import re
        body = await request.json()
        new_url = (body.get("database_url") or "").strip()
        if not new_url:
            raise HTTPException(status_code=400, detail="database_url is required")
        root = _get_root()
        env_file = root / "backend" / ".env"
        if not env_file.exists():
            env_file = root / ".env"
        if env_file.exists():
            text = env_file.read_text(encoding="utf-8")
            if re.search(r'^DATABASE_URL\s*=', text, re.M):
                text = re.sub(r'^DATABASE_URL\s*=.*$', f'DATABASE_URL={new_url}', text, flags=re.M)
            else:
                text = text.rstrip() + f'\nDATABASE_URL={new_url}\n'
            env_file.write_text(text, encoding="utf-8")
        else:
            env_file.write_text(f'DATABASE_URL={new_url}\n', encoding="utf-8")
        return {"ok": True, "env_file": str(env_file.relative_to(root))}

    return router
