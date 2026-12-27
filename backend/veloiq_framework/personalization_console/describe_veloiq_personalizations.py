"""Say what VeloIQ's own elements do, for the questions asked in the Personalization Console.

Only definitions are read, when a question is asked. Each function receives the keys of elements the console already found readable by
the user and sends only the contents it names.
"""
from __future__ import annotations

import json
from typing import Any

from veloiq_framework.personalization_console.filter_personalization_elements_by_access import PersonalizationReadAccess
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.utils.data_mgmt_utils import jm_log

#: What a dashboard cell says about what it shows; its place and size on the page are not sent.
DASHBOARD_CELL_KEYS = ("model", "source_type", "view_type", "chart_title")


def _as_text(details: dict) -> str:
    """The details as compact JSON, without the values that are not set."""
    return json.dumps({key: value for key, value in details.items() if value not in (None, "", [], {})},
                      ensure_ascii=False, default=str)


# spec: describe-veloiq-elements-for-questions :: Details of dashboard cells and saved views
def describe_dashboard_cells(context: PersonalizationListingContext, element_keys: list[str]) -> dict[str, str]:
    """Return the resource and view type of each dashboard cell and the view settings it keeps."""
    from veloiq_framework.personalization_console import veloiq_personalization_element_providers as providers

    preferences = providers._read_json_object(providers._VIEWS_PREFERENCES_FILE).get(providers._SHARED_USER_KEY, {})
    dashboard = (preferences.get(providers._DASHBOARD_KEY)
                 or providers._read_json_object(providers._LEGACY_DASHBOARD_FILE)
                 .get(providers._SHARED_USER_KEY, {}).get(providers._DASHBOARD_KEY)
                 or {})
    wanted = set(element_keys)
    described = {}
    for tab in dashboard.get("tabs", []):
        for cell in tab.get("cells", []):
            cell_key = str(cell.get("id"))
            if cell_key not in wanted:
                continue
            settings = (preferences.get(providers._DASHBOARD_PREFERENCES_PREFIX + cell_key)
                        or preferences.get(providers._DASHBOARD_PREFERENCES_PREFIX + str(cell.get("model"))) or {})
            described[cell_key] = _as_text({**{key: cell.get(key) for key in DASHBOARD_CELL_KEYS},
                                            "tab": tab.get("name"), "views": settings.get("views")})
    return described


# spec: describe-veloiq-elements-for-questions :: Details of dashboard cells and saved views
def describe_saved_views(context: PersonalizationListingContext, element_keys: list[str]) -> dict[str, str]:
    """Return the resource of each saved view and the settings of each view type it keeps."""
    from veloiq_framework.personalization_console import veloiq_personalization_element_providers as providers

    preferences = providers._read_json_object(providers._VIEWS_PREFERENCES_FILE).get(providers._SHARED_USER_KEY, {})
    wanted = set(element_keys)
    return {f"{preferences_key}:{view_name}": _as_text({"resource": preferences_key.partition(":")[0], "settings": settings})
            for preferences_key, bucket in preferences.items() if isinstance(bucket, dict)
            for view_name, settings in (bucket.get("views") or {}).items() if f"{preferences_key}:{view_name}" in wanted}


def _query_definition(named_query: Any) -> str:
    """Return the statement of a named query with the values written in its definition, without running it.

    Empty when the statement cannot be built without a request.
    """
    from sqlmodel import Session

    from veloiq_framework.db import get_engine

    try:
        with Session(get_engine()) as session:
            statement = named_query.query_factory(session, None)
            return str(statement.compile(dialect=get_engine().dialect, compile_kwargs={"literal_binds": True}))
    except Exception as build_error:
        jm_log(1, f"personalization console: the statement of named query {named_query.name} could not be built:", build_error)
        return ""


# spec: describe-veloiq-elements-for-questions :: Details of named queries
def describe_named_queries(context: PersonalizationListingContext, element_keys: list[str]) -> dict[str, str]:
    """Return what each named query is defined with; none of the rows it returns is read."""
    from veloiq_framework.queries import get_all_named_queries

    wanted = set(element_keys)
    return {named_query.name: _as_text({
        "label": named_query.label, "description": (named_query.query_factory.__doc__ or "").strip(),
        "model": str(named_query.primary_model.__tablename__),
        "fields": [field.label or field.key for field in named_query.fields],
        "ordering": named_query.default_sort, "statement": _query_definition(named_query),
    }) for named_query in get_all_named_queries() if named_query.name in wanted}


# spec: describe-veloiq-elements-for-questions :: Details of role access policies
# spec: describe-veloiq-elements-for-questions :: Only for who may read
def describe_role_access_policies(context: PersonalizationListingContext, element_keys: list[str]) -> dict[str, str]:
    """Return what each role access entry allows or blocks, for administrators; no user is read."""
    from sqlmodel import Session, select

    from veloiq_framework.access.models import RoleAccessEntry, RoleAccessPolicy
    from veloiq_framework.auth.models import Role
    from veloiq_framework.db import get_engine

    if not PersonalizationReadAccess(context).is_administrator:
        return {}
    wanted = set(element_keys)
    statement = (
        select(RoleAccessEntry, RoleAccessPolicy, Role)
        .join(RoleAccessPolicy, RoleAccessPolicy.id == RoleAccessEntry.policy_id)
        .join(Role, Role.id == RoleAccessPolicy.role_id)
    )
    with Session(get_engine()) as session:
        return {str(entry.id): _as_text({
            "role": role.name, "kind": "allowlist" if policy.mode == "allow" else "blocklist",
            "model": entry.model_key, "module": entry.module_key,
            "allows" if policy.mode == "allow" else "blocks": [
                operation for operation in ("create", "read", "update", "delete") if getattr(entry, f"can_{operation}")],
        }) for entry, policy, role in session.exec(statement).all() if str(entry.id) in wanted}
