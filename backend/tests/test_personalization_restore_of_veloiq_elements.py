"""Each VeloIQ element is changed and deleted through its real save path, and restored from its history."""
import importlib

import pytest
from sqlmodel import Session, SQLModel, create_engine, select

import veloiq_framework.access.models  # noqa: F401
import veloiq_framework.auth.models  # noqa: F401
import veloiq_framework.db
import veloiq_framework.help.models  # noqa: F401
from veloiq_framework.personalization_console import draft_veloiq_personalizations as drafts
from veloiq_framework.personalization_console import manage_personalization_history as history
from veloiq_framework.personalization_console import record_personalization_revisions as recording
from veloiq_framework.personalization_console import record_veloiq_personalization_revisions as veloiq_recording
from veloiq_framework.personalization_console import transfer_veloiq_personalizations as transfers
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.personalization_console.veloiq_personalization_element_providers import (
    VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS,
)


@pytest.fixture
def engine(tmp_path, monkeypatch):
    """A database and project folder of their own, with VeloIQ's real element types."""
    # Imported before the database is replaced: a module that binds get_engine when imported must keep the real one.
    for module_name in (
        "veloiq_framework.access.store",
        "veloiq_framework.portals.portal_definitions_non_model_data_resource",
    ):
        importlib.import_module(module_name)
    database = create_engine(f"sqlite:///{tmp_path}/history.db")
    SQLModel.metadata.create_all(database)
    (tmp_path / "veloiq.toml").write_text('[project]\nname = "history-check"\n', encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(veloiq_framework.db, "get_engine", lambda: database)
    monkeypatch.setattr(recording, "fields_of_models", lambda names: {})
    providers = {provider.element_type_key: provider
                 for provider in VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS if provider.transfer}
    monkeypatch.setattr(history, "providers_with_history", lambda access: providers)
    veloiq_recording.register_help_page_recording()
    return database


def _restore_oldest(engine, element_type_key, element_key):
    """Restore the first revision kept of an element, as the console does, and return what is stored then."""
    context = PersonalizationListingContext()
    with Session(engine) as session:
        read = history.read_history(session, context, element_type_key, element_key, False)
        assert read["revisions"], f"no history of {element_type_key} {element_key}"
        history.restore_revision(session, context, read["revisions"][-1]["id"])
    with Session(engine) as session:
        read = history.read_history(session, context, element_type_key, element_key, False)
    assert read["revisions"][0]["operation"] == "restored"
    return read["current"]


def _check_change_and_deletion_are_undone(engine, element_type_key, element_key, change, delete):
    """Change an element and restore it, then delete it and restore it."""
    find = history.providers_with_history(None)[element_type_key].transfer.find_personalization
    original = find(element_key)
    assert original is not None
    change()
    assert find(element_key) != original
    assert _restore_oldest(engine, element_type_key, element_key) == original
    delete()
    assert find(element_key) is None
    assert _restore_oldest(engine, element_type_key, element_key) == original


def test_a_help_page_is_restored(engine):
    transfers.import_help_page("task:list", {"title": "Tasks", "body": "one"}, None)

    def delete():
        with Session(engine) as session:
            session.delete(transfers._help_page_by_key(session, "task:list"))
            session.commit()

    _check_change_and_deletion_are_undone(
        engine, "veloiq_help_pages", "task:list",
        lambda: transfers.import_help_page("task:list", {"title": "Tasks", "body": "two"}, None), delete)


def test_a_saved_view_is_restored(engine):
    transfers.import_saved_view("task:Mine", {"custom_view_name": "Mine", "columnSort": None}, None)
    _check_change_and_deletion_are_undone(
        engine, "veloiq_saved_views", "task:Mine",
        lambda: transfers.import_saved_view("task:Mine", {"custom_view_name": "Mine", "added": [1]}, None),
        lambda: drafts.delete_saved_view("task:Mine", None))


def test_a_dashboard_cell_is_restored(engine):
    cell = {"id": "cell-1", "model": "task", "source_type": "model", "view_type": "list", "chart_title": "one"}
    transfers.import_dashboard_cell("cell-1", {"tab_name": "Home", "cell": cell}, None)
    _check_change_and_deletion_are_undone(
        engine, "veloiq_dashboard_cells", "cell-1",
        lambda: transfers.import_dashboard_cell("cell-1", {"tab_name": "Home", "cell": {**cell, "chart_title": "two"}}, None),
        lambda: drafts.delete_dashboard_cell("cell-1", None))


def test_a_portal_is_restored(engine):
    from veloiq_framework.auth.models import Role
    from veloiq_framework.portals.portal_definitions_non_model_data_resource import (
        _create_portal_row, _delete_portal_row, _update_portal_row,
    )

    with Session(engine) as session:
        session.add(Role(name="Customer"))
        session.commit()
    row = {"site": "shop", "title": "Shop", "roles": ["Customer"]}
    _create_portal_row(None, dict(row))
    _check_change_and_deletion_are_undone(
        engine, "veloiq_portals", "shop", lambda: _update_portal_row(None, "shop", {**row, "title": "Store"}),
        lambda: _delete_portal_row(None, "shop"))


def test_a_role_access_entry_is_restored(engine, monkeypatch):
    from veloiq_framework.access import registry
    from veloiq_framework.access.store import delete_policy, save_policy
    from veloiq_framework.auth.models import Role

    monkeypatch.setattr(registry, "is_registered_module", lambda module_key: True)
    monkeypatch.setattr(registry, "model_belongs_to", lambda model_key, module_key: True)
    with Session(engine) as session:
        session.add(Role(name="Clerk"))
        session.commit()
        role_id = session.exec(select(Role).where(Role.name == "Clerk")).one().id
    entry = {"module_key": "sales", "model_key": "task", **{flag: False for flag in drafts._ENTRY_FLAGS}}
    entry[next(flag for flag in drafts._ENTRY_FLAGS if flag.endswith("read"))] = True
    save_policy(engine, role_id, {"mode": "allow", "entries": [entry]}, None)
    changed = {**entry, **{flag: True for flag in drafts._ENTRY_FLAGS}}
    _check_change_and_deletion_are_undone(
        engine, "veloiq_role_access_policies", "Clerk/sales/task",
        lambda: save_policy(engine, role_id, {"mode": "allow", "entries": [changed]}, None),
        lambda: delete_policy(engine, role_id, None))
