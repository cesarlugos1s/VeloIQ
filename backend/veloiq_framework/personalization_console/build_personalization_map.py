"""The cause-effect map of one model or module: what changes its behaviour, data and access on
the left, what changes its User Interface on the right.
"""
from __future__ import annotations

from typing import Iterable, Optional
from urllib.parse import urlencode

import networkx
from pandas import DataFrame

from veloiq_framework.access.registry import get_modules
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
    list_readable_personalization_element_types,
)
from veloiq_framework.personalization_console.build_personalization_scope import scope_keys
from veloiq_framework.personalization_console.personalization_element_provider import (
    PersonalizationLane,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console.personalization_element_scopes import scopes_of_element
from veloiq_framework.utils.data_mgmt_utils import jm_obtain_config
from veloiq_framework.utils.i18n_utils import _
from veloiq_framework.utils.views_utils import add_nodes_to_cause_effect_elements, plot_cause_effect_chart

#: Frontend address of the console, which the "show all" nodes open.
PERSONALIZATION_CONSOLE_ADDRESS = "/personalization-console"
DEFAULT_MAXIMUM_ELEMENT_NODES = 10
_CENTRE_NODE = "centre"
#: Columns of the chart, left to right.
_LEFT_ELEMENTS, _LEFT_TYPES, _CENTRE, _RIGHT_TYPES, _RIGHT_ELEMENTS = range(1, 6)


def _maximum_element_nodes() -> int:
    """How many elements an open type node shows before the "show all" node."""
    try:
        return max(1, jm_obtain_config().getint("personalization_console", "map_maximum_element_nodes",
                                                fallback=DEFAULT_MAXIMUM_ELEMENT_NODES))
    except (TypeError, ValueError):
        return DEFAULT_MAXIMUM_ELEMENT_NODES


class _ChartTitle:
    """What the chart needs of the thing it is drawn for: its title."""

    def __init__(self, title: str):
        self._title = title

    def dc_title(self) -> str:
        return self._title


def _node(key: str, parent_key: Optional[str], title: str, url: str, symbol: str, size: int) -> dict:
    return {
        0: key, 1: parent_key, "dc_title": title, "url": url, "progress": 0, "color": 0,
        "marker_dict": {"marker_symbol": symbol, "marker_size": size, "marker_line_width": 2},
    }


# spec: map-personalizations-of-a-model-or-module :: Personalization map
# spec: map-personalizations-of-a-model-or-module :: Individual elements
# spec: map-personalizations-of-a-model-or-module :: Large groups
def build_personalization_map(context: PersonalizationListingContext, title: str,
                              model_name: Optional[str] = None, module_key: Optional[str] = None,
                              expanded_type_keys: Iterable[str] = ()) -> dict:
    """Return ``{"html": the chart, "nodes": [...]}``.

    ``nodes`` lists the chart's nodes in the order of its points, so the page
    knows which type a clicked type node stands for. A click on an element or
    "show all" node opens its address through the chart itself.

    :param title: Translated name of the model or module in the centre.
    :param expanded_type_keys: The types whose elements are shown as nodes.
    """
    access = PersonalizationReadAccess(context)
    expanded = set(expanded_type_keys)
    wanted_scopes = set(scope_keys(model_name, module_key if module_key in get_modules() else None))
    maximum_nodes = _maximum_element_nodes()
    columns: dict[int, list[dict]] = {column: [] for column in range(1, 6)}
    columns[_CENTRE].append(_node(_CENTRE_NODE, None, title, "", "square", 55))
    for element_type in list_readable_personalization_element_types(context, access):
        elements = [element for element in element_type.elements
                    if wanted_scopes & set(scopes_of_element(element_type, element))]
        # A type with nothing yet is shown when the user can add one here.
        if not elements and not element_type.can_add:
            continue
        provider = element_type.provider
        on_the_right = provider.lane == PersonalizationLane.USER_INTERFACE
        type_column, element_column = (_RIGHT_TYPES, _RIGHT_ELEMENTS) if on_the_right else (_LEFT_TYPES, _LEFT_ELEMENTS)
        columns[type_column].append(_node(
            provider.element_type_key, _CENTRE_NODE, f"{_(provider.label)} ({len(elements)})", "", "circle", 40))
        if provider.element_type_key not in expanded or not elements:
            continue
        for element in elements[:maximum_nodes]:
            columns[element_column].append(_node(
                f"{provider.element_type_key}:{element.element.element_key}", provider.element_type_key,
                element.element.name, element.element.open_url, "diamond", 24))
        if len(elements) > maximum_nodes:
            query = {"view": "explore", "group": provider.element_type_key}
            query.update({"model": model_name} if model_name else {"module": module_key})
            columns[element_column].append(_node(
                f"{provider.element_type_key}:all", provider.element_type_key,
                f"{_('Show all')} ({len(elements)})", f"{PERSONALIZATION_CONSOLE_ADDRESS}?{urlencode(query)}",
                "triangle-right", 24))
    graph = networkx.Graph()
    tallest_column = max(len(nodes) for nodes in columns.values())
    # The centre column first, so every other node's parent already exists.
    drawing_order = (_CENTRE, _LEFT_TYPES, _RIGHT_TYPES, _LEFT_ELEMENTS, _RIGHT_ELEMENTS)
    for column in drawing_order:
        if columns[column]:
            add_nodes_to_cause_effect_elements(
                DataFrame(columns[column], columns=[0, 1, "dc_title", "url", "progress", "color", "marker_dict"]),
                graph, 5, column, tallest_column, orientation="left to right")
    chart_html = plot_cause_effect_chart(
        None, _ChartTitle(title), graph, edge_labels=[], plot_title=_("Personalization map"),
        render_plot=False, navigate_on_click=True, show_colorbar=False)
    type_column_nodes = {node[0] for column in (_LEFT_TYPES, _RIGHT_TYPES) for node in columns[column]}
    return {
        "html": chart_html,
        "nodes": [
            {"element_type_key": node[0] if node[0] in type_column_nodes else None}
            for column in drawing_order for node in columns[column]
        ],
    }
