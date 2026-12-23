"""Tables for the pages of the documentation site that list many things: the home page, the changelog and the three traceability views.

The source files stay as they are (the changelog is appended by ``veloiq docs change apply``, the reverse views are written by ``veloiq docs spec index-code``);
this module turns them into markdown tables when the site is staged, so the pages can be scanned by column instead of read as a long bulleted list.
A line that does not have the expected form is kept as it was, below the table.
"""
from __future__ import annotations

import os
import re
from collections import Counter
from dataclasses import dataclass, field

IMPLEMENTED_LABEL, PARTIAL_LABEL, PLANNED_LABEL = "Implemented", "Partial", "Planned"
CHANGELOG_ENTRY_PATTERN = re.compile(r"^-\s+(?P<change>[a-z0-9][a-z0-9-]*)\s+\((?P<date>\d{4}-\d{2}-\d{2})\):\s*(?P<parts>.*)$")
BULLET_PATTERN = re.compile(r"^\s*-\s+(?P<text>.+?)\s*$")
STATUS_BULLET_PATTERN = re.compile(r"^\s*-\s+(?P<element>[a-z0-9-]+/[A-Za-z0-9_.-]+):\s*(?P<label>.+?)\s*$")
CHANGE_KINDS = ("added", "modified", "removed")


@dataclass
class TableLinks:
    """What a table cell can link to: element pages by ``type/name``, changes and epics by name; all relative to the docs folder."""
    elements: dict[str, str] = field(default_factory=dict)
    changes: dict[str, str] = field(default_factory=dict)
    epics: dict[str, str] = field(default_factory=dict)

    def link(self, kind: str, key: str, label: str, page_path: str) -> str:
        target = getattr(self, kind).get(key)
        return f"[{label}]({os.path.relpath(target, os.path.dirname(page_path))})" if target else label


def _cell(text: str) -> str:
    """Text for a table cell: a pipe would end the cell and a line break would end the row."""
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _header in headers) + " |"]
    lines += ["| " + " | ".join(_cell(value) for value in row) + " |" for row in rows]
    return "\n".join(lines)


def _element_link(links: TableLinks, element_key: str, page_path: str) -> str:
    """The element's name as a link to its page; an element with no page (one that was removed) is shown as ``type/name``."""
    if element_key not in links.elements:
        return element_key
    return links.link("elements", element_key, element_key.split("/", 1)[1] if "/" in element_key else element_key, page_path)


def _element_cell(links: TableLinks, element_keys: list[str], page_path: str) -> str:
    """The elements of a change as links, one under the other (a ``<br>`` keeps them in one cell)."""
    return "<br>".join(_element_link(links, key, page_path) for key in element_keys)


def _split_sections(text: str) -> tuple[list[str], list[tuple[str, list[str]]]]:
    """The lines before the first ``## heading`` and the sections ``(heading, lines)`` after it."""
    before: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    for line in text.split("\n"):
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif sections:
            sections[-1][1].append(line)
        else:
            before.append(line)
    return before, sections


# spec: browse-documentation-site-by-module :: Module on pages and tables
def render_home_page(site_name: str, rows: list[tuple[str, int, Counter]], pending_counts: dict[str, int] | None = None,
                     module_rows: list[tuple[str, str, int, int]] | None = None) -> str:
    """The home page: what the specification has, by element type, with how much of it is built.

    :param rows: ``(element type, number of elements, counts by implementation status)``; the counts are empty for a type that is not built.
    :param pending_counts: ``{element type: new elements of pending changes}``; empty leaves the column out.
    :param module_rows: ``(module, element type, applied elements, new pending elements)``; empty leaves the module table out.
    """
    has_status = any(counts for _type, _total, counts in rows)
    headers = ["Element type", "Elements"] + (["Implemented", "Partial", "Planned"] if has_status else [])
    table_rows = [[element_type, str(total)] + ([str(counts.get(IMPLEMENTED_LABEL, 0)) if counts else "", str(counts.get(PARTIAL_LABEL, 0)) if counts else "",
                                                str(counts.get(PLANNED_LABEL, 0)) if counts else ""] if has_status else [])
                  for element_type, total, counts in rows]
    if pending_counts:
        headers.append("Pending")
        for table_row, (element_type, _total, _counts) in zip(table_rows, rows):
            table_row.append(str(pending_counts.get(element_type, 0)))
    modules_table = ""
    if module_rows:
        has_pending = any(pending for _module, _type, _applied, pending in module_rows)
        modules_table = "\n## Elements by module\n\n" + _table(
            ["Module", "Element type", "Elements"] + (["Pending"] if has_pending else []),
            [[module, element_type, str(applied)] + ([str(pending)] if has_pending else []) for module, element_type, applied, pending in module_rows]) + "\n"
    return f"# {site_name}\n\nProduct Specification, current state at this version.\n\n" + _table(headers, table_rows) + "\n" + modules_table


def render_changelog_page(changelog_text: str, links: TableLinks, page_path: str) -> str:
    """The changelog: for each version a table with the change, its date and the elements it added, modified and removed."""
    before, sections = _split_sections(changelog_text)
    output = ["\n".join(before).rstrip(), ""]
    for version, lines in sections:
        rows: list[list[str]] = []
        unparsed: list[str] = []
        for line in lines:
            if not line.strip():
                continue
            entry = CHANGELOG_ENTRY_PATTERN.match(line.strip())
            if entry is None:
                unparsed.append(line)
                continue
            by_kind: dict[str, list[str]] = {kind: [] for kind in CHANGE_KINDS}
            for part in (piece.strip() for piece in entry.group("parts").split(";") if piece.strip()):
                kind, _space, names = part.partition(" ")
                if kind in by_kind:
                    by_kind[kind] = [name.strip() for name in names.split(",") if name.strip()]
            rows.append([links.link("changes", entry.group("change"), entry.group("change"), page_path), entry.group("date"),
                         *(_element_cell(links, by_kind[kind], page_path) for kind in CHANGE_KINDS)])
        output += [f"## {version}", ""]
        if rows:
            output += [_table(["Change", "Date", "Added", "Modified", "Removed"], rows), ""]
        output += [*unparsed, ""] if unparsed else []
    return "\n".join(output).rstrip("\n") + "\n"


# spec: browse-documentation-site-by-module :: Module on pages and tables
def render_module_view(text: str, links: TableLinks, page_path: str, element_modules: dict[str, list[str]] | None = None) -> str:
    """The view of the elements by code module: one row for each module and element."""
    return _render_grouped_view(text, links, page_path, "Code module", group_link_kind=None, element_modules=element_modules)


# spec: browse-documentation-site-by-module :: Module on pages and tables
def render_epic_view(text: str, links: TableLinks, page_path: str, element_modules: dict[str, list[str]] | None = None) -> str:
    """The view of the implemented elements by epic: one row for each epic and element."""
    return _render_grouped_view(text, links, page_path, "Epic", group_link_kind="epics", element_modules=element_modules)


def _render_grouped_view(text: str, links: TableLinks, page_path: str, group_header: str, group_link_kind: str | None,
                         element_modules: dict[str, list[str]] | None = None) -> str:
    """One row for each group and element; with modules in the specification, a first column says the element's module, if it has one."""
    before, sections = _split_sections(text)
    rows: list[list[str]] = []
    unparsed: list[str] = []
    for group, lines in sections:
        group_cell = links.link(group_link_kind, group, group, page_path) if group_link_kind else group
        for line in lines:
            bullet = BULLET_PATTERN.match(line)
            if bullet is None:
                if line.strip() and not line.startswith("No specification element"):
                    unparsed.append(line)
                continue
            key = bullet.group("text").strip("`")
            element_type = key.split("/", 1)[0] if "/" in key else ""
            module_cell = [", ".join(element_modules.get(key, []))] if element_modules else []
            rows.append([*module_cell, group_cell, element_type, _element_link(links, key, page_path)])
    intro = "\n".join(line for line in before if line.strip())
    body = _table([*(["Module"] if element_modules else []), group_header, "Element type", "Element"], rows) if rows else "No specification element has code markers yet."
    return f"{intro}\n\n{body}\n" + ("\n" + "\n".join(unparsed) + "\n" if unparsed else "")


def split_status_label(label: str) -> tuple[str, str]:
    """The status a label states and the rest of it: ``Partially implemented: 7 of 11 requirements`` is (Partial, 7 of 11 requirements)."""
    if label.startswith("Planned"):
        return PLANNED_LABEL, label[len("Planned"):].lstrip(", ")
    if label.startswith("Partially implemented"):
        return PARTIAL_LABEL, label[len("Partially implemented"):].lstrip(": ")
    if label.startswith("Implemented"):
        detail = label[len("Implemented"):].strip()
        return IMPLEMENTED_LABEL, detail[len("in "):] if detail.startswith("in ") else detail
    return label, ""


# spec: list-unfinished-elements-apart :: One table for each implementation status
# spec: show-elements-of-pending-changes :: Show pending elements on the status page
# spec: browse-documentation-site-by-module :: Module on pages and tables
# spec: show-pending-changes-in-status-summary :: Count pending elements in the status summary
def render_status_view(text: str, links: TableLinks, page_path: str, pending_rows: list[list[str]] | None = None,
                       pending_total: int = 0, element_modules: dict[str, list[str]] | None = None,
                       missing_by_element: dict[str, list[str]] | None = None) -> str:
    """The implementation status by epic: a summary of the statuses, then one table for each status, with one row for each
    epic and element. ``missing_by_element`` names the requirements or features each partially implemented element misses."""
    before, sections = _split_sections(text)
    rows: list[list[str]] = []
    counts: Counter = Counter()
    seen: set[str] = set()
    row_keys: list[str] = []
    unparsed: list[str] = []
    for epic, lines in sections:
        for line in lines:
            match = STATUS_BULLET_PATTERN.match(line)
            if match is None:
                if line.strip():
                    unparsed.append(line)
                continue
            element_key = match.group("element")
            status, detail = split_status_label(match.group("label"))
            if element_key not in seen:                           # an element in several epics counts once in the summary
                seen.add(element_key)
                counts[status] += 1
            row_keys.append(element_key)
            rows.append([links.link("epics", epic, epic, page_path), element_key.split("/", 1)[0], _element_link(links, element_key, page_path), status, detail])
    intro = "\n".join(line for line in before if line.strip())
    summary_rows = [[label, str(counts.get(label, 0))] for label in (IMPLEMENTED_LABEL, PARTIAL_LABEL, PLANNED_LABEL)]
    if pending_rows:
        summary_rows.append(["Pending, not applied", str(pending_total)])
    # The wrapper tells site_tables.js that the counts get no search, sorting or filters.
    summary = f'<div class="site-summary-table" markdown="1">\n\n{_table(["Status", "Elements"], summary_rows)}\n\n</div>'
    pending_headers = ["Epic", "Element type", "Element", "Change", "Tasks done"]
    if element_modules:
        pending_headers = ["Module", *pending_headers]
        # A pending row names its element as a link: [name](page), after its element type.
        pending_rows = [[", ".join(element_modules.get(f"{row[1]}/{row[2][1:row[2].index(']')]}", [])), *row] for row in pending_rows or []]
    sections = []
    for heading, label in (("Partially implemented", PARTIAL_LABEL), ("Planned", PLANNED_LABEL), ("Implemented", IMPLEMENTED_LABEL), ("", None)):
        # The last group holds a status this page does not know, so that no element is left out.
        selected = [(key, row) for key, row in zip(row_keys, rows)
                    if (row[3] == label if label else row[3] not in (PARTIAL_LABEL, PLANNED_LABEL, IMPLEMENTED_LABEL))]
        if not selected:
            continue
        headers = ["Epic", "Element type", "Element", "Detail"]
        cells = [[*row[:3], row[4]] for _key, row in selected]
        if label == PARTIAL_LABEL:
            headers = [*headers, "Missing"]
            cells = [[*row, "; ".join((missing_by_element or {}).get(key, []))] for (key, _), row in zip(selected, cells)]
        elif label is None:
            headers, cells = ["Epic", "Element type", "Element", "Status", "Detail"], [row for _key, row in selected]
        if element_modules:
            headers = ["Module", *headers]
            cells = [[", ".join(element_modules.get(key, [])), *row] for (key, _), row in zip(selected, cells)]
        sections.append(f"## {heading or 'Other'}\n\n{_table(headers, cells)}")
    if not sections:
        sections.append("No applied element has a status yet; the elements of the pending changes are listed above." if pending_rows else "No element has a status yet.")
    if pending_rows:
        sections.insert(0, "## Pending, not applied\n\n" + _table(pending_headers, pending_rows))
    body = "\n\n".join(sections)
    return f"{intro}\n\n{summary}\n\n{body}\n" + ("\n" + "\n".join(unparsed) + "\n" if unparsed else "")


TABLE_RENDERERS = {
    "implemented-by-module": render_module_view,
    "implemented-by-epic": render_epic_view,
    "implementation-status-by-epic": render_status_view,
}
