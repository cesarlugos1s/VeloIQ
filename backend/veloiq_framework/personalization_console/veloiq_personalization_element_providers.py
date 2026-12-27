"""The Personalization Element Providers of what VeloIQ itself lets an administrator personalize.

Dashboard cells, global search entries, saved views, named queries, banners,
help pages, role access policies and portals.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional
from urllib.parse import quote

from veloiq_framework.personalization_console.describe_veloiq_personalizations import (
    describe_dashboard_cells,
    describe_named_queries,
    describe_role_access_policies,
    describe_saved_views,
)
from veloiq_framework.personalization_console.draft_veloiq_personalizations import (
    DASHBOARD_CELL_DRAFTING,
    HELP_PAGE_DRAFTING,
    SAVED_VIEW_DRAFTING,
    PORTAL_DRAFTING,
    ROLE_ACCESS_POLICY_DRAFTING,
)
from veloiq_framework.personalization_console.transfer_veloiq_personalizations import (
    DASHBOARD_CELL_TRANSFER,
    HELP_PAGE_TRANSFER,
    PORTAL_TRANSFER,
    ROLE_ACCESS_POLICY_TRANSFER,
    SAVED_VIEW_TRANSFER,
)
from veloiq_framework.personalization_console.personalization_element_provider import (
    PersonalizationElement,
    PersonalizationElementProvider,
    PersonalizationLane,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console.resolve_personalization_attachments import (
    resolve_model_table_name,
    resolve_module_key,
    resolve_resource_attachment,
)

#: Files the framework keeps these personalizations in, relative to the backend folder.
_VIEWS_PREFERENCES_FILE = Path("views_preferences.json")
_LEGACY_DASHBOARD_FILE = Path("config") / "views_configuration.json"
_GLOBAL_SEARCH_FILES = (Path("config") / "search.json", Path("..") / "config" / "search.json")
_SHARED_USER_KEY = "user:all"
_DASHBOARD_KEY = "__dashboard__"
#: Prefix of the preferences of a dashboard cell's view, which belongs to the cell.
_DASHBOARD_PREFERENCES_PREFIX = "dashboard:"


def _read_json_object(path: Path) -> dict:
    """Return the JSON object in *path*, or an empty one when there is no file."""
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")) or {}


def _with_query(address: str, **parameters: Optional[str]) -> str:
    """Return *address* with the parameters that have a value."""
    query = "&".join(f"{name}={quote(value, safe='')}" for name, value in parameters.items() if value)
    return f"{address}?{query}" if query else address


# ── Dashboard cells ──────────────────────────────────────────────────────────

def _list_dashboard_cells(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per cell of the dashboard."""
    dashboard = (_read_json_object(_VIEWS_PREFERENCES_FILE).get(_SHARED_USER_KEY, {}).get(_DASHBOARD_KEY)
                 or _read_json_object(_LEGACY_DASHBOARD_FILE).get(_SHARED_USER_KEY, {}).get(_DASHBOARD_KEY)
                 or {})
    elements = []
    for tab in dashboard.get("tabs", []):
        for cell in tab.get("cells", []):
            resource_name = str(cell.get("model") or "")
            if cell.get("source_type") == "plotly_chart" or not resource_name:
                module_key = resolve_module_key(str(tab.get("module") or ""))
                model_names, module_names = (), ((module_key,) if module_key else ())
            else:
                model_names, module_names = resolve_resource_attachment(resource_name)
            cell_name = cell.get("chart_title") or resource_name
            tab_name = tab.get("name") or ""
            elements.append(PersonalizationElement(
                element_key=str(cell.get("id")),
                name=f"{tab_name} • {cell_name}" if tab_name else str(cell_name),
                model_names=model_names, module_names=module_names,
                open_url="/dashboard", edit_url="/dashboard",
            ))
    return elements


# ── Global search entries ────────────────────────────────────────────────────

def _list_global_search_entries(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per model or field the global search covers."""
    search_file = next((path for path in _GLOBAL_SEARCH_FILES if path.exists()), None)
    if search_file is None:
        return []
    search_settings = _read_json_object(search_file)
    elements = []
    for section in ("models", "fields"):
        for position, entry in enumerate(search_settings.get(section, [])):
            if isinstance(entry, str):
                model_name, field_name = entry.partition(".")[0], entry.partition(".")[2]
                # A field named without a model is searched on every model.
                if section == "fields" and not field_name:
                    model_name, field_name = "", entry
            else:
                model_name = str(entry.get("model") or entry.get("name") or entry.get("resource") or "")
                field_name = str(entry.get("field") or "")
            model_names, module_names = resolve_resource_attachment(model_name) if model_name else ((), ())
            elements.append(PersonalizationElement(
                element_key=f"{section}:{position}",
                name=".".join(part for part in (model_name, field_name) if part),
                model_names=model_names, module_names=module_names,
            ))
    return elements


# ── Saved views ──────────────────────────────────────────────────────────────

def _list_saved_views(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per named view saved for a page."""
    preferences = _read_json_object(_VIEWS_PREFERENCES_FILE).get(_SHARED_USER_KEY, {})
    elements = []
    for preferences_key, bucket in preferences.items():
        if preferences_key.startswith(("__", _DASHBOARD_PREFERENCES_PREFIX)) or not isinstance(bucket, dict):
            continue
        # "<resource>:<section>" holds the views of a section of that resource's record page.
        resource_name = preferences_key.partition(":")[0]
        model_names, module_names = resolve_resource_attachment(resource_name)
        for view_name in bucket.get("views") or {}:
            elements.append(PersonalizationElement(
                element_key=f"{preferences_key}:{view_name}",
                name=f"{preferences_key} • {view_name}",
                model_names=model_names, module_names=module_names,
                open_url=f"/{resource_name}", edit_url=f"/{resource_name}",
            ))
    return elements


# ── Named queries ────────────────────────────────────────────────────────────

def _list_named_queries(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per named query the application loaded."""
    from veloiq_framework.queries import get_all_named_queries

    return [
        PersonalizationElement(
            element_key=named_query.name,
            name=named_query.label,
            model_names=(str(named_query.primary_model.__tablename__),),
            open_url=f"/{named_query.name}",
        )
        for named_query in get_all_named_queries()
    ]


# ── Banners ──────────────────────────────────────────────────────────────────

def _list_banners(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per banner of the merged ``banners.json`` files."""
    from veloiq_framework.banners.definitions import get_banner_definitions

    elements = []
    for banner_key, banner in get_banner_definitions().items():
        show_on = banner.get("show_on") or {}
        model_names: list[str] = []
        module_names: list[str] = []
        if not show_on.get("all"):
            for resource_name in show_on.get("models") or []:
                attached_models, attached_modules = resolve_resource_attachment(str(resource_name))
                model_names.extend(attached_models)
                module_names.extend(attached_modules)
            module_names.extend(str(module_name) for module_name in show_on.get("modules") or [])
        open_url = f"/{model_names[0]}" if model_names and resolve_model_table_name(model_names[0]) else ""
        elements.append(PersonalizationElement(
            element_key=banner_key,
            name=banner.get("title") or banner_key,
            status="Enabled" if banner.get("enabled", True) else "Disabled",
            model_names=model_names, module_names=module_names,
            open_url=open_url,
        ))
    return elements


# ── Help pages ───────────────────────────────────────────────────────────────

def _list_help_pages(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per help document, attached to the model its ``page_key`` starts with."""
    from sqlmodel import Session, select

    from veloiq_framework.db import get_engine
    from veloiq_framework.help.models import HelpDocument

    with Session(get_engine()) as session:
        documents = session.exec(select(HelpDocument)).all()
    elements = []
    for document in documents:
        resource_name = document.page_key.partition(":")[0]
        model_names, module_names = resolve_resource_attachment(resource_name)
        # Framework pages that are no model's (their keys start with "_") belong to the whole application.
        is_model_page = ":" in document.page_key and not resource_name.startswith("_")
        elements.append(PersonalizationElement(
            element_key=str(document.id),
            name=document.title or document.page_key,
            # Built-in pages (the dashboard, custom pages) have no model: they belong to the whole application.
            model_names=model_names if is_model_page or resolve_model_table_name(resource_name) else (),
            module_names=module_names,
            open_url=f"/veloiq_help_document/show/{document.id}",
            edit_url=f"/veloiq_help_document/edit/{document.id}",
        ))
    return elements


def _help_page_creation_url(model_name: Optional[str], module_name: Optional[str]) -> str:
    """The help document form, for a model with the key of its list page."""
    return _with_query("/veloiq_help_document/create", page_key=f"{model_name}:list" if model_name else None)


# ── Role access policies ─────────────────────────────────────────────────────

# spec: register-veloiq-personalization-element-types :: Role access policies
def _list_role_access_policies(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per role for each model or module its access policy names."""
    from sqlmodel import Session, select

    from veloiq_framework.access.models import RoleAccessEntry, RoleAccessPolicy
    from veloiq_framework.auth.models import Role
    from veloiq_framework.db import get_engine

    statement = (
        select(RoleAccessEntry, RoleAccessPolicy, Role)
        .join(RoleAccessPolicy, RoleAccessPolicy.id == RoleAccessEntry.policy_id)
        .join(Role, Role.id == RoleAccessPolicy.role_id)
    )
    with Session(get_engine()) as session:
        rows = session.exec(statement).all()
        return [
            PersonalizationElement(
                element_key=str(entry.id),
                name=role.name,
                status="Allowlist" if policy.mode == "allow" else "Blocklist",
                model_names=(entry.model_key,) if entry.model_key else (),
                module_names=() if entry.model_key else (entry.module_key,),
                open_url=f"/role/show/{role.id}",
                edit_url=f"/role/edit/{role.id}",
            )
            for entry, policy, role in rows
        ]


def _role_access_policy_creation_url(model_name: Optional[str], module_name: Optional[str]) -> str:
    """The roles list, where a role's access policy is edited."""
    return _with_query("/role", model=model_name, module=module_name)


# ── Portals ──────────────────────────────────────────────────────────────────

def _list_portals(context: PersonalizationListingContext) -> list[PersonalizationElement]:
    """One element per external portal of the project."""
    from veloiq_framework.non_model_data_resources.encode_decode_row_eid import encode_eid
    from veloiq_framework.portals.read_portal_definitions import read_portal_definitions

    return [
        PersonalizationElement(
            element_key=site,
            name=portal.title or site,
            open_url=f"/veloiq_portals/show/{encode_eid([site])}",
            edit_url=f"/veloiq_portals/edit/{encode_eid([site])}",
        )
        for site, portal in read_portal_definitions().items()
    ]


def _portal_creation_url(model_name: Optional[str], module_name: Optional[str]) -> Optional[str]:
    """The new portal form; a portal belongs to the whole application."""
    return None if model_name or module_name else "/veloiq_portals/create"


# spec: register-veloiq-personalization-element-types :: VeloIQ types
# spec: register-veloiq-personalization-element-types :: Types without an in-application creation page
# VeloIQ's own types need no licence, so they are grouped by what they are for.
# spec: group-personalization-element-types-by-module-group :: Grouped by module group
PAGES_AND_NAVIGATION_GROUP = "Pages and Navigation"
DATA_AND_ACCESS_GROUP = "Data and Access"

VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS: tuple[PersonalizationElementProvider, ...] = (
    PersonalizationElementProvider(
        "veloiq_dashboard_cells", "Dashboard cells", PersonalizationLane.USER_INTERFACE, _list_dashboard_cells,
        describe_personalization_elements=describe_dashboard_cells, build_creation_url=lambda model_name, module_name: _with_query("/dashboard", model=model_name, module=module_name),
        module_group=PAGES_AND_NAVIGATION_GROUP, drafting=DASHBOARD_CELL_DRAFTING, transfer=DASHBOARD_CELL_TRANSFER,
    ),
    PersonalizationElementProvider(
        "veloiq_global_search_entries", "Global search", PersonalizationLane.USER_INTERFACE,
        _list_global_search_entries,
        module_group=PAGES_AND_NAVIGATION_GROUP,
    ),
    PersonalizationElementProvider(
        "veloiq_saved_views", "Saved views", PersonalizationLane.USER_INTERFACE, _list_saved_views,
        describe_personalization_elements=describe_saved_views, build_creation_url=lambda model_name, module_name: f"/{model_name}" if model_name else None,
        drafting=SAVED_VIEW_DRAFTING, transfer=SAVED_VIEW_TRANSFER,
        module_group=PAGES_AND_NAVIGATION_GROUP,
    ),
    PersonalizationElementProvider(
        "veloiq_named_queries", "Named queries", PersonalizationLane.ANSWERS_AND_DATA, _list_named_queries,
        describe_personalization_elements=describe_named_queries, module_group=DATA_AND_ACCESS_GROUP,
    ),
    PersonalizationElementProvider(
        "veloiq_banners", "Banners", PersonalizationLane.USER_INTERFACE, _list_banners,
        module_group=PAGES_AND_NAVIGATION_GROUP,
    ),
    PersonalizationElementProvider(
        "veloiq_help_pages", "Help pages", PersonalizationLane.USER_INTERFACE, _list_help_pages,
        build_creation_url=_help_page_creation_url, drafting=HELP_PAGE_DRAFTING, transfer=HELP_PAGE_TRANSFER,
        module_group=PAGES_AND_NAVIGATION_GROUP,
    ),
    PersonalizationElementProvider(
        "veloiq_role_access_policies", "Role access policies", PersonalizationLane.ACCESS, _list_role_access_policies,
        describe_personalization_elements=describe_role_access_policies, build_creation_url=_role_access_policy_creation_url, administrators_only=True,
        drafting=ROLE_ACCESS_POLICY_DRAFTING, transfer=ROLE_ACCESS_POLICY_TRANSFER,
        module_group=DATA_AND_ACCESS_GROUP,
    ),
    PersonalizationElementProvider(
        "veloiq_portals", "Portals", PersonalizationLane.USER_INTERFACE, _list_portals,
        build_creation_url=_portal_creation_url, administrators_only=True, drafting=PORTAL_DRAFTING, transfer=PORTAL_TRANSFER,
        module_group=PAGES_AND_NAVIGATION_GROUP,
    ),
)
