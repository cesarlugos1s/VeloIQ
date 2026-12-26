"""How VeloIQ's own personalizations are exported and imported."""
from __future__ import annotations

from typing import Optional

from veloiq_framework.personalization_console import draft_veloiq_personalizations as veloiq_elements
from veloiq_framework.personalization_console.personalization_transfer_contracts import (
    PersonalizationTransferSupport,
)


# ── Help pages: matched by the key of their page ─────────────────────────────

def _help_page_by_key(session, page_key: str):
    from sqlmodel import select

    from veloiq_framework.help.models import HelpDocument

    return session.exec(select(HelpDocument).where(HelpDocument.page_key == page_key)).first()


def export_help_page(element_key: str) -> Optional[tuple]:
    document = veloiq_elements.read_help_page(element_key)
    if document is None:
        return None
    resource_name = document["page_key"].partition(":")[0]
    models = [] if resource_name.startswith("_") or ":" not in document["page_key"] else [resource_name]
    return document["page_key"], {"title": document["title"], "body": document["body"]}, models


def find_help_page(page_key: str) -> Optional[dict]:
    from sqlmodel import Session

    from veloiq_framework.db import get_engine

    with Session(get_engine()) as session:
        document = _help_page_by_key(session, page_key)
        return None if document is None else {"title": document.title, "body": document.body}


def import_help_page(page_key: str, definition: dict, context) -> None:
    from sqlmodel import Session

    from veloiq_framework.db import get_engine
    from veloiq_framework.help.models import HelpDocument

    with Session(get_engine()) as session:
        document = _help_page_by_key(session, page_key) or HelpDocument(page_key=page_key)
        document.title, document.body = definition["title"], definition["body"]
        session.add(document)
        session.commit()


# ── Saved views: matched by list and name ────────────────────────────────────

def export_saved_view(element_key: str) -> Optional[tuple]:
    view = veloiq_elements.read_saved_view(element_key)
    resource = element_key.rpartition(":")[0].partition(":")[0]
    return None if view is None else (element_key, view, [resource])


def import_saved_view(transfer_key: str, definition: dict, context) -> None:
    resource, _separator, view_name = transfer_key.rpartition(":")
    path, data, preferences = veloiq_elements._preferences()
    preferences.setdefault(resource, {}).setdefault("views", {})[view_name] = definition
    veloiq_elements._write_preferences(path, data)


# ── Dashboard cells: matched by their identifier ─────────────────────────────

def _dashboard_tabs(preferences: dict) -> list:
    return preferences.setdefault("__dashboard__", {}).setdefault("tabs", [])


def find_dashboard_cell(cell_id: str) -> Optional[dict]:
    _path, _data, preferences = veloiq_elements._preferences()
    return next(({"tab_name": tab.get("name", ""), "cell": cell}
                 for tab in preferences.get("__dashboard__", {}).get("tabs", [])
                 for cell in tab.get("cells", []) if str(cell.get("id")) == cell_id), None)


def export_dashboard_cell(element_key: str) -> Optional[tuple]:
    found = find_dashboard_cell(element_key)
    if found is None:
        return None
    cell = found["cell"]
    is_model_cell = cell.get("source_type") == "model" and cell.get("model")
    return element_key, found, [cell["model"]] if is_model_cell else []


def import_dashboard_cell(cell_id: str, definition: dict, context) -> None:
    path, data, preferences = veloiq_elements._preferences()
    tabs = _dashboard_tabs(preferences)
    for tab in tabs:
        tab["cells"] = [cell for cell in tab.get("cells", []) if str(cell.get("id")) != cell_id]
    tab = next((tab for tab in tabs if tab.get("name", "") == definition["tab_name"]), None)
    if tab is None:
        tab = {"id": f"tab-{cell_id}", "name": definition["tab_name"], "cells": []}
        tabs.append(tab)
    tab["cells"].append(definition["cell"])
    veloiq_elements._write_preferences(path, data)


# ── Portals: matched by their site name ──────────────────────────────────────

#: Portal settings that are stored, and so move.
_PORTAL_SETTINGS = ("folder", "roles", "title", "token_storage_key", "default_layout", "show_dashboard_menu_entry")


def find_portal(site: str) -> Optional[dict]:
    from veloiq_framework.portals.framework_ui_features import FRAMEWORK_UI_FEATURES
    from veloiq_framework.portals.portal_definitions_non_model_data_resource import _portal_row
    from veloiq_framework.portals.read_portal_definitions import read_portal_definitions

    portal = read_portal_definitions().get(site)
    if portal is None:
        return None
    from veloiq_framework.portals.portal_definitions_non_model_data_resource import _project_veloiq_toml

    row = _portal_row(portal, _project_veloiq_toml().parent)
    names = [*_PORTAL_SETTINGS, *(name for name, _label, _default in FRAMEWORK_UI_FEATURES)]
    return {name: row.get(name) for name in names}


def export_portal(element_key: str) -> Optional[tuple]:
    settings = find_portal(element_key)
    return None if settings is None else (element_key, settings, [])


def import_portal(site: str, definition: dict, context) -> None:
    from veloiq_framework.portals.portal_definitions_non_model_data_resource import (
        _create_portal_row, _update_portal_row,
    )

    row = {**definition, "site": site}
    if find_portal(site) is None:
        _create_portal_row(None, row)
    else:
        _update_portal_row(None, site, row)


# ── Role access policies: matched by role name, module and model ─────────────

def _role_id(role_name: str) -> Optional[int]:
    from sqlmodel import Session, select

    from veloiq_framework.auth.models import Role
    from veloiq_framework.db import get_engine

    with Session(get_engine()) as session:
        role = session.exec(select(Role).where(Role.name == role_name)).first()
        return None if role is None else role.id


def export_role_access_entry(element_key: str) -> Optional[tuple]:
    """Export one entry of a policy; the console lists entries by their database id."""
    from sqlmodel import Session

    from veloiq_framework.access.models import RoleAccessEntry, RoleAccessPolicy
    from veloiq_framework.auth.models import Role
    from veloiq_framework.db import get_engine

    with Session(get_engine()) as session:
        entry = session.get(RoleAccessEntry, int(element_key))
        if entry is None:
            return None
        role = session.get(Role, session.get(RoleAccessPolicy, entry.policy_id).role_id)
        transfer_key = f"{role.name}/{entry.module_key}/{entry.model_key or ''}"
    definition = find_role_access_entry(transfer_key)
    return transfer_key, definition, [entry.model_key] if entry.model_key else []


def find_role_access_entry(transfer_key: str) -> Optional[dict]:
    role_name, module_key, model_key = transfer_key.split("/", 2)
    role_id = _role_id(role_name)
    policy = None if role_id is None else veloiq_elements._stored_policy(role_id)
    entry = veloiq_elements._entry_of(policy, module_key, model_key or None)
    return None if entry is None else {
        "mode": policy["mode"], **{flag: bool(entry.get(flag)) for flag in veloiq_elements._ENTRY_FLAGS}}


def import_role_access_entry(transfer_key: str, definition: dict, context) -> None:
    """Add or replace the entry in the role's policy; a role with the other policy mode is left alone."""
    from fastapi import HTTPException

    from veloiq_framework.access.store import save_policy
    from veloiq_framework.db import get_engine
    from veloiq_framework.utils.i18n_utils import _

    role_name, module_key, model_key = transfer_key.split("/", 2)
    role_id = _role_id(role_name)
    if role_id is None:
        raise HTTPException(status_code=422, detail=_("The draft names a role the application does not have."))
    policy = veloiq_elements._stored_policy(role_id) or {"mode": definition["mode"], "entries": []}
    if policy["mode"] != definition["mode"]:
        raise HTTPException(status_code=422, detail=_("The role has the other kind of access policy here."))
    entry = {"module_key": module_key, "model_key": model_key or None,
             **{flag: definition[flag] for flag in veloiq_elements._ENTRY_FLAGS}}
    entries = [{key: stored.get(key) for key in entry} for stored in policy["entries"]
               if (stored["module_key"], stored.get("model_key") or None) != (module_key, model_key or None)]
    save_policy(get_engine(), role_id, {"mode": policy["mode"], "entries": [*entries, entry]},
                dict(context.user) if context.user else None)


HELP_PAGE_TRANSFER = PersonalizationTransferSupport(export_help_page, find_help_page, import_help_page)
SAVED_VIEW_TRANSFER = PersonalizationTransferSupport(export_saved_view, veloiq_elements.read_saved_view, import_saved_view)
DASHBOARD_CELL_TRANSFER = PersonalizationTransferSupport(export_dashboard_cell, find_dashboard_cell, import_dashboard_cell)
PORTAL_TRANSFER = PersonalizationTransferSupport(export_portal, find_portal, import_portal)
ROLE_ACCESS_POLICY_TRANSFER = PersonalizationTransferSupport(
    export_role_access_entry, find_role_access_entry, import_role_access_entry)
