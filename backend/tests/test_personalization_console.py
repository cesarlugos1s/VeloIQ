"""The Personalization Console's provider registry, access filtering, scopes, resources and map."""
import configparser
import json
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from veloiq_framework.access import registry
from veloiq_framework.extension import VeloIQExtension
from veloiq_framework.personalization_console import (
    PersonalizationElement,
    PersonalizationElementProvider,
    PersonalizationLane,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console import build_personalization_map as map_builder
from veloiq_framework.personalization_console import filter_personalization_elements_by_access as access_filter
from veloiq_framework.personalization_console import answer_questions_about_personalizations as answering
from veloiq_framework.personalization_console import list_personalization_inventory as inventory
from veloiq_framework.personalization_console import manage_personalization_plans as plans
from veloiq_framework.personalization_console import register_personalization_element_providers as registration
from veloiq_framework.personalization_console import veloiq_personalization_element_providers as veloiq_providers
from veloiq_framework.personalization_console.personalization_element_scopes import scopes_of_element
from veloiq_framework.utils.views_utils import JM_CHART_COLORWAY


def _provider(type_key, elements, **options):
    return PersonalizationElementProvider(
        type_key, type_key, options.pop("lane", PersonalizationLane.BEHAVIOUR),
        lambda context: list(elements), **options)


def _failing_provider(context):
    raise RuntimeError("broken provider")


class _SampleExtension(VeloIQExtension):
    name = "sample"
    personalization_element_providers = [
        _provider("rules", [PersonalizationElement("1", "Secret rule", model_names=("secret",)),
                            PersonalizationElement("2", "Open rule", model_names=("open",)),
                            PersonalizationElement("3", "Shared rule", model_names=("open", "secret")),
                            PersonalizationElement("4", "Old rule", model_names=("removed",))],
                  build_creation_url=lambda model_name, module_name: f"/rules/create?model={model_name}"),
        _provider("policies", [PersonalizationElement("1", "Policy")], administrators_only=True),
        PersonalizationElementProvider("broken", "broken", PersonalizationLane.BEHAVIOUR, _failing_provider),
        # A key VeloIQ already registered.
        _provider("veloiq_portals", []),
    ]


class _StubAccess:
    """Read access of a user who may not read the ``secret`` model."""

    def __init__(self, is_administrator):
        self.is_administrator = is_administrator

    def can_read_model(self, table_name):
        return self.is_administrator or table_name != "secret"

    def can_read_module(self, module_key):
        return True

    def is_licensed(self, module_name, source_name):
        return module_name != "unlicensed"

    def is_write_allowed(self, module_name, source_name):
        return module_name != "in_grace_period"


@pytest.fixture
def sample_extension(monkeypatch):
    monkeypatch.setattr(registry, "get_extensions", lambda: [_SampleExtension()])
    monkeypatch.setattr(access_filter, "table_names_by_model_name", lambda: {"open": "open", "secret": "secret"})
    monkeypatch.setattr(veloiq_providers, "VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS",
                        (_provider("veloiq_portals", [], administrators_only=True),))


def _listed(is_administrator):
    element_types = access_filter.list_readable_personalization_element_types(
        PersonalizationListingContext(), _StubAccess(is_administrator))
    return {element_type.provider.element_type_key: element_type for element_type in element_types}


def test_duplicate_type_keys_are_skipped(sample_extension):
    keys = [registered.provider.element_type_key
            for registered in registration.collect_personalization_element_providers()]
    assert keys == ["veloiq_portals", "rules", "policies", "broken"]


def test_a_non_administrator_sees_only_what_they_can_read(sample_extension):
    listed = _listed(is_administrator=False)
    assert [element.element.name for element in listed["rules"].elements] == ["Open rule"]
    assert "policies" not in listed and "veloiq_portals" not in listed
    assert not listed["rules"].can_add


def test_an_administrator_sees_everything_and_may_add(sample_extension):
    listed = _listed(is_administrator=True)
    assert len(listed["rules"].elements) == 4
    assert listed["rules"].can_add
    assert [element.needs_attention for element in listed["rules"].elements] == [False, False, False, True]


def test_a_failing_provider_does_not_hide_the_others(sample_extension):
    listed = _listed(is_administrator=True)
    assert listed["broken"].could_not_be_listed
    assert not listed["rules"].could_not_be_listed


@pytest.mark.parametrize("licensed_module, visible, can_add", [
    ("unlicensed", False, False), ("in_grace_period", True, False), ("", True, True),
])
def test_licence_hides_types_and_add_controls(monkeypatch, licensed_module, visible, can_add):
    monkeypatch.setattr(veloiq_providers, "VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS",
                        (_provider("licensed", [], licensed_module=licensed_module,
                                   build_creation_url=lambda model_name, module_name: "/create"),))
    monkeypatch.setattr(registry, "get_extensions", lambda: [])
    listed = _listed(is_administrator=True)
    assert ("licensed" in listed) == visible
    if visible:
        assert listed["licensed"].can_add == can_add


def test_scopes_count_a_shared_element_once_in_its_module(sample_extension, monkeypatch):
    from veloiq_framework.personalization_console import personalization_element_scopes
    monkeypatch.setattr(personalization_element_scopes, "module_key_for_model",
                        lambda table_name: {"open": "host:sales", "secret": "host:sales"}.get(table_name))
    element_type = _listed(is_administrator=True)["rules"]
    shared = element_type.elements[2]
    assert scopes_of_element(element_type, shared) == ["model:open", "model:secret", "module_models:host:sales"]
    removed = element_type.elements[3]
    assert scopes_of_element(element_type, removed) == ["model:removed", "needs_attention"]


def test_records_of_a_model_are_listed_on_it_without_leaving_the_whole_application(monkeypatch):
    from veloiq_framework.personalization_console import personalization_element_scopes
    from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
        ReadablePersonalizationElement, ReadablePersonalizationElementType)
    monkeypatch.setattr(personalization_element_scopes, "module_key_for_model",
                        lambda table_name: {"open": "host:sales", "rule": "host:rules"}.get(table_name))
    element_type = ReadablePersonalizationElementType(_provider("rules", [], record_model_name="rule"))

    alerting = ReadablePersonalizationElement(PersonalizationElement("1", "Alerting"), ["open"], [])
    assert scopes_of_element(element_type, alerting) == [
        "model:open", "model:rule", "module_models:host:sales", "module_models:host:rules"]
    unattached = ReadablePersonalizationElement(PersonalizationElement("2", "Unattached"), [], [])
    assert scopes_of_element(element_type, unattached) == ["model:rule", "module_models:host:rules", "application"]


def test_veloiq_providers_read_the_stored_configurations(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "search.json").write_text(json.dumps({"models": ["customer"], "fields": []}))
    (tmp_path / "views_preferences.json").write_text(json.dumps({"user:all": {
        "__dashboard__": {"tabs": [{"name": "Sales", "module": "sales", "cells": [{"id": "a", "model": "customer"}]}]},
        "customer": {"views": {"recent": {}}},
        "dashboard:customer": {"views": {"cell view": {}}},
    }}))
    context = PersonalizationListingContext()
    assert [element.name for element in veloiq_providers._list_dashboard_cells(context)] == ["Sales • customer"]
    assert [element.name for element in veloiq_providers._list_saved_views(context)] == ["customer • recent"]
    assert [element.name for element in veloiq_providers._list_global_search_entries(context)] == ["customer"]


def test_the_console_is_served_by_an_application(client, auth):
    scope = client.get("/api/veloiq/personalization-console/scope", headers=auth).json()
    assert {group["element_type_key"] for group in scope["groups"]} >= {
        "veloiq_dashboard_cells", "veloiq_saved_views", "veloiq_role_access_policies"}
    assert not any(group["could_not_be_listed"] for group in scope["groups"])
    assert client.get("/api/veloiq_personalization_elements", headers=auth).status_code == 200
    coverage = client.get("/api/veloiq_personalization_coverage", params={"_start": 0, "_end": 5}, headers=auth)
    assert coverage.status_code == 200 and coverage.json()
    model_name = coverage.json()[0]["model"]
    chart = client.get("/api/veloiq/personalization-console/map", params={"model": model_name}, headers=auth)
    assert chart.status_code == 200 and "plotly" in chart.json()["html"].lower()
    assert any(node["element_type_key"] == "veloiq_saved_views" for node in chart.json()["nodes"])


def test_a_list_of_one_type_runs_only_its_provider(sample_extension):
    listed = access_filter.list_readable_personalization_element_types(
        PersonalizationListingContext(), _StubAccess(True), {"rules"})
    assert [element_type.provider.element_type_key for element_type in listed] == ["rules"]


def test_modules_of_the_same_name_are_one_entry(monkeypatch):
    from types import SimpleNamespace

    from veloiq_framework.personalization_console import build_personalization_scope as scope_builder

    modules = {"one:journey": SimpleNamespace(name="journey", models=()),
               "two:journey": SimpleNamespace(name="journey", models=("step",))}
    monkeypatch.setattr(registry, "get_modules", lambda: modules)
    monkeypatch.setattr(scope_builder, "get_modules", lambda: modules)
    [entry] = scope_builder.readable_modules_and_models(_StubAccess(True))
    assert (entry["key"], entry["models"]) == ("two:journey", ["step"])


def test_the_map_colours_element_types_like_their_module_group(monkeypatch):
    def element_type(type_key, module_group, lane, elements):
        return SimpleNamespace(elements=elements, provider=SimpleNamespace(
            element_type_key=type_key, label=type_key, module_group=module_group, lane=lane))

    element_types = [
        element_type("actions", "first", PersonalizationLane.BEHAVIOUR, ["a"]),
        element_type("unused", "second", PersonalizationLane.BEHAVIOUR, []),
        element_type("rules", "third", PersonalizationLane.BEHAVIOUR, ["b"]),
        element_type("views", "first", PersonalizationLane.USER_INTERFACE, ["c"]),
    ]
    graphs = []
    monkeypatch.setattr(map_builder, "list_readable_personalization_element_types", lambda *_: element_types)
    monkeypatch.setattr(map_builder, "scopes_of_element", lambda *_: map_builder.scope_keys("open", None))
    monkeypatch.setattr(map_builder, "plot_cause_effect_chart",
                        lambda _self, _entity, graph, **_options: graphs.append(graph) or "")

    map_builder.build_personalization_map(PersonalizationListingContext(), "Open", model_name="open")

    colors = dict(graphs[0].nodes(data="color"))
    first, second, third = JM_CHART_COLORWAY[:3]
    assert colors["actions"] == colors["views"] == colors["group:bottom:first"] == colors["group:top:first"] == first
    # A group with nothing to show keeps its place in the palette, so the others do not change between models.
    assert colors["rules"] == colors["group:bottom:third"] == third != second
    assert colors["centre"] not in (first, third)


def test_the_map_is_drawn_from_top_to_bottom_with_the_user_interface_on_top(monkeypatch):
    def element_type(type_key, module_group, lane):
        return SimpleNamespace(elements=["a"], provider=SimpleNamespace(
            element_type_key=type_key, label=type_key, module_group=module_group, lane=lane))

    element_types = [element_type(f"rules{number}", "behaviour", PersonalizationLane.BEHAVIOUR) for number in range(3)]
    element_types.append(element_type("views", "interface", PersonalizationLane.USER_INTERFACE))
    graphs = []
    monkeypatch.setattr(map_builder, "list_readable_personalization_element_types", lambda *_: element_types)
    monkeypatch.setattr(map_builder, "scopes_of_element", lambda *_: map_builder.scope_keys("open", None))
    monkeypatch.setattr(map_builder, "plot_cause_effect_chart",
                        lambda _self, _entity, graph, **_options: graphs.append(graph) or "")

    result = map_builder.build_personalization_map(PersonalizationListingContext(), "Open", model_name="open")

    positions = dict(graphs[0].nodes(data="position_xy"))
    heights = [positions[key][1] for key in ("views", "group:top:interface", "centre", "group:bottom:behaviour", "rules0")]
    assert heights == sorted(heights, reverse=True) and len(set(heights)) == len(heights)
    assert len({tuple(position) for position in positions.values()}) == len(positions)
    assert result["width"] > positions["rules2"][0] - positions["rules0"][0]


# ── Ask a question ──────────────────────────────────────────────────────────

class _StubLanguageModel:
    def __init__(self, failure=None):
        self.failure = failure
        self.calls = []

    def answer_structured(self, instructions, request_text, answer_schema):
        self.calls.append((instructions, request_text))
        if self.failure:
            raise self.failure
        return answer_schema(answer="One rule checks it.")


def _ask(monkeypatch, language_model, is_administrator=False, **scope):
    monkeypatch.setattr(plans, "find_personalization_language_model", lambda: language_model)
    for module in (answering, inventory):
        monkeypatch.setattr(module, "PersonalizationReadAccess", lambda context: _StubAccess(is_administrator))
    return answering.answer_question_about_personalizations(PersonalizationListingContext(), "What happens?", **scope)


def test_a_question_is_answered_with_one_call_that_receives_only_readable_elements(sample_extension, monkeypatch):
    language_model = _StubLanguageModel()
    assert _ask(monkeypatch, language_model, model_name="open") == "One rule checks it."
    [(instructions, question)] = language_model.calls
    assert question == "What happens?"
    assert "Open rule" in instructions and "Secret rule" not in instructions and "Shared rule" not in instructions
    assert '["broken"]' in instructions


@pytest.mark.parametrize("language_model, scope, status", [
    (None, {"model_name": "open"}, 404),
    (_StubLanguageModel(), {"model_name": "secret"}, 404),
    (_StubLanguageModel(), {"module_name": "nowhere"}, 404),
    (_StubLanguageModel(failure=ConnectionError("offline")), {"model_name": "open"}, 502),
])
def test_a_question_that_cannot_be_answered(sample_extension, monkeypatch, language_model, scope, status):
    with pytest.raises(HTTPException) as refused:
        _ask(monkeypatch, language_model, **scope)
    assert refused.value.status_code == status
    if status != 502 and language_model is not None:
        assert language_model.calls == []


def test_without_a_language_model_no_question_box_is_offered(client, auth):
    address = "/api/veloiq/personalization-console"
    assert client.get(f"{address}/scope", headers=auth).json()["can_ask_questions"] is False
    assert client.post(f"{address}/question", headers=auth, json={"question": "?", "model": "x"}).status_code == 404


def test_the_whole_application_is_asked_with_every_readable_element_and_its_details(monkeypatch):
    asked_keys = []

    def describe(context, element_keys):
        asked_keys.extend(element_keys)
        return {"1": "stock above maximum"}

    def fail(context, element_keys):
        raise RuntimeError("cannot describe")

    class Extension(VeloIQExtension):
        name = "described"
        personalization_element_providers = [
            _provider("alerts", [PersonalizationElement("1", "Excess"), PersonalizationElement("2", "Hidden", model_names=("secret",))],
                      describe_personalization_elements=describe),
            _provider("failing", [PersonalizationElement("3", "Other")], describe_personalization_elements=fail),
        ]

    monkeypatch.setattr(registry, "get_extensions", lambda: [Extension()])
    monkeypatch.setattr(access_filter, "table_names_by_model_name", lambda: {"secret": "secret"})
    monkeypatch.setattr(veloiq_providers, "VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS", ())
    language_model = _StubLanguageModel()
    _ask(monkeypatch, language_model)
    [(instructions, _question)] = language_model.calls
    assert asked_keys == ["1"]
    assert "stock above maximum" in instructions and "Other" in instructions and "Hidden" not in instructions
    assert 'because of a failure: ["failing"]' in instructions


def test_details_of_the_largest_types_are_left_out_of_an_inventory_over_the_size_limit(monkeypatch):
    elements = [{"type": "large", "name": "a", "details": "x" * 500}, {"type": "small", "name": "b", "details": "kept"}]
    config = configparser.ConfigParser()
    config.read_dict({"personalization_console": {"question_inventory_max_characters": "200"}})
    monkeypatch.setattr(answering, "jm_obtain_config", lambda: config)
    assert answering._leave_out_details_over_the_size_limit(elements) == ["large"]
    assert elements == [{"type": "large", "name": "a"}, {"type": "small", "name": "b", "details": "kept"}]


def test_views_cells_and_queries_say_what_they_are_defined_with(tmp_path, monkeypatch):
    from sqlalchemy import literal, select as sql_select

    from veloiq_framework.personalization_console import describe_veloiq_personalizations as describing

    (tmp_path / "views_preferences.json").write_text(json.dumps({"user:all": {
        "__dashboard__": {"tabs": [{"name": "Main", "cells": [{"id": "c1", "model": "task", "col": 3, "view_type": "table"}]}]},
        "task": {"views": {"Open": {"Table": {"filters": {"status": "open"}}}}}}}), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    context = PersonalizationListingContext()
    cell = json.loads(describing.describe_dashboard_cells(context, ["c1"])["c1"])
    assert cell == {"model": "task", "view_type": "table", "tab": "Main"}
    view = json.loads(describing.describe_saved_views(context, ["task:Open"])["task:Open"])
    assert view["settings"]["Table"]["filters"] == {"status": "open"}

    def open_orders(session, user):
        """Orders still open."""
        return sql_select(literal(1)).where(literal("open") == "open")

    named_query = SimpleNamespace(name="open_orders", label="Open orders", query_factory=open_orders, fields=[],
                                  default_sort=None, primary_model=SimpleNamespace(__tablename__="order"))
    monkeypatch.setattr("veloiq_framework.queries.get_all_named_queries", lambda: [named_query])
    text = json.loads(describing.describe_named_queries(context, ["open_orders"])["open_orders"])
    assert text["description"] == "Orders still open." and "'open'" in text["statement"]


def test_role_access_details_are_only_for_administrators():
    from veloiq_framework.personalization_console import describe_veloiq_personalizations as describing

    viewer = PersonalizationListingContext(user={"sub": "1", "roles": ["Viewer"]})
    assert describing.describe_role_access_policies(viewer, ["1"]) == {}
