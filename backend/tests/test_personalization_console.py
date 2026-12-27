"""The Personalization Console's provider registry, access filtering, scopes, resources and map."""
import json
from types import SimpleNamespace

import pytest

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
