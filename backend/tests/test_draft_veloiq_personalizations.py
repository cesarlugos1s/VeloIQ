"""Drafting of VeloIQ's own personalizations for Describe what you want."""
from veloiq_framework.personalization_console import draft_veloiq_personalizations as drafting
from veloiq_framework.personalization_console.personalization_drafting_contracts import (
    PersonalizationDraftingContext,
)


def test_a_drafted_help_page_names_the_model_of_its_page(monkeypatch):
    monkeypatch.setattr(drafting, "ask_for_fields", lambda instructions, instruction, schema: schema(
        page_key="task:list", title="Tasks", body="The list of tasks."))
    draft = drafting.draft_help_page("help for tasks", PersonalizationDraftingContext(model_name="task"))
    assert draft.content["values"]["page_key"] == "task:list"
    assert draft.referenced_fields == [("task", "")]


def test_a_portal_draft_keeps_only_the_applications_roles(monkeypatch, tmp_path):
    from sqlmodel import Session, SQLModel, create_engine

    from veloiq_framework import db
    from veloiq_framework.auth.models import Role

    engine = create_engine(f"sqlite:///{tmp_path / 'roles.db'}")
    SQLModel.metadata.create_all(engine, tables=[Role.__table__])
    with Session(engine) as session:
        session.add(Role(name="Candidate"))
        session.commit()
    monkeypatch.setattr(db, "get_engine", lambda: engine)
    monkeypatch.setattr(drafting, "ask_for_fields", lambda instructions, instruction, schema: schema(
        site="careers", title="Careers", roles=["Candidate", "Invented"], default_layout="diagonal"))
    draft = drafting.draft_portal("a careers site", PersonalizationDraftingContext())
    assert draft.content["values"] == {"site": "careers", "title": "Careers", "roles": ["Candidate"]}


def test_an_access_entry_is_added_to_a_role_and_taken_out_again(monkeypatch, tmp_path):
    from sqlmodel import Session, SQLModel, create_engine

    from veloiq_framework import db
    from veloiq_framework.access import registry, store
    from veloiq_framework.access.models import RoleAccessAudit, RoleAccessEntry, RoleAccessPolicy
    from veloiq_framework.auth.models import Role

    engine = create_engine(f"sqlite:///{tmp_path / 'access.db'}")
    SQLModel.metadata.create_all(engine, tables=[
        model.__table__ for model in (Role, RoleAccessPolicy, RoleAccessEntry, RoleAccessAudit)])
    with Session(engine) as session:
        role = Role(name="Clerk")
        session.add(role)
        session.commit()
        role_id = role.id
    monkeypatch.setattr(db, "get_engine", lambda: engine)
    monkeypatch.setattr(registry, "get_modules", lambda: {"tasks": type("Module", (), {"models": {"task"}})()})
    monkeypatch.setattr(registry, "is_registered_module", lambda key: key == "tasks")
    monkeypatch.setattr(registry, "model_belongs_to", lambda key, model: model == "task")
    monkeypatch.setattr(drafting, "ask_for_fields", lambda instructions, instruction, schema: schema(
        role_name="Clerk", mode="allow", module_key="tasks", model_key="task"))
    content = drafting.draft_role_access_policy("clerks read tasks", PersonalizationDraftingContext()).content
    assert content["page_url"] == f"/role/edit/{role_id}?tab=access_policy"
    element_key = f"{role_id}/tasks/task"
    assert drafting.read_role_access_entry(element_key) is None
    store.save_policy(engine, role_id, {"mode": content["mode"], "entries": content["entries"]}, None)
    assert drafting.read_role_access_entry(element_key)["can_read"]
    drafting.delete_role_access_entry(element_key, PersonalizationDraftingContext())
    assert drafting.read_role_access_entry(element_key) is None


def test_a_drafted_cell_and_view_are_read_and_taken_out(monkeypatch, tmp_path):
    import json

    from veloiq_framework.personalization_console import veloiq_personalization_element_providers as providers

    preferences = tmp_path / "views_preferences.json"
    monkeypatch.setattr(providers, "_VIEWS_PREFERENCES_FILE", preferences)
    preferences.write_text(json.dumps({"user:all": {
        "__dashboard__": {"tabs": [{"name": "Main", "cells": [{"id": "cell-1", "model": "task"}]}]},
        "task": {"views": {"Late": {}, "All": {}}, "current_view_names": ["Late"], "current_view_name": "Late"}}}))
    context = PersonalizationDraftingContext()
    assert drafting.read_dashboard_cell("cell-1")["model"] == "task"
    drafting.delete_dashboard_cell("cell-1", context)
    assert drafting.read_dashboard_cell("cell-1") is None
    drafting.delete_saved_view("task:Late", context)
    assert drafting.read_saved_view("task:Late") is None
    assert json.loads(preferences.read_text())["user:all"]["task"]["current_view_name"] == "All"

    monkeypatch.setattr(drafting, "_model_lines", lambda: "- task: title")
    monkeypatch.setattr(drafting, "ask_for_fields", lambda instructions, instruction, schema: schema(
        model_name="task", view_name="All", columns=["title"], sort=[{"field": "title", "descending": True}]))
    content = drafting.draft_saved_view("by title", context).content
    assert content["view_name"] == "All 2"
    assert content["preferences"]["columnSort"] == [{"fieldKey": "title", "order": "descend"}]
