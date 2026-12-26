"""Record the changes of VeloIQ's own personalizations where they are written."""
from __future__ import annotations

from sqlalchemy import event, select
from sqlalchemy.orm import Session as SQLAlchemySession

from veloiq_framework.personalization_console import record_personalization_revisions as recording
from veloiq_framework.utils.data_mgmt_utils import jm_log

_SHARED_USER_KEY = "user:all"
_DASHBOARD_KEY = "__dashboard__"
#: Name the application gives the view of a page that has no named one.
_DEFAULT_VIEW_NAME = "default view"


def _saved_views(preferences: dict) -> dict:
    """Return the saved views of a views preferences content, by ``<resource>:<view name>``."""
    views = {}
    for resource, bucket in preferences.get(_SHARED_USER_KEY, {}).items():
        if resource.startswith(("__", "dashboard:")) or not isinstance(bucket, dict):
            continue
        stored_views = bucket.get("views")
        if stored_views is None:
            # The older form holds one unnamed view: saving converts it, which changes nothing.
            unnamed = {key: value for key, value in bucket.items() if isinstance(value, dict)}
            stored_views = {bucket.get("current_view_name", _DEFAULT_VIEW_NAME): unnamed} if unnamed else {}
        for view_name, definition in stored_views.items():
            views[f"{resource}:{view_name}"] = (f"{resource} • {view_name}", definition, [resource.partition(":")[0]])
    return views


def _dashboard_cells(preferences: dict) -> dict:
    """Return the dashboard cells of a views preferences content, by their identifier."""
    dashboard = preferences.get(_SHARED_USER_KEY, {}).get(_DASHBOARD_KEY) or {}
    return {str(cell.get("id")): (str(cell.get("chart_title") or cell.get("model") or cell.get("id")),
                                  {"tab_name": tab.get("name", ""), "cell": cell},
                                  [cell["model"]] if cell.get("source_type") == "model" and cell.get("model") else [])
            for tab in dashboard.get("tabs", []) for cell in tab.get("cells", [])}


# spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: Revisions of personalizations
def record_view_preference_changes(before: dict, after: dict) -> None:
    """Keep the revisions of the saved views and dashboard cells a write of the preferences changed."""
    try:
        recording.record_personalization_changes("veloiq_saved_views", _saved_views(before), _saved_views(after))
        recording.record_personalization_changes("veloiq_dashboard_cells", _dashboard_cells(before), _dashboard_cells(after))
    except Exception as recording_error:
        jm_log(3, "personalization history: the view preferences were not recorded:", recording_error)


def record_role_access_policy_change(role_name: str, before: dict | None, after: dict | None) -> None:
    """Keep the revisions of the entries a save or deletion of a role's access policy changed."""
    def entries(policy):
        return {f"{role_name}/{entry['module_key']}/{entry.get('model_key') or ''}": (
                    f"{role_name} • {entry.get('model_key') or entry['module_key']}",
                    {"mode": policy["mode"], **{flag: bool(entry.get(flag))
                                                for flag in ("can_create", "can_read", "can_update", "can_delete")}},
                    [entry["model_key"]] if entry.get("model_key") else [])
                for entry in (policy or {}).get("entries", [])}

    try:
        recording.record_personalization_changes("veloiq_role_access_policies", entries(before), entries(after))
    except Exception as recording_error:
        jm_log(3, "personalization history: the access policy was not recorded:", recording_error)


# Help pages are records: they are recorded in the same transaction as their save.
def _record_help_pages(session, flush_context, instances) -> None:
    from veloiq_framework.help.models import HelpDocument

    changed = [(record, record in session.deleted) for record in [*session.new, *session.dirty, *session.deleted]
               if isinstance(record, HelpDocument)]
    if not changed:
        return
    try:
        if not recording.revision_table_exists(session.connection()):
            return
        table = HelpDocument.__table__
        with session.no_autoflush:
            for record, is_deleted in changed:
                stored = None if record.id is None else session.connection().execute(
                    select(table.c.page_key, table.c.title, table.c.body).where(table.c.id == record.id)).first()
                before = None if stored is None else {"title": stored.title, "body": stored.body}
                after = None if is_deleted else {"title": record.title, "body": record.body}
                page_key = stored.page_key if is_deleted and stored else record.page_key
                resource = page_key.partition(":")[0]
                recording.add_revisions(session, "veloiq_help_pages", page_key, before, after,
                                        (after or before or {}).get("title", ""),
                                        [] if resource.startswith("_") or ":" not in page_key else [resource])
    except Exception as recording_error:
        jm_log(3, "personalization history: a help page was not recorded:", recording_error)


def register_help_page_recording() -> None:
    """Record help pages at every save; safe to call more than once."""
    if not event.contains(SQLAlchemySession, "before_flush", _record_help_pages):
        event.listen(SQLAlchemySession, "before_flush", _record_help_pages)
