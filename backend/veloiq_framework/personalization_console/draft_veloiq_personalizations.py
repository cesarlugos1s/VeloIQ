"""Draft and roll back VeloIQ's own personalizations for Describe what you want.

Each draft fills the fields of the type's standard creation page. Drafting saves
nothing: the administrator reviews the page and saves it.
"""
from __future__ import annotations

import json
from typing import Literal, Optional
from uuid import uuid4

from fastapi import HTTPException
from pydantic import BaseModel, Field

from veloiq_framework.personalization_console.personalization_drafting_contracts import (
    DraftedPersonalization,
    PersonalizationDraftingContext,
    PersonalizationDraftingSupport,
)
from veloiq_framework.utils.i18n_utils import _


def ask_for_fields(instructions: str, instruction: str, answer_schema: type):
    """Return the configured language model's values for the fields of a creation page."""
    from veloiq_framework.personalization_console.manage_personalization_plans import (
        find_personalization_language_model,
    )

    language_model = find_personalization_language_model()
    if language_model is None:
        raise HTTPException(status_code=503, detail=_("A language model is required."))
    return language_model.answer_structured(instructions, instruction, answer_schema)


# ── Help pages ───────────────────────────────────────────────────────────────

class DraftedHelpPage(BaseModel):
    """The fields of the creation page of a help document."""
    page_key: str = Field(description="'<model table name>:list', ':show', ':create' or ':edit'")
    title: str
    body: str = Field(description="The help text in Markdown")


# spec: describe-a-personalization-in-the-personalization-console :: Screen types drafted from a description
def draft_help_page(instruction: str, context: PersonalizationDraftingContext) -> DraftedPersonalization:
    """Return the fields of a new help document, for a page that has none yet."""
    from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
        PersonalizationReadAccess,
    )
    from veloiq_framework.personalization_console.manage_personalization_plans import readable_model_fields
    from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext

    models = readable_model_fields(PersonalizationReadAccess(PersonalizationListingContext()))
    model_lines = "\n".join(f"- {name}: {', '.join(fields)}" for name, fields in sorted(models.items()))
    chosen = f" It helps with the model {context.model_name}." if context.model_name else ""
    drafted = ask_for_fields("Write the help document of one page of a business application. Say only what the "
                             "request and the model's fields support." + chosen
                             + f"\nModel tables and their fields:\n{model_lines}", instruction, DraftedHelpPage)
    resource_name = drafted.page_key.partition(":")[0]
    referenced = [] if resource_name.startswith("_") else [(resource_name, "")]
    return DraftedPersonalization({"values": drafted.model_dump()}, referenced)


def read_help_page(element_key: str) -> Optional[dict]:
    """Return what a help document says, or ``None``."""
    from sqlmodel import Session

    from veloiq_framework.db import get_engine
    from veloiq_framework.help.models import HelpDocument

    with Session(get_engine()) as session:
        document = session.get(HelpDocument, int(element_key))
        return None if document is None else {
            "page_key": document.page_key, "title": document.title, "body": document.body}


def delete_help_page(element_key: str, context: PersonalizationDraftingContext) -> None:
    """Delete a help document as its standard page does."""
    from sqlmodel import Session

    from veloiq_framework.db import get_engine
    from veloiq_framework.help.models import HelpDocument

    with Session(get_engine()) as session:
        document = session.get(HelpDocument, int(element_key))
        if document is not None:
            session.delete(document)
            session.commit()


# ── Portals ──────────────────────────────────────────────────────────────────

class DraftedPortal(BaseModel):
    """The fields of the creation page of a portal."""
    site: str = Field(description="Lowercase letters, digits and dashes, starting with a letter")
    title: str
    roles: list[str] = Field(description="Roles of the portal's users")
    default_layout: str = ""


# spec: describe-a-personalization-in-the-personalization-console :: Connection and access types drafted from a description
def draft_portal(instruction: str, context: PersonalizationDraftingContext) -> DraftedPersonalization:
    """Return the fields of a new portal, with roles the application has."""
    from sqlmodel import Session, select

    from veloiq_framework.auth.models import Role
    from veloiq_framework.db import get_engine
    from veloiq_framework.portals.read_portal_definitions import PORTAL_LAYOUTS, read_portal_definitions

    with Session(get_engine()) as session:
        role_names = sorted(role.name for role in session.exec(select(Role)).all())
    drafted = ask_for_fields(
        "Fill the fields of a new external portal of a business application. Use only these roles: "
        f"{', '.join(role_names)}. Menu layouts: {', '.join(PORTAL_LAYOUTS)}. Site names already used: "
        f"{', '.join(read_portal_definitions()) or '-'}.", instruction, DraftedPortal)
    values = drafted.model_dump()
    values["roles"] = [role for role in drafted.roles if role in role_names]
    if drafted.default_layout not in PORTAL_LAYOUTS:
        values.pop("default_layout")
    return DraftedPersonalization({"values": values})


def read_portal(element_key: str) -> Optional[dict]:
    """Return the settings of a declared portal, or ``None``."""
    from dataclasses import asdict

    from veloiq_framework.portals.read_portal_definitions import read_portal_definitions

    portal = read_portal_definitions().get(element_key)
    return None if portal is None else asdict(portal)


def delete_portal(element_key: str, context: PersonalizationDraftingContext) -> None:
    """Remove a portal as its page does; its frontend folder is left as it is."""
    from veloiq_framework.portals.portal_definitions_non_model_data_resource import _delete_portal_row

    _delete_portal_row(None, element_key)


# ── Role access policies ─────────────────────────────────────────────────────

class DraftedAccessEntry(BaseModel):
    """One module or model added to the access policy of one role."""
    role_name: str
    mode: Literal["allow", "block"] = Field(description="allow: only what is listed; block: everything but what is listed")
    module_key: str
    model_key: str = Field(default="", description="Empty for the whole module")
    can_create: bool = False
    can_read: bool = True
    can_update: bool = False
    can_delete: bool = False


_ENTRY_FLAGS = ("can_create", "can_read", "can_update", "can_delete")


# spec: describe-a-personalization-in-the-personalization-console :: Connection and access types drafted from a description
def draft_role_access_policy(instruction: str, context: PersonalizationDraftingContext) -> DraftedPersonalization:
    """Return the access policy of one role with one entry added; the role's page shows it unsaved."""
    from sqlmodel import Session, select

    from veloiq_framework.access.registry import get_modules
    from veloiq_framework.access.store import validate_policy_payload
    from veloiq_framework.auth.models import Role
    from veloiq_framework.db import get_engine

    with Session(get_engine()) as session:
        roles = {role.name: role.id for role in session.exec(select(Role)).all()}
    policies = {name: _stored_policy(role_id) for name, role_id in roles.items()}
    role_lines = "\n".join(f"- {name}: {policy['mode'] if policy else 'no policy'}" for name, policy in policies.items())
    module_lines = "\n".join(f"- {key}: {', '.join(sorted(info.models))}" for key, info in sorted(get_modules().items()))
    drafted = ask_for_fields(
        "Add one module or model to the access policy of one role. In an allow policy the permissions are granted; "
        "in a block policy they are denied. Keep the mode a role already has."
        f"\nRoles and their policy mode:\n{role_lines}\nModules and their models:\n{module_lines}",
        instruction, DraftedAccessEntry)
    if drafted.role_name not in roles:
        raise HTTPException(status_code=422, detail=_("The draft names a role the application does not have."))
    policy = policies[drafted.role_name] or {"mode": drafted.mode, "entries": []}
    entry = {"module_key": drafted.module_key, "model_key": drafted.model_key or None,
             **{flag: getattr(drafted, flag) for flag in _ENTRY_FLAGS}}
    if _entry_of(policy, entry["module_key"], entry["model_key"]):
        raise HTTPException(status_code=422, detail=_(
            "The role's access policy already names this module or model. Change it on the role's page."))
    entries = [{key: stored.get(key) for key in entry} for stored in policy["entries"]] + [entry]
    validate_policy_payload({"mode": policy["mode"], "entries": entries}, drafted.role_name, policy)
    role_id = roles[drafted.role_name]
    return DraftedPersonalization({
        "page_url": f"/role/edit/{role_id}?tab=access_policy",
        "role_id": role_id, "mode": policy["mode"], "entries": entries,
        "added": {"module_key": entry["module_key"], "model_key": entry["model_key"]}})


def _stored_policy(role_id: int) -> Optional[dict]:
    """Return the saved access policy of a role, or ``None``."""
    from sqlmodel import Session

    from veloiq_framework.access.store import _load_policy, policy_to_dict
    from veloiq_framework.db import get_engine

    with Session(get_engine()) as session:
        return policy_to_dict(*_load_policy(session, role_id))


def _entry_of(policy: Optional[dict], module_key: str, model_key: Optional[str]) -> Optional[dict]:
    """Return the entry of a policy for a module or one of its models."""
    return next((entry for entry in (policy or {}).get("entries", [])
                 if entry["module_key"] == module_key and (entry.get("model_key") or None) == model_key), None)


def _entry_key_parts(element_key: str) -> tuple[int, str, Optional[str]]:
    """Split the key a role's page reports: ``<role id>/<module>/<model or nothing>``."""
    role_id, module_key, model_key = element_key.split("/", 2)
    return int(role_id), module_key, model_key or None


def read_role_access_entry(element_key: str) -> Optional[dict]:
    """Return what one entry of a role's access policy grants or denies, or ``None``."""
    role_id, module_key, model_key = _entry_key_parts(element_key)
    entry = _entry_of(_stored_policy(role_id), module_key, model_key)
    return None if entry is None else {flag: entry.get(flag) for flag in _ENTRY_FLAGS}


def delete_role_access_entry(element_key: str, context: PersonalizationDraftingContext) -> None:
    """Take one entry out of a role's access policy, and the policy with it when nothing is left."""
    from veloiq_framework.access.store import delete_policy, save_policy
    from veloiq_framework.db import get_engine

    role_id, module_key, model_key = _entry_key_parts(element_key)
    policy = _stored_policy(role_id)
    entry = _entry_of(policy, module_key, model_key)
    if entry is None:
        return
    entries = [kept for kept in policy["entries"] if kept is not entry]
    actor = dict(context.user) if context.user else None
    if entries:
        save_policy(get_engine(), role_id, {"mode": policy["mode"], "entries": entries}, actor)
    else:
        delete_policy(get_engine(), role_id, actor)


ROLE_ACCESS_POLICY_DRAFTING = PersonalizationDraftingSupport(
    description="Role access policies: which modules and models one role may create, read, update or delete.",
    draft_personalization=draft_role_access_policy,
    read_personalization_content=read_role_access_entry,
    delete_personalization=delete_role_access_entry)

# ── Dashboard cells and saved views ──────────────────────────────────────────

class DraftedDashboardCell(BaseModel):
    """One cell added to a tab of the dashboard."""
    model_name: str = Field(description="Table name of the model the cell shows")
    view_type: str = Field(description="How the cell shows the records")
    title: str
    tab_name: str = Field(default="", description="Tab of the dashboard; empty for the first one")


class DraftedColumnSort(BaseModel):
    """One column a view is sorted by."""
    field: str
    descending: bool = False


class DraftedColumnValues(BaseModel):
    """The values a column is filtered to."""
    field: str
    values: list[str]


class DraftedSavedView(BaseModel):
    """A named arrangement of the list of one model."""
    model_name: str = Field(description="Table name of the model")
    view_name: str
    columns: list[str] = Field(default_factory=list, description="Columns shown, in order; empty for all")
    sort: list[DraftedColumnSort] = Field(default_factory=list)
    filters: list[DraftedColumnValues] = Field(default_factory=list)


def _model_lines() -> str:
    """Return the models and fields of the application, told to the language model."""
    from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
        PersonalizationReadAccess,
    )
    from veloiq_framework.personalization_console.manage_personalization_plans import readable_model_fields
    from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext

    models = readable_model_fields(PersonalizationReadAccess(PersonalizationListingContext()))
    return "\n".join(f"- {name}: {', '.join(fields)}" for name, fields in sorted(models.items()))


def _preferences() -> tuple:
    """Return the views preferences file, its content and the shared user's part of it."""
    from veloiq_framework.personalization_console import veloiq_personalization_element_providers as providers

    path = providers._VIEWS_PREFERENCES_FILE
    data = providers._read_json_object(path)
    return path, data, data.setdefault(providers._SHARED_USER_KEY, {})


def _write_preferences(path, data: dict) -> None:
    from veloiq_framework.personalization_console import veloiq_personalization_element_providers as providers
    from veloiq_framework.personalization_console.record_veloiq_personalization_revisions import (
        record_view_preference_changes,
    )

    before = providers._read_json_object(path)
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)
    record_view_preference_changes(before, data)


# spec: describe-a-personalization-in-the-personalization-console :: Screen types drafted from a description
def draft_dashboard_cell(instruction: str, context: PersonalizationDraftingContext) -> DraftedPersonalization:
    """Return a new dashboard cell; the dashboard asks before adding it."""
    from veloiq_framework import view_types

    _path, _data, preferences = _preferences()
    tabs = [tab.get("name", "") for tab in preferences.get("__dashboard__", {}).get("tabs", [])]
    kinds = view_types.get_view_types_for_context("list-page")
    drafted = ask_for_fields(
        f"Add one cell to the dashboard. View types: {', '.join(kinds)}. Tabs: {', '.join(tabs) or '-'}."
        f"\nModel tables and their fields:\n{_model_lines()}", instruction, DraftedDashboardCell)
    cell = {"id": f"cell-{uuid4().hex[:8]}", "model": drafted.model_name, "source_type": "model",
            "view_type": drafted.view_type if drafted.view_type in kinds else None, "chart_title": drafted.title,
            "row": 1, "col": 1, "html_style": "", "min_width": None, "max_width": None, "min_height": None,
            "max_height": None}
    return DraftedPersonalization(
        {"page_url": "/dashboard", "cell": cell, "tab_name": drafted.tab_name}, [(drafted.model_name, "")])


def read_dashboard_cell(element_key: str) -> Optional[dict]:
    """Return what a dashboard cell shows, or ``None``."""
    _path, _data, preferences = _preferences()
    return next(({key: cell.get(key) for key in ("model", "view_type", "chart_title")}
                 for tab in preferences.get("__dashboard__", {}).get("tabs", [])
                 for cell in tab.get("cells", []) if str(cell.get("id")) == element_key), None)


def delete_dashboard_cell(element_key: str, context: PersonalizationDraftingContext) -> None:
    """Take a cell off the dashboard."""
    path, data, preferences = _preferences()
    for tab in preferences.get("__dashboard__", {}).get("tabs", []):
        tab["cells"] = [cell for cell in tab.get("cells", []) if str(cell.get("id")) != element_key]
    _write_preferences(path, data)


# spec: describe-a-personalization-in-the-personalization-console :: Screen types drafted from a description
def draft_saved_view(instruction: str, context: PersonalizationDraftingContext) -> DraftedPersonalization:
    """Return a new named view of a model's list; the list page asks before saving it."""
    drafted = ask_for_fields(
        f"Draft a named view of the list of one model: columns, sorting and column values.\n"
        f"Model tables and their fields:\n{_model_lines()}", instruction, DraftedSavedView)
    _path, _data, preferences = _preferences()
    taken = preferences.get(drafted.model_name, {}).get("views", {})
    view_name, number = drafted.view_name, 2
    while view_name in taken:
        view_name, number = f"{drafted.view_name} {number}", number + 1
    layout = {
        "custom_view_name": view_name,
        "tableColumns": {"selectedKeys": drafted.columns, "order": drafted.columns} if drafted.columns else None,
        "columnSort": [{"fieldKey": column.field, "order": "descend" if column.descending else "ascend"}
                       for column in drafted.sort] or None,
        "columnFilters": {column.field: column.values for column in drafted.filters},
    }
    fields = [*drafted.columns, *(column.field for column in drafted.sort), *(column.field for column in drafted.filters)]
    return DraftedPersonalization(
        {"page_url": f"/{drafted.model_name}", "resource": drafted.model_name, "view_name": view_name,
         "preferences": layout},
        [(drafted.model_name, ""), *((drafted.model_name, field) for field in fields)])


def read_saved_view(element_key: str) -> Optional[dict]:
    """Return a saved view, or ``None``; its key is ``<resource>:<view name>``."""
    resource, _separator, view_name = element_key.rpartition(":")
    _path, _data, preferences = _preferences()
    return preferences.get(resource, {}).get("views", {}).get(view_name)


def delete_saved_view(element_key: str, context: PersonalizationDraftingContext) -> None:
    """Delete a saved view as its list page does."""
    resource, _separator, view_name = element_key.rpartition(":")
    path, data, preferences = _preferences()
    bucket = preferences.get(resource, {})
    if bucket.get("views", {}).pop(view_name, None) is None:
        return
    remaining = [name for name in bucket.get("current_view_names", []) if name != view_name]
    bucket["current_view_names"] = remaining or list(bucket["views"])[:1]
    bucket["current_view_name"] = next(iter(bucket["current_view_names"]), "")
    _write_preferences(path, data)


DASHBOARD_CELL_DRAFTING = PersonalizationDraftingSupport(
    description="Dashboard cells: one box of the dashboard showing the records or a chart of a model.",
    draft_personalization=draft_dashboard_cell,
    read_personalization_content=read_dashboard_cell,
    delete_personalization=delete_dashboard_cell)

SAVED_VIEW_DRAFTING = PersonalizationDraftingSupport(
    description="Saved views: a named choice of columns, sorting and filters of the list of a model.",
    draft_personalization=draft_saved_view,
    read_personalization_content=read_saved_view,
    delete_personalization=delete_saved_view)

HELP_PAGE_DRAFTING = PersonalizationDraftingSupport(
    description="Help pages: the text of the help panel of one page of a model.",
    draft_personalization=draft_help_page,
    read_personalization_content=read_help_page,
    delete_personalization=delete_help_page)

PORTAL_DRAFTING = PersonalizationDraftingSupport(
    description="Portals: a separate web site of this application for some roles, such as customers or candidates.",
    draft_personalization=draft_portal,
    read_personalization_content=read_portal,
    delete_personalization=delete_portal)
