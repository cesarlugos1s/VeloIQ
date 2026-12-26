"""The cause-effect map of one model or module: what changes its behaviour, data and access on
the left, what changes its User Interface on the right.
"""
from __future__ import annotations

import textwrap
from typing import Optional

import networkx
from pandas import DataFrame

from veloiq_framework.access.registry import get_modules
from veloiq_framework.personalization_console.build_personalization_scope import UNDECLARED_MODULE_GROUP, scope_keys
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
    list_readable_personalization_element_types,
)
from veloiq_framework.personalization_console.personalization_element_provider import (
    PersonalizationLane,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console.personalization_element_scopes import scopes_of_element
from veloiq_framework.utils.i18n_utils import _
from veloiq_framework.utils.views_utils import (
    JM_CHART_COLORWAY,
    add_nodes_to_cause_effect_elements,
    plot_cause_effect_chart,
)

_CENTRE_NODE = "centre"
#: Colour of the chosen model or module, which belongs to no module group.
_CENTRE_COLOR = "#8c8c8c"
#: Columns of the chart, left to right: element types and module groups on each side of the centre.
_LEFT_TYPES, _LEFT_GROUPS, _CENTRE, _RIGHT_GROUPS, _RIGHT_TYPES = range(1, 6)


def _group_node_key(on_the_right: bool, module_group: str) -> str:
    """The node of a module group on one side of the map."""
    return f"group:{'right' if on_the_right else 'left'}:{module_group}"


#: Vertical room, in pixels, of an element type node with its label, and between two module groups.
_NODE_ROW_HEIGHT, _GROUP_GAP = 90, 16
#: Horizontal position of each column, as a distance from the centre, and the room beyond the outermost one.
_GROUP_DISTANCE, _TYPE_DISTANCE, _LABEL_ROOM = 1.0, 2.0, 0.5
#: Characters a label has on one line before it wraps.
_LABEL_WIDTH = 22
_MINIMUM_CHART_HEIGHT = 300
_CHART_MARGIN_HEIGHT = 60


def _wrapped_label(text: str) -> str:
    """*text* broken into lines of at most ``_LABEL_WIDTH`` characters, as the chart writes line breaks."""
    return "<br>".join(textwrap.wrap(text, _LABEL_WIDTH)) or text


# spec: group-personalization-element-types-by-module-group :: Readable spacing on the map
def _spread_out_the_map(graph: networkx.Graph, columns: dict[int, list[dict]]) -> int:
    """Give every node its own room and return the chart's height.

    Each element type has its own row, and a module group sits in the middle of the rows of its types.
    """
    tallest_side = 0
    for side, group_column, type_column in ((-1, _LEFT_GROUPS, _LEFT_TYPES), (1, _RIGHT_GROUPS, _RIGHT_TYPES)):
        types_of_group = {group[0]: [node[0] for node in columns[type_column] if node[1] == group[0]]
                          for group in columns[group_column]}
        side_height = (sum(len(keys) for keys in types_of_group.values()) * _NODE_ROW_HEIGHT
                       + _GROUP_GAP * max(0, len(types_of_group) - 1))
        top = side_height / 2
        for group_key, type_keys in types_of_group.items():
            group_height = len(type_keys) * _NODE_ROW_HEIGHT
            graph.nodes[group_key]["position_xy"] = [side * _GROUP_DISTANCE, top - group_height / 2]
            for type_key in type_keys:
                graph.nodes[type_key]["position_xy"] = [side * _TYPE_DISTANCE, top - _NODE_ROW_HEIGHT / 2]
                top -= _NODE_ROW_HEIGHT
            top -= _GROUP_GAP
        tallest_side = max(tallest_side, side_height)
    graph.nodes[_CENTRE_NODE]["position_xy"] = [0, 0]
    for key in graph.nodes:
        graph.nodes[key]["label"] = _wrapped_label(str(graph.nodes[key].get("label", "")))
    return max(_MINIMUM_CHART_HEIGHT, tallest_side + _CHART_MARGIN_HEIGHT)


class _ChartTitle:
    """What the chart needs of the thing it is drawn for: its title."""

    def __init__(self, title: str):
        self._title = title

    def dc_title(self) -> str:
        return self._title


# spec: group-personalization-element-types-by-module-group :: One color for each module group on the map
def _colors_of_module_groups(module_groups: list[str]) -> dict[str, str]:
    """A colour of the chart palette for each module group, repeating when there are more groups than colours."""
    return {module_group: JM_CHART_COLORWAY[position % len(JM_CHART_COLORWAY)]
            for position, module_group in enumerate(dict.fromkeys(module_groups))}


def _node(key: str, parent_key: Optional[str], title: str, url: str, symbol: str, size: int, color: str) -> dict:
    return {
        0: key, 1: parent_key, "dc_title": title, "url": url, "progress": 0, "color": color,
        "marker_dict": {"marker_symbol": symbol, "marker_size": size, "marker_line_width": 2},
    }


# spec: map-personalizations-of-a-model-or-module :: Personalization map
# spec: group-personalization-element-types-by-module-group :: Two levels on each side of the map
def build_personalization_map(context: PersonalizationListingContext, title: str,
                              model_name: Optional[str] = None, module_key: Optional[str] = None) -> dict:
    """Return ``{"html": the chart, "nodes": [...]}``.

    ``nodes`` lists the chart's nodes in the order of its points, so the page
    knows which list to open when an element type node is clicked.

    :param title: Translated name of the model or module in the centre.
    """
    access = PersonalizationReadAccess(context)
    wanted_scopes = set(scope_keys(model_name, module_key if module_key in get_modules() else None))
    columns: dict[int, list[dict]] = {column: [] for column in range(_LEFT_TYPES, _RIGHT_TYPES + 1)}
    columns[_CENTRE].append(_node(_CENTRE_NODE, None, title, "", "square", 55, _CENTRE_COLOR))
    shown = []
    readable_types = list_readable_personalization_element_types(context, access)
    # Taken from every readable type, not only those shown, so a group keeps its colour on every model and module.
    color_of_group = _colors_of_module_groups([element_type.provider.module_group for element_type in readable_types])
    for element_type in readable_types:
        elements = [element for element in element_type.elements
                    if wanted_scopes & set(scopes_of_element(element_type, element))]
        # A type with no element says nothing on the map; Explore is where one is added.
        # spec: group-personalization-element-types-by-module-group :: No empty types on the map
        if elements:
            shown.append((element_type, elements))
    # One node for each module group on each side, with the number of its elements on that side.
    group_order = list(dict.fromkeys(element_type.provider.module_group for element_type, _elements in shown))
    shown.sort(key=lambda entry: group_order.index(entry[0].provider.module_group))
    elements_of_group_side: dict[tuple, int] = {}
    for element_type, elements in shown:
        key = (element_type.provider.lane == PersonalizationLane.USER_INTERFACE, element_type.provider.module_group)
        elements_of_group_side[key] = elements_of_group_side.get(key, 0) + len(elements)
    for (on_the_right, module_group), count in elements_of_group_side.items():
        columns[_RIGHT_GROUPS if on_the_right else _LEFT_GROUPS].append(_node(
            _group_node_key(on_the_right, module_group), _CENTRE_NODE,
            f"{_(module_group or UNDECLARED_MODULE_GROUP)} ({count})", "", "hexagon", 45,
            color_of_group[module_group]))
    for element_type, elements in shown:
        provider = element_type.provider
        on_the_right = provider.lane == PersonalizationLane.USER_INTERFACE
        type_column = _RIGHT_TYPES if on_the_right else _LEFT_TYPES
        columns[type_column].append(_node(
            provider.element_type_key, _group_node_key(on_the_right, provider.module_group),
            f"{_(provider.label)} ({len(elements)})", "", "circle", 40,
            color_of_group[provider.module_group]))
    graph = networkx.Graph()
    tallest_column = max(len(nodes) for nodes in columns.values())
    # The centre column first, so every other node's parent already exists.
    drawing_order = (_CENTRE, _LEFT_GROUPS, _RIGHT_GROUPS, _LEFT_TYPES, _RIGHT_TYPES)
    for column in drawing_order:
        if columns[column]:
            add_nodes_to_cause_effect_elements(
                DataFrame(columns[column], columns=[0, 1, "dc_title", "url", "progress", "color", "marker_dict"]),
                graph, _RIGHT_TYPES, column, tallest_column, orientation="left to right")
    chart_height = _spread_out_the_map(graph, columns)
    chart_html = plot_cause_effect_chart(
        None, _ChartTitle(title), graph, edge_labels=[], plot_title="",
        # Also keeps the lines from taking a node's click; no node here has an address to open.
        render_plot=False, navigate_on_click=True, show_colorbar=False,
        height=chart_height, x_range=[-(_TYPE_DISTANCE + _LABEL_ROOM), _TYPE_DISTANCE + _LABEL_ROOM])
    type_column_nodes = {node[0] for column in (_LEFT_TYPES, _RIGHT_TYPES) for node in columns[column]}
    return {
        "html": chart_html,
        "nodes": [
            {"element_type_key": node[0] if node[0] in type_column_nodes else None}
            for column in drawing_order for node in columns[column]
        ],
    }
