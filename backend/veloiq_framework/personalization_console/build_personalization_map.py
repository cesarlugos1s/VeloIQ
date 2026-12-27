"""The cause-effect map of one model or module: what changes its User Interface at the top,
what changes its behaviour, data and access at the bottom.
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
#: Levels of the chart, top to bottom: element types and module groups on each side of the centre.
_TOP_TYPES, _TOP_GROUPS, _CENTRE, _BOTTOM_GROUPS, _BOTTOM_TYPES = range(1, 6)


def _group_node_key(on_top: bool, module_group: str) -> str:
    """The node of a module group above or below the centre."""
    return f"group:{'top' if on_top else 'bottom'}:{module_group}"


#: Horizontal room, in pixels, of an element type node with its label, and between two module groups.
_NODE_COLUMN_WIDTH, _GROUP_GAP = 125, 16
#: Room, in pixels, for half a label beside the outermost node.
_SIDE_LABEL_ROOM = 20
#: Half the size, in pixels, of the centre, module group and element type nodes.
_CENTRE_RADIUS, _GROUP_RADIUS, _TYPE_RADIUS = 28, 22, 20
#: Height, in pixels, of one line of a label, and the free space kept around a label.
_LABEL_LINE_HEIGHT, _LABEL_CLEARANCE = 16, 8
#: Room, in pixels, below the lowest node.
_BOTTOM_ROOM = 35
#: Characters a label has on one line before it wraps.
_LABEL_WIDTH = 18
#: Height, in pixels, the cause and effect chart keeps for its margins.
_CHART_MARGIN_HEIGHT = 60


def _wrapped_label(text: str) -> str:
    """*text* broken into lines of at most ``_LABEL_WIDTH`` characters, as the chart writes line breaks."""
    return "<br>".join(textwrap.wrap(text, _LABEL_WIDTH)) or text


def _label_room(graph: networkx.Graph, node_keys: list[str]) -> int:
    """Height needed by the tallest label of *node_keys*; a label is drawn above its node."""
    lines = max((graph.nodes[key]["label"].count("<br>") + 1 for key in node_keys), default=0)
    return lines * _LABEL_LINE_HEIGHT + _LABEL_CLEARANCE


# spec: group-personalization-element-types-by-module-group :: Readable spacing on the map
def _spread_out_the_map(graph: networkx.Graph, levels: dict[int, list[dict]]) -> tuple[int, list[int]]:
    """Give every node its own room and return the chart's width and vertical range.

    Each element type has its own column, and a module group sits in the middle of the columns of its types.
    The element types of one side share a height, and each level is only as far as the labels between need.
    """
    for key in graph.nodes:
        graph.nodes[key]["label"] = _wrapped_label(str(graph.nodes[key].get("label", "")))
    widest_side = 0
    for side, group_level, type_level in ((1, _TOP_GROUPS, _TOP_TYPES), (-1, _BOTTOM_GROUPS, _BOTTOM_TYPES)):
        group_keys = [node[0] for node in levels[group_level]]
        types_of_group = {group_key: [node[0] for node in levels[type_level] if node[1] == group_key]
                          for group_key in group_keys}
        type_keys_of_side = [node[0] for node in levels[type_level]]
        # Above the centre its own label lies next to it; below, the labels of the module groups do.
        group_distance = _CENTRE_RADIUS + _GROUP_RADIUS + _label_room(
            graph, [_CENTRE_NODE] if side > 0 else group_keys)
        type_distance = group_distance + _GROUP_RADIUS + _TYPE_RADIUS + _label_room(
            graph, group_keys if side > 0 else type_keys_of_side)
        side_width = (len(type_keys_of_side) * _NODE_COLUMN_WIDTH + _GROUP_GAP * max(0, len(group_keys) - 1))
        left = -side_width / 2
        for group_key, type_keys in types_of_group.items():
            group_width = len(type_keys) * _NODE_COLUMN_WIDTH
            graph.nodes[group_key]["position_xy"] = [left + group_width / 2, side * group_distance]
            for type_key in type_keys:
                graph.nodes[type_key]["position_xy"] = [left + _NODE_COLUMN_WIDTH / 2, side * type_distance]
                left += _NODE_COLUMN_WIDTH
            left += _GROUP_GAP
        widest_side = max(widest_side, side_width)
    graph.nodes[_CENTRE_NODE]["position_xy"] = [0, 0]
    # Only as tall as the levels drawn: a side with nothing on it takes no height.
    highest = max(graph.nodes, key=lambda key: graph.nodes[key]["position_xy"][1])
    top = graph.nodes[highest]["position_xy"][1] + _CENTRE_RADIUS + _label_room(graph, [highest])
    bottom = min(position[1] for _key, position in graph.nodes(data="position_xy")) - _BOTTOM_ROOM
    return max(widest_side, _NODE_COLUMN_WIDTH) + 2 * _SIDE_LABEL_ROOM, [bottom, top]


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
    """Return ``{"html": the chart, "width": its least width in pixels, "nodes": [...]}``.

    ``nodes`` lists the chart's nodes in the order of its points, so the page
    knows which list to open when an element type node is clicked.

    :param title: Translated name of the model or module in the centre.
    """
    access = PersonalizationReadAccess(context)
    wanted_scopes = set(scope_keys(model_name, module_key if module_key in get_modules() else None))
    levels: dict[int, list[dict]] = {level: [] for level in range(_TOP_TYPES, _BOTTOM_TYPES + 1)}
    levels[_CENTRE].append(_node(_CENTRE_NODE, None, title, "", "square", 55, _CENTRE_COLOR))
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
    for (on_top, module_group), count in elements_of_group_side.items():
        levels[_TOP_GROUPS if on_top else _BOTTOM_GROUPS].append(_node(
            _group_node_key(on_top, module_group), _CENTRE_NODE,
            f"{_(module_group or UNDECLARED_MODULE_GROUP)} ({count})", "", "hexagon", 45,
            color_of_group[module_group]))
    for element_type, elements in shown:
        provider = element_type.provider
        on_top = provider.lane == PersonalizationLane.USER_INTERFACE
        type_level = _TOP_TYPES if on_top else _BOTTOM_TYPES
        levels[type_level].append(_node(
            provider.element_type_key, _group_node_key(on_top, provider.module_group),
            f"{_(provider.label)} ({len(elements)})", "", "circle", 40,
            color_of_group[provider.module_group]))
    graph = networkx.Graph()
    largest_level = max(len(nodes) for nodes in levels.values())
    # The centre level first, so every other node's parent already exists.
    drawing_order = (_CENTRE, _TOP_GROUPS, _BOTTOM_GROUPS, _TOP_TYPES, _BOTTOM_TYPES)
    for level in drawing_order:
        if levels[level]:
            add_nodes_to_cause_effect_elements(
                DataFrame(levels[level], columns=[0, 1, "dc_title", "url", "progress", "color", "marker_dict"]),
                graph, _BOTTOM_TYPES, level, largest_level, orientation="top to bottom")
    chart_width, vertical_range = _spread_out_the_map(graph, levels)
    chart_html = plot_cause_effect_chart(
        None, _ChartTitle(title), graph, edge_labels=[], plot_title="",
        # Also keeps the lines from taking a node's click; no node here has an address to open.
        render_plot=False, navigate_on_click=True, show_colorbar=False,
        # One unit of the vertical range is one pixel.
        height=vertical_range[1] - vertical_range[0] + _CHART_MARGIN_HEIGHT,
        x_range=[-chart_width / 2, chart_width / 2], y_range=vertical_range)
    type_nodes = {node[0] for level in (_TOP_TYPES, _BOTTOM_TYPES) for node in levels[level]}
    return {
        "html": chart_html,
        "width": chart_width,
        "nodes": [
            {"element_type_key": node[0] if node[0] in type_nodes else None}
            for level in drawing_order for node in levels[level]
        ],
    }
