"""Describe what you want: the plan, its checks, drafting order, saving and roll back."""
import pytest
from fastapi import HTTPException
from sqlmodel import Session, SQLModel, create_engine

from veloiq_framework.personalization_console import manage_personalization_plans as plans
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
)
from veloiq_framework.personalization_console.personalization_drafting_contracts import (
    DraftedPersonalization,
    PersonalizationDraftingSupport,
    PersonalizationLanguageModel,
)
from veloiq_framework.personalization_console.personalization_element_provider import (
    PersonalizationElementProvider,
    PersonalizationLane,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console.personalization_plan_models import (
    PersonalizationPlan,
    PersonalizationPlanItem,
)

ADMINISTRATOR = "admin"


class _StubLanguageModel(PersonalizationLanguageModel):
    """Answers every request with the plan it was given, and keeps what it was told."""

    def __init__(self, items):
        self.items = items
        self.instructions = ""

    def is_available(self):
        return True

    def answer_structured(self, instructions, request_text, answer_schema):
        self.instructions = instructions
        return answer_schema(items=self.items)


class _Elements:
    """Stored elements of one type, as a configuration page would keep them."""

    def __init__(self):
        self.stored = {}
        self.completed = []

    def provider(self, type_key):
        return PersonalizationElementProvider(
            type_key, type_key, PersonalizationLane.BEHAVIOUR, lambda context: [],
            build_creation_url=lambda model, module: f"/{type_key}/create",
            drafting=PersonalizationDraftingSupport(
                description=f"{type_key} elements",
                draft_personalization=lambda instruction, context: DraftedPersonalization(
                    {"values": {"name": instruction}, "saved": [e.element_key for e in context.saved_elements]},
                    [("order", "total")] if "good" in instruction else [("order", "invented")]),
                read_personalization_content=self.stored.get,
                delete_personalization=lambda key, context: self.stored.pop(key),
                complete_saved_personalization=lambda key, content, context: self.completed.append(key)))


@pytest.fixture
def described(monkeypatch):
    """A stub application: one ``order`` model, two draftable types and a language model."""
    elements = _Elements()
    providers = {key: elements.provider(key) for key in ("action", "definition")}
    language_model = _StubLanguageModel([
        {"key": "warn", "element_type_key": "action", "title": "Warn", "instruction": "good warn",
         "uses": [{"model": "order", "fields": ["total"]}]},
        {"key": "watch", "element_type_key": "definition", "title": "Watch", "instruction": "good watch",
         "needs": ["warn"]},
    ])
    monkeypatch.setattr(plans, "draftable_providers", lambda access: providers)
    monkeypatch.setattr(plans, "readable_model_fields", lambda access: {"order": ["total"]})
    monkeypatch.setattr(plans, "table_names_by_model_name", lambda: {"order": "order"})
    monkeypatch.setattr(plans, "find_personalization_language_model", lambda: language_model)
    monkeypatch.setattr(plans, "list_readable_personalization_element_types", lambda context, access, keys: [])
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine, tables=[PersonalizationPlan.__table__, PersonalizationPlanItem.__table__])
    with Session(engine) as session:
        yield session, elements, language_model


def _propose(session, replaced=None):
    return plans.propose_plan(session, PersonalizationListingContext(), ADMINISTRATOR, "warn me", None, None, replaced)


def _content(session, plan):
    return plans.plan_content(session, plan, PersonalizationReadAccess(PersonalizationListingContext()))


def _save(session, elements, item_id, element_key):
    context = PersonalizationListingContext()
    plans.draft_item(session, context, ADMINISTRATOR, item_id)
    elements.stored[element_key] = {"name": element_key}
    return plans.record_saved_element(session, context, ADMINISTRATOR, item_id, element_key)


def test_items_are_drafted_after_the_ones_they_need(described):
    session, elements, _model = described
    plan = _propose(session)
    warn, watch = _content(session, plan)["items"]
    assert watch["waiting"] and watch["needs"] == [1]
    context = PersonalizationListingContext()
    with pytest.raises(HTTPException):  # nothing is drafted before the plan is accepted
        plans.draft_item(session, context, ADMINISTRATOR, warn["id"])
    plans.accept_plan(session, plan)
    with pytest.raises(HTTPException):
        plans.draft_item(session, context, ADMINISTRATOR, watch["id"])
    assert plans.draft_item(session, context, ADMINISTRATOR, warn["id"]) == f"/action/create?personalizationDraft={warn['id']}"
    assert not elements.stored


def test_an_unknown_field_marks_the_item(described):
    session, _elements, language_model = described
    language_model.items = [{"key": "a", "element_type_key": "action", "title": "A", "instruction": "bad",
                             "uses": [{"model": "order", "fields": ["invented"]}]}]
    plan = _propose(session)
    item = _content(session, plan)["items"][0]
    assert item["problems"] == ["order.invented"]
    plans.change_item(session, ADMINISTRATOR, item["id"], "still bad", remove=False)
    plans.accept_plan(session, plan)
    with pytest.raises(HTTPException):  # the draft is checked again
        plans.draft_item(session, PersonalizationListingContext(), ADMINISTRATOR, item["id"])
    assert _content(session, plan)["items"][0]["problems"] == ["order.invented"]


def test_a_partly_saved_plan_is_incomplete_and_rolls_back(described):
    session, elements, language_model = described
    plan = _propose(session)
    plans.accept_plan(session, plan)
    warn = _content(session, plan)["items"][0]
    _save(session, elements, warn["id"], "action-1")
    content = _content(session, plan)
    assert content["incomplete"] and (content["saved_count"], content["total_count"]) == (1, 2)
    assert content["without_effect"] == [{"saved": "Warn", "missing": "Watch"}]
    assert elements.completed == ["action-1"]

    elements.stored["action-1"] = {"name": "changed"}
    [step] = plans.plan_roll_back_steps(session, PersonalizationListingContext(), plan)
    assert step.reason

    elements.stored["action-1"] = {"name": "action-1"}
    report = plans.roll_back_plan(session, PersonalizationListingContext(), plan)
    assert report == [{"title": "Warn", "deleted": True, "reason": ""}]
    assert not elements.stored and plans.open_plans_of_user(session, ADMINISTRATOR) == []


def test_a_new_plan_replaces_the_old_one_and_names_what_is_saved(described):
    session, elements, language_model = described
    plan = _propose(session)
    plans.accept_plan(session, plan)
    _save(session, elements, _content(session, plan)["items"][0]["id"], "action-1")
    new_plan = _propose(session, replaced=plan.id)
    assert [open_plan.id for open_plan in plans.open_plans_of_user(session, ADMINISTRATOR)] == [new_plan.id]
    assert "do not propose again: Warn" in language_model.instructions
    assert "action-1" in elements.stored


def test_a_plan_is_discarded_only_while_nothing_is_saved(described):
    session, elements, _model = described
    plans.discard_plan(session, _propose(session))
    assert not plans.open_plans_of_user(session, ADMINISTRATOR)

    plan = _propose(session)
    plans.accept_plan(session, plan)
    _save(session, elements, _content(session, plan)["items"][0]["id"], "action-1")
    with pytest.raises(HTTPException):
        plans.discard_plan(session, plan)
    assert [open_plan.id for open_plan in plans.open_plans_of_user(session, ADMINISTRATOR)] == [plan.id]


def test_only_its_administrator_reads_a_plan(described):
    session, _elements, _model = described
    plan = _propose(session)
    with pytest.raises(HTTPException):
        plans.read_plan_of_user(session, plan.id, "someone else")


def test_a_plan_with_unknown_names_is_asked_for_once_more():
    answers = [plans.ProposedPlan(items=[plans.ProposedPlanItem(
        key="one", element_type_key="rules", title="One", instruction="Do it",
        uses=[plans.ModelFieldsNamed(model="nowhere")])]), plans.ProposedPlan()]
    asked = []

    class _Model:
        def answer_structured(self, instructions, request_text, answer_schema):
            asked.append(instructions)
            return answers[len(asked) - 1]

    assert plans._ask_for_a_plan(_Model(), "Plan it", "request", {}) is answers[1]
    assert "nowhere" in asked[1]
