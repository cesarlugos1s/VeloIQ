"""Build the documentation site of the Product Specification for one product version (`veloiq docs site build`)."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass, field, replace
from pathlib import Path

from veloiq_framework.documentation_workflow.data_specification_tables import (
    EntityDefinition, find_data_references, find_relation, read_entity_definition,
)
from veloiq_framework.documentation_workflow.workflow_constants import ER_DIAGRAM_LEFT_SYMBOLS, ER_DIAGRAM_RIGHT_SYMBOLS
from veloiq_framework.documentation_workflow.read_framework_entity_definitions import (
    FRAMEWORK_DEFINITIONS_LABEL, list_definition_files_shared_with,
)
from veloiq_framework.documentation_workflow.find_specification_elements_in_modules import find_element_folder, list_element_folders, modules_of_change
from veloiq_framework.documentation_workflow.index_code_markers_for_specifications import implementation_status_label
from veloiq_framework.documentation_workflow.list_changes_of_each_requirement import ChangesOfRequirement, list_changes_of_each_requirement
from veloiq_framework.documentation_workflow.choose_specification_editor_link import (
    build_editor_link, choose_specification_editor, describe_editor_choice, windows_network_path,
)
from veloiq_framework.documentation_workflow.documentation_settings import read_documentation_settings
from veloiq_framework.documentation_workflow.documentation_site_tables import (
    IMPLEMENTED_LABEL, PARTIAL_LABEL, PLANNED_LABEL, TABLE_RENDERERS, TableLinks, render_changelog_page, render_home_page, render_status_view,
)
from veloiq_framework.documentation_workflow.specification_front_matter import split_front_matter
from veloiq_framework.documentation_workflow.workflow_constants import (
    ALL_ELEMENT_TYPES, ARCHIVE_FOLDER_NAME, CHANGELOG_FILE_NAME, CHANGES_FOLDER_NAME, ELEMENT_TYPE_CAPABILITIES,
    DATA_NOT_APPLICABLE_KEY, DATA_REFERENCE_KEYWORD, ELEMENT_TYPE_DATA_MODEL, ELEMENT_TYPE_ENTITY_DEFINITIONS, ELEMENT_TYPE_FEATURES, ELEMENT_TYPE_SINGULAR_LABELS, ENTITY_DEFINITION_FILE_NAME,
    OPENSPEC_FOLDER_NAME, RELATION_REFERENCE_KEYWORD, SPECIFICATION_FILE_NAME, SPECIFICATIONS_FOLDER_NAME,
)

SITE_BUILD_FOLDER_NAME = "documentation-site"
# Where the pages of the framework entities a specification points to are staged.
FRAMEWORK_ENTITY_PAGES_FOLDER_NAME = "framework-entity-definitions"
MERMAID_FENCE_CONFIGURATION = """markdown_extensions:
  - tables
  - admonition
  - md_in_html
  - toc:
      permalink: true
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
"""
METADATA_KEYS_SHOWN = ("type", "capability", "created", "created-in-version", "last-changed", "last-changed-in-version")
# Properties that guide reading stay in view; every other row of the properties table is folded below them.
GUIDING_PROPERTY_NAMES = ("module", "implementation", "capability", "journeys", "user stories", "epic", "change", "technical design", "prerequisite", "requires")
# The search of a site opened from disk needs this shim; bundled so the theme does not load it from the network.
SEARCH_ASSETS_SOURCE_FOLDER = Path(__file__).resolve().parent / "site_search_assets"
SEARCH_ASSETS_FOLDER_NAME = "site-search"
SEARCH_SHIM_FILE_NAME = "iframe-worker-shim.js"
# The theme draws diagrams with this library and loads it from the network unless the site already includes it.
DIAGRAM_ASSETS_SOURCE_FOLDER = Path(__file__).resolve().parent / "site_diagram_assets"
DIAGRAM_ASSETS_FOLDER_NAME = "site-diagrams"
DIAGRAM_LIBRARY_FILE_NAME = "mermaid.min.js"
DIAGRAM_FENCE_PATTERN = re.compile(r"^\s*(```|~~~)\s*mermaid\b", re.MULTILINE)
STATUS_LABEL_SYMBOLS = {"planned": "🕓", "partial": "◐", "implemented": "✅"}


# The script and the style that sort and filter the tables of the list pages (package data), and where they go in the staged site.
TABLE_ASSETS_SOURCE_FOLDER = Path(__file__).resolve().parent / "site_table_assets"
TABLE_ASSETS_FOLDER_NAME = "site-tables"
# The same for the script and the style that collapse and expand the side panels of every page.
PANEL_ASSETS_SOURCE_FOLDER = Path(__file__).resolve().parent / "site_panel_assets"
PANEL_ASSETS_FOLDER_NAME = "site-panels"
REQUIREMENT_HEADING_PREFIX = "### Requirement:"
PENDING_FILE_PATH_NOTE = "Path of the file (copied):"
APPLIED_ELEMENT_EDIT_NOTE = ("Applied specifications change only through a change. The commands below were copied: run them, replacing "
                             "<change-name> with a descriptive kebab-case name, then edit the element in that change.")

# The page of each module that lists the changes it shares with other modules.
MULTI_MODULE_CHANGES_PAGE_NAME = "multi-module-changes"

# The traceability view of the statuses: it also lists the pending elements, and each of its tables can be searched and filtered.
STATUS_VIEW_NAME = "implementation-status-by-epic"

# The status values the indexer writes into the front matter, as the labels the home page counts.
STATUS_LABEL_OF_VALUE = {"implemented": IMPLEMENTED_LABEL, "partial": PARTIAL_LABEL, "planned": PLANNED_LABEL}


def export_openspec_folder_at_tag(project_root: Path, git_tag: str, destination: Path) -> Path:
    """Export the openspec folder as it was at a git tag; return the exported openspec folder."""
    destination.mkdir(parents=True, exist_ok=True)
    archive = subprocess.run(["git", "archive", git_tag, OPENSPEC_FOLDER_NAME], cwd=project_root, capture_output=True)
    if archive.returncode != 0:
        raise RuntimeError(f"git archive {git_tag} failed: {archive.stderr.decode('utf-8', 'replace').strip()}")
    subprocess.run(["tar", "-x", "-C", str(destination)], input=archive.stdout, check=True)
    return destination / OPENSPEC_FOLDER_NAME


ARCHIVE_DATE_PREFIX_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}-")


@dataclass
class LinkTargets:
    """Page paths (relative to the docs folder) that metadata values can link to, by kind and name."""
    elements: dict[str, str] = field(default_factory=dict)
    changes: dict[str, str] = field(default_factory=dict)
    epics: dict[str, str] = field(default_factory=dict)
    stories: dict[str, str] = field(default_factory=dict)
    # Technical design pages, keyed "<change>/<design reference>" (for example "my-change/low-level-design/engine").
    designs: dict[str, str] = field(default_factory=dict)

    def link(self, kind: str, name, page_path: str, label: str | None = None) -> str:
        """Return `name` (or `label`) as a markdown link relative to the page at page_path, or plain text when it has no page."""
        target = getattr(self, kind).get(str(name))
        shown = label if label is not None else name
        if target is None:
            return str(shown)
        return f"[{shown}]({os.path.relpath(target, os.path.dirname(page_path))})"


# spec: keep-element-name-visible-while-reading :: Name bar on element pages
# spec: keep-element-name-visible-while-reading :: Name bar on change pages
# spec: open-specification-in-editor-from-site-page :: Edit button on the page of a pending element
# spec: open-specification-in-editor-from-site-page :: Show the file path when the button is pressed
# spec: edit-specifications-from-the-documentation-site :: Source file of each page
def _pending_edit_button(spec_file: Path, editor_link_template: str | None, at_first_requirement: bool = True) -> str:
    """Return the Edit link that opens a file of a pending change; empty when the site has no editor link.

    A specification file opens at its first requirement, any other file (proposal, epic, story, design, tasks) at its first line.
    """
    if not editor_link_template:
        return ""
    first_line = 1
    if at_first_requirement:
        lines = spec_file.read_text(encoding="utf-8").splitlines()
        first_line = next((number for number, line in enumerate(lines, start=1) if line.startswith(REQUIREMENT_HEADING_PREFIX)), 1)
    link = build_editor_link(editor_link_template, spec_file, first_line)
    shown_paths = [str(spec_file.resolve())]
    windows_path = windows_network_path(spec_file)
    if windows_path:
        shown_paths.append(windows_path)
    # The browser cannot tell whether an editor opened, so pressing the button also copies the path and shows it (see the script).
    return (f'<div class="site-edit-bar"><a class="site-edit-button" href="{html.escape(link)}" '
            f'data-paths="{html.escape(chr(10).join(shown_paths)).replace(chr(10), "&#10;")}">Edit</a>'
            f'<div class="site-edit-note" hidden>{html.escape(PENDING_FILE_PATH_NOTE)}<code></code></div></div>\n\n')


# spec: open-specification-in-editor-from-site-page :: Edit button on the page of an applied element
# spec: edit-specifications-from-the-documentation-site :: Specifications change only through a change
def _applied_edit_button(element_type: str, element_name: str, editor_link_template: str | None) -> str:
    """Return the Edit button that copies the commands starting a change that modifies an applied element; empty without an editor link."""
    if not editor_link_template:
        return ""
    commands = f"veloiq docs change new <change-name>\nveloiq docs element new {element_type} {element_name} --change <change-name>"
    return (f'<div class="site-edit-bar"><button type="button" class="site-edit-button" data-commands="{html.escape(commands).replace(chr(10), "&#10;")}">Edit</button>'
            f'<div class="site-edit-note" hidden>{html.escape(APPLIED_ELEMENT_EDIT_NOTE)}<code></code></div></div>\n\n')


def _page_name_bar(*name_parts: str) -> str:
    """Return the bar that keeps the name of an element page or change page in view, such as `features › name`."""
    return f'<div class="site-page-name-bar">{html.escape(" › ".join(name_parts))}</div>\n\n'


# spec: show-element-title-above-properties-table :: Title above the properties table
# spec: read-specifications-on-documentation-site :: Pages share one layout
def _split_leading_title(body_text: str, element_name: str) -> tuple[str, str]:
    """Return the title heading of an element page and the rest of its text; the element name is the title when the text starts with none."""
    first_line, _, remainder = body_text.lstrip("\n").partition("\n")
    if first_line.startswith("# "):
        return f"{first_line}\n\n", remainder.lstrip("\n")
    return f"# {element_name}\n\n", body_text


def _metadata_table(front_matter: dict, links: LinkTargets, page_path: str, leading_rows: tuple = ()) -> str:
    rows = [(key, front_matter[key]) for key in METADATA_KEYS_SHOWN if key in front_matter and key != "capability"]
    status_label = implementation_status_label(front_matter)
    if status_label:
        rows.insert(1, ("implementation", f"{STATUS_LABEL_SYMBOLS.get(front_matter.get('implementation-status'), '')} {status_label}".strip()))
    if front_matter.get("capability"):
        rows.insert(2 if status_label else 1, ("capability", links.link("elements", front_matter["capability"], page_path)))
    if front_matter.get("journeys"):
        rows.append(("journeys", ", ".join(links.link("elements", name, page_path) for name in front_matter["journeys"])))
    if front_matter.get("epic"):
        rows.append(("epic", links.link("epics", front_matter["epic"], page_path)))
    if front_matter.get("change"):
        rows.append(("change", links.link("changes", front_matter["change"], page_path)))
    if front_matter.get("design") and front_matter.get("change"):
        rows.append(("technical design", "<br>".join(
            links.link("designs", f"{front_matter['change']}/{reference}", page_path, label=str(reference)) for reference in front_matter["design"])))
    origin = front_matter.get("origin") or {}
    for key, kind in (("changes", "changes"), ("epics", "epics"), ("stories", "stories")):
        if origin.get(key):
            rows.append((f"origin {key}", ", ".join(links.link(kind, value, page_path) for value in origin[key])))
    implemented_by = front_matter.get("implemented-by") or {}
    for key, values in implemented_by.items():
        rows.append((f"implemented by {key}", "<br>".join(f"`{value}`" for value in values)))
    for prerequisite in front_matter.get("prerequisites") or []:
        if isinstance(prerequisite, dict):
            text = str(prerequisite.get("text"))
            origin_text = str(prerequisite.get("inherited-from"))
            kind_word, _, origin_name = origin_text.partition(" ")
            linked_origin = links.link({"epic": "epics", "story": "stories"}.get(kind_word, "elements"), origin_name, page_path) if origin_name else origin_text
            rows.append(("prerequisite", f"{text} ({kind_word} {linked_origin})" if origin_name else f"{text} ({origin_text})"))
        else:
            rows.append(("prerequisite", str(prerequisite)))
    if front_matter.get("requires"):
        rows.append(("requires", ", ".join(links.link("elements", name, page_path) for name in front_matter["requires"])))
    rows = list(leading_rows) + rows
    guiding_rows = [row for row in rows if row[0] in GUIDING_PROPERTY_NAMES]
    secondary_rows = [row for row in rows if row[0] not in GUIDING_PROPERTY_NAMES]
    return (_properties_table(guiding_rows) if guiding_rows else "") + _folded_properties(secondary_rows)


def _properties_table(rows: list[tuple[str, object]]) -> str:
    return "| Property | Value |\n| --- | --- |\n" + "\n".join(f"| {key} | {value} |" for key, value in rows) + "\n\n"


# spec: fold-secondary-element-properties :: Fold secondary properties
# spec: read-specifications-on-documentation-site :: Text before secondary properties
def _folded_properties(rows: list[tuple[str, object]]) -> str:
    """Return a block, closed by default, with the secondary properties; the line that opens it names them."""
    if not rows:
        return ""
    names = html.escape(" · ".join(dict.fromkeys(key for key, _value in rows)))
    return f'<details class="site-folded-properties" markdown="1">\n<summary>{names}</summary>\n\n{_properties_table(rows)}</details>\n\n'


LIST_ITEM_NAME_PATTERN = re.compile(r"^(\s*[-*]\s+)`?([a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9_.-]*)?)`?(\s*:.*|\s*)$")


def _link_names_in_lists(body_text: str, links: LinkTargets, page_path: str) -> str:
    """Turn list items that are only the name of a story, epic or specification element (optionally `type/name`) into links."""
    linked_lines: list[str] = []
    for line in body_text.split("\n"):
        match = LIST_ITEM_NAME_PATTERN.match(line)
        if match:
            bullet, token, remainder = match.groups()
            name = token.split("/", 1)[1] if "/" in token else token
            for kind in ("stories", "epics", "elements"):
                known_pages = getattr(links, kind)
                if name in known_pages and ("/" not in token or known_pages[name].startswith(token.split("/", 1)[0] + "/")):
                    line = f"{bullet}{links.link(kind, name, page_path) if '/' not in token else '[' + token + '](' + os.path.relpath(known_pages[name], os.path.dirname(page_path)) + ')'}{remainder}"
                    break
        linked_lines.append(line)
    return "\n".join(linked_lines)


def _link_epic_headings(body_text: str, links: LinkTargets, page_path: str) -> str:
    """Turn a `## name` heading that is the name of an epic into a link to the epic page."""
    return "\n".join(
        f"## {links.link('epics', line[3:].strip(), page_path)}" if line.startswith("## ") and line[3:].strip() in links.epics else line
        for line in body_text.split("\n"))


def _link_entities_in_relations_table(definition_text: str, entities: dict[str, EntityDefinition], page_path: str) -> str:
    """Turn the subject and object entity of each row of the Relations table into links to their entity definition pages."""
    lines: list[str] = []
    in_relations = False
    for line in definition_text.splitlines():
        if line.startswith("## "):
            in_relations = line.strip() == "## Relations"
        elif in_relations and line.strip().startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) == 5 and cells[0] in entities:
                cells[0], cells[2] = _entity_link(cells[0], entities, page_path), _entity_link(cells[2], entities, page_path)
                line = "| " + " | ".join(cells) + " |"
        lines.append(line)
    return "\n".join(lines) + "\n"


def _entity_relationship_diagram(entity_name: str, entities: dict[str, EntityDefinition]) -> str:
    """Return the "Entity relationship diagram" section of an entity page, or "" when the entity has no relations.

    It is a Mermaid erDiagram laid out left to right, with the entity and each relation of its Relations table (the relation name is
    the label). It is generated from the definition, so authors do not write it and it never goes stale.
    """
    definition = entities.get(entity_name)
    relations = [row for row in (definition.relations if definition else []) if entity_name in (row[0], row[2])]
    if not relations:
        return ""
    diagram_lines = ["erDiagram", "    direction LR"] + [
        f"    {subject} {ER_DIAGRAM_LEFT_SYMBOLS[subject_side]}--{ER_DIAGRAM_RIGHT_SYMBOLS[object_side]} {object_entity} : {relation}"
        for subject, relation, object_entity, subject_side, object_side in relations]
    return ("\n## Entity relationship diagram\n\nThe entity and its relations to other entities, as listed in the Relations table.\n\n"
            "```mermaid\n" + "\n".join(diagram_lines) + "\n```\n")


def _data_section(element_folder: Path, front_matter: dict, entities: dict[str, EntityDefinition], page_path: str) -> str:
    """Return the definition of an entity for its page, or the reason a feature uses no data."""
    definition_file = element_folder / ENTITY_DEFINITION_FILE_NAME
    if definition_file.exists():
        return ("\n\n# Definition\n\n" + _link_entities_in_relations_table(definition_file.read_text(encoding="utf-8"), entities, page_path)
                + _entity_relationship_diagram(element_folder.name, entities))
    if str(front_matter.get(DATA_NOT_APPLICABLE_KEY) or "").strip():
        return f"\n\n# Data\n\nNot applicable: {front_matter[DATA_NOT_APPLICABLE_KEY]}\n"
    return ""


class LoadedEntityDefinitions(dict):
    """{entity name: definition}, with the page of each entity whose page is not under the entity definitions folder."""

    def __init__(self):
        super().__init__()
        self.pages: dict[str, str] = {}
        self.shared_names: set[str] = set()  # entities defined by the VeloIQ framework


def _load_entity_definitions(specifications_root: Path) -> LoadedEntityDefinitions:
    entities = LoadedEntityDefinitions()
    for element in list_element_folders(specifications_root, ELEMENT_TYPE_ENTITY_DEFINITIONS):
        definition_file = element.folder / ENTITY_DEFINITION_FILE_NAME
        if definition_file.exists():
            entities[element.name] = read_entity_definition(element.name, definition_file.read_text(encoding="utf-8"))[0]
    return entities


def _names_of_entities_pointed_to(openspec_folder: Path, entities: dict[str, EntityDefinition]) -> set[str]:
    """Return the entities named by a requirement of an applied or pending element, or by a relation of a loaded definition."""
    names = {name for definition in entities.values() for relation in definition.relations for name in (relation[0], relation[2])}
    specification_roots = [openspec_folder / SPECIFICATIONS_FOLDER_NAME]
    specification_roots += [change_folder / SPECIFICATIONS_FOLDER_NAME for _name, change_folder in _pending_changes(openspec_folder)]
    for specifications_root in specification_roots:
        for element_type in ALL_ELEMENT_TYPES:
            for element in list_element_folders(specifications_root, element_type):
                specification_file = element.folder / SPECIFICATION_FILE_NAME
                if specification_file.exists():
                    references = find_data_references(specification_file.read_text(encoding="utf-8"))
                    names |= {reference[1] for reference in references.fields}
                    names |= {name for reference in references.relations for name in (reference[1], reference[3])}
    return names


# spec: point-to-framework-entity-definitions :: Framework entities on the documentation site
def _stage_framework_entity_pages(openspec_folder: Path, docs_folder: Path, entities: LoadedEntityDefinitions) -> list[tuple[str, str]]:
    """Add the framework entities the specification points to and write their pages; return (entity name, page path) of each.

    An entity the project defines itself keeps its own page.
    """
    shared_files = list_definition_files_shared_with(openspec_folder / SPECIFICATIONS_FOLDER_NAME)
    wanted = sorted(set(shared_files) - set(entities) & _names_of_entities_pointed_to(openspec_folder, entities))
    for name in wanted:
        entities[name] = read_entity_definition(name, shared_files[name].read_text(encoding="utf-8"))[0]
        entities.pages[name] = f"{FRAMEWORK_ENTITY_PAGES_FOLDER_NAME}/{name}.md"
        entities.shared_names.add(name)
    for name in wanted:  # after all are loaded, so their relations link to each other
        page = docs_folder / entities.pages[name]
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(_page_name_bar(ELEMENT_TYPE_ENTITY_DEFINITIONS, FRAMEWORK_DEFINITIONS_LABEL, name)
                        + f"# {name}\n\nDefined by the {FRAMEWORK_DEFINITIONS_LABEL}.\n"
                        + _data_section(shared_files[name].parent, {}, entities, entities.pages[name]), encoding="utf-8")
    return [(name, entities.pages[name]) for name in wanted]


def _entity_link(entity_name: str, entities: dict[str, EntityDefinition], page_path: str) -> str:
    if entity_name not in entities:
        return entity_name
    target = getattr(entities, "pages", {}).get(entity_name, f"{ELEMENT_TYPE_ENTITY_DEFINITIONS}/{entity_name}.md")
    return f"[{entity_name}]({os.path.relpath(target, os.path.dirname(page_path))})"


def _render_data_references(body_text: str, entities: dict[str, EntityDefinition], page_path: str) -> str:
    """Replace each `Data:` and `Relation:` line of a requirement by the table of what it points to, read from the entity definitions.

    The values are written once, in the entity definition; this is the only place they are repeated, in the generated documentation.
    """
    rendered: list[str] = []
    for line in body_text.splitlines():
        stripped = line.strip()
        if stripped.startswith(DATA_REFERENCE_KEYWORD):
            rows = ["", "Data this requirement uses:", "", "| Field | Description | Type | Required | Allowed values | Default |", "| --- | --- | --- | --- | --- | --- |"]
            for item in (part.strip() for part in stripped[len(DATA_REFERENCE_KEYWORD):].split(",")):
                entity_name, _, field_name = item.partition(".")
                values = entities[entity_name].field_rows.get(field_name) if entity_name in entities else None
                label = f"{_entity_link(entity_name, entities, page_path)}.{field_name}"
                rows.append(f"| {label} | " + " | ".join(values[1:]) + " |" if values else f"| {label} | not defined | | | | |")
            rendered += rows + [""]
        elif stripped.startswith(RELATION_REFERENCE_KEYWORD):
            parts = [part.strip() for part in stripped[len(RELATION_REFERENCE_KEYWORD):].split(">")]
            known = find_relation(entities, *parts, frozenset(getattr(entities, "shared_names", ()))) if len(parts) == 3 else None
            rendered += ["", "Relation this requirement uses:", "", "| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |", "| --- | --- | --- | --- | --- |"]
            rendered.append(f"| {_entity_link(known[0], entities, page_path)} | {known[1]} | {_entity_link(known[2], entities, page_path)} | {known[3]} | {known[4]} |"
                            if known else f"| {stripped} | not defined | | | |")
            rendered.append("")
        else:
            rendered.append(line)
    return "\n".join(rendered) + ("\n" if body_text.endswith("\n") else "")


# spec: show-the-change-of-each-requirement-on-element-pages :: Change of each requirement
# spec: show-the-change-of-each-requirement-on-element-pages :: Stages of one element
def _show_changes_of_requirements(body_text: str, changes_of_requirement: dict[str, ChangesOfRequirement], links: LinkTargets, page_path: str) -> str:
    """Add, under each requirement heading, a line naming the change that added it and the changes that modified it."""
    if not changes_of_requirement:
        return body_text
    shown_lines: list[str] = []
    for line in body_text.split("\n"):
        shown_lines.append(line)
        heading_match = re.match(r"^### Requirement: (.+?)\s*$", line)
        changes = changes_of_requirement.get(heading_match.group(1)) if heading_match else None
        if changes is None:
            continue
        parts = []
        if changes.added_by:
            parts.append(f"Introduced by change {links.link('changes', changes.added_by, page_path)}")
        if changes.modified_by:
            parts.append("modified by " + ", ".join(links.link("changes", name, page_path) for name in changes.modified_by))
        if parts:
            shown_lines += ["", "*" + "; ".join(parts) + "*", ""]
    return "\n".join(shown_lines)


def _features_by_capability(openspec_folder: Path) -> dict[str, list[str]]:
    """Return {capability name: feature names}, read from the `capability` front matter of each feature."""
    features: dict[str, list[str]] = {}
    for element in list_element_folders(openspec_folder / SPECIFICATIONS_FOLDER_NAME, ELEMENT_TYPE_FEATURES):
        if (element.folder / SPECIFICATION_FILE_NAME).exists():
            front_matter, _ = split_front_matter((element.folder / SPECIFICATION_FILE_NAME).read_text(encoding="utf-8"))
            if front_matter.get("capability"):
                features.setdefault(str(front_matter["capability"]), []).append(element.name)
    return features


def _status_of_feature(openspec_folder: Path, feature_name: str) -> str | None:
    spec_file = find_element_folder(openspec_folder / SPECIFICATIONS_FOLDER_NAME, ELEMENT_TYPE_FEATURES, feature_name).folder / SPECIFICATION_FILE_NAME
    return implementation_status_label(split_front_matter(spec_file.read_text(encoding="utf-8"))[0])


def _features_section(capability_name: str, features: dict[str, list[str]], links: LinkTargets, page_path: str,
                      openspec_folder: Path | None = None) -> str:
    names = features.get(capability_name, [])
    def feature_line(name: str) -> str:
        status_label = _status_of_feature(openspec_folder, name) if openspec_folder else None
        return f"- {links.link('elements', name, page_path)}" + (f": {status_label}" if status_label else "")
    listed = "\n".join(feature_line(name) for name in names) if names else "No feature is specified for this capability yet."
    return f"\n\n## Features of this capability\n\n{listed}\n"


def _archived_changes(openspec_folder: Path) -> list[tuple[str, Path]]:
    """Return (change name, archived folder) pairs, oldest first; the name has the archive date prefix removed."""
    archive_folder = openspec_folder / CHANGES_FOLDER_NAME / ARCHIVE_FOLDER_NAME
    if not archive_folder.exists():
        return []
    return [(ARCHIVE_DATE_PREFIX_PATTERN.sub("", folder.name), folder) for folder in sorted(archive_folder.iterdir()) if folder.is_dir()]


def _pending_changes(openspec_folder: Path) -> list[tuple[str, Path]]:
    """Return (change name, folder) pairs of the changes that are written but not applied yet (not in the archive), by name."""
    changes_folder = openspec_folder / CHANGES_FOLDER_NAME
    if not changes_folder.exists():
        return []
    return [(folder.name, folder) for folder in sorted(changes_folder.iterdir())
            if folder.is_dir() and folder.name != ARCHIVE_FOLDER_NAME and (folder / "proposal.md").exists()]


def _all_changes(openspec_folder: Path) -> list[tuple[str, Path]]:
    """The archived changes, then the pending ones."""
    return _archived_changes(openspec_folder) + _pending_changes(openspec_folder)


def _collect_link_targets(openspec_folder: Path) -> LinkTargets:
    links = LinkTargets()
    specifications_root = openspec_folder / SPECIFICATIONS_FOLDER_NAME
    for element_type in ALL_ELEMENT_TYPES:
        for element in list_element_folders(specifications_root, element_type):
            if (element.folder / SPECIFICATION_FILE_NAME).exists():
                links.elements[element.name] = f"{element_type}/{element.name}.md"
    for change_name, archived_folder in _all_changes(openspec_folder):
        links.changes[change_name] = f"changes/{change_name}/index.md"
        for epic_file in sorted((archived_folder / "epics").glob("*.md")):
            links.epics[epic_file.stem] = f"changes/{change_name}/epics/{epic_file.name}"
        for story_file in sorted((archived_folder / "stories").glob("*.md")):
            links.stories[story_file.stem] = f"changes/{change_name}/stories/{story_file.name}"
        if (archived_folder / "design" / "high-level-design.md").exists():
            links.designs[f"{change_name}/high-level-design"] = f"changes/{change_name}/design/high-level-design.md"
        for design_file in sorted((archived_folder / "design" / "low-level-design").glob("*.md")):
            links.designs[f"{change_name}/low-level-design/{design_file.stem}"] = f"changes/{change_name}/design/low-level-design/{design_file.name}"
    return links


# spec: open-specification-in-editor-from-site-page :: Edit button on the pages of a pending change
# spec: open-specification-in-editor-from-site-page :: No button on the pages of an applied change
def _stage_change_pages(openspec_folder: Path, docs_folder: Path, links: LinkTargets,
                        pending_elements: list[PendingElement],
                        editor_link_template: str | None = None) -> list[tuple[str, str, list[tuple[str, str]], list[str]]]:
    """Write one page per change file (proposal, epics, stories, designs, tasks).

    Returns, for each change, its name, its menu title, its (title, address) menu entries and its modules.
    """
    menu_of_changes: list[tuple[str, str, list[tuple[str, str]], list[str]]] = []
    changes = _all_changes(openspec_folder)
    pending_names = {name for name, _folder in _pending_changes(openspec_folder)}
    for change_name, archived_folder in changes:
        change_pages: list[tuple[str, str]] = []  # (title, page path)
        page_sources = [("Proposal", "index.md", archived_folder / "proposal.md")]
        page_sources += [(f"Epic: {path.stem}", f"epics/{path.name}", path) for path in sorted((archived_folder / "epics").glob("*.md"))]
        page_sources += [(f"Story: {path.stem}", f"stories/{path.name}", path) for path in sorted((archived_folder / "stories").glob("*.md"))]
        page_sources += [("High-level design", "design/high-level-design.md", archived_folder / "design" / "high-level-design.md")]
        page_sources += [(f"Low-level design: {path.stem}", f"design/low-level-design/{path.name}", path)
                         for path in sorted((archived_folder / "design" / "low-level-design").glob("*.md"))]
        page_sources += [("Tasks", "tasks.md", archived_folder / "tasks.md")]
        for title, relative_page, source_file in page_sources:
            if not source_file.exists():
                continue
            page_path = f"changes/{change_name}/{relative_page}"
            front_matter, body_text = split_front_matter(source_file.read_text(encoding="utf-8"))
            page = docs_folder / page_path
            page.parent.mkdir(parents=True, exist_ok=True)
            elements_text = ""
            if relative_page == "index.md":
                changed = [(element_type, element.name)
                           for element_type in ALL_ELEMENT_TYPES
                           for element in list_element_folders(archived_folder / SPECIFICATIONS_FOLDER_NAME, element_type)]
                if changed:
                    elements_text = "\n\n## Specification elements of this change\n\n" + "\n".join(
                        f"- {links.link('elements', name, page_path)} ({element_type})" for element_type, name in changed)
            body_text = _link_names_in_lists(body_text, links, page_path)
            if relative_page.startswith("design/"):
                design_reference = relative_page.removesuffix(".md").removeprefix("design/")
                using_stories = [story_file.stem for story_file in sorted((archived_folder / "stories").glob("*.md"))
                                 if design_reference in (split_front_matter(story_file.read_text(encoding="utf-8"))[0].get("design") or [])]
                if using_stories:
                    elements_text = "\n\n## Stories built from this design\n\n" + "\n".join(
                        f"- {links.link('stories', story_name, page_path)}" for story_name in using_stories)
            pending_note = "!!! warning \"Pending change\"\n    This change is written but not applied: the specification does not include it yet.\n\n" if change_name in pending_names else ""
            shown_change_name = f"{change_name} (pending)" if change_name in pending_names else change_name
            module_rows = _module_property_rows(modules_of_change(archived_folder)) if relative_page == "index.md" else ()
            edit_button = _pending_edit_button(source_file, editor_link_template, at_first_requirement=False) if change_name in pending_names else ""
            page.write_text(_page_name_bar(shown_change_name, title) + f"# {title}\n\n" + edit_button + pending_note
                            + _metadata_table(front_matter, links, page_path, module_rows) + body_text + elements_text, encoding="utf-8")
            change_pages.append((title, page_path))
        # A page has one menu title. A new element is listed as a page under its type, so here it is a link (the built .html address)
        # with its own title; an element that modifies an applied one is listed only here, as the page itself.
        change_pages += [(element.menu_title, element.page_path.removesuffix(".md") + ".html" if element.is_new else element.page_path)
                         for element in pending_elements if element.change_name == change_name]
        menu_title = f"{change_name} (pending)" if change_name in pending_names else change_name
        menu_of_changes.append((change_name, menu_title, change_pages, modules_of_change(archived_folder)))
    return menu_of_changes


def _change_menu_lines(menu_title: str, entries: list[tuple[str, str]], indent: str) -> list[str]:
    """Return the menu lines of one change."""
    return [f"{indent}- {menu_title}:"] + [f"{indent}  - '{title}': {address}" for title, address in entries]


def _multi_module_changes_page_path(module: str) -> str:
    """The page of a module that lists the changes it shares with other modules."""
    return f"modules/{module}/{MULTI_MODULE_CHANGES_PAGE_NAME}.md"


# spec: browse-documentation-site-by-module :: Module first menu
# spec: browse-documentation-site-by-module :: Unchanged without modules
def _module_menu_lines(element_entries: list[tuple[str, str, str, list[str]]],
                       menu_of_changes: list[tuple[str, str, list[tuple[str, str]], list[str]]]) -> list[str]:
    """Return the menu: each module with its elements and own changes, then what has no module, and the changes of several modules.

    Every change is listed once: under its module when it names one, under Multi-module Changes when it names several (each of
    those modules links to the table of them), and under Changes when it names none.
    `element_entries` are (element type, menu title, page path, modules).
    """
    modules = sorted({module for entry in element_entries for module in entry[3]} | {module for change in menu_of_changes for module in change[3]})
    lines: list[str] = []

    def element_lines(entries: list[tuple[str, str, str, list[str]]], indent: str) -> None:
        for element_type in dict.fromkeys(entry[0] for entry in entries):
            lines.append(f"{indent}- {element_type}:")
            for _type, title, page_path, _modules in (entry for entry in entries if entry[0] == element_type):
                shown_title = f"'{title}'" if " " in title else title
                lines.append(f"{indent}  - {shown_title}: {page_path}")

    def change_section(title: str, changes: list, indent: str) -> None:
        if changes:
            lines.append(f"{indent}- {title}:")
            for _name, menu_title, entries, _modules in changes:
                lines.extend(_change_menu_lines(menu_title, entries, indent + "  "))

    for module in modules:
        lines.append(f"  - 'Module: {module}':")
        element_lines([entry for entry in element_entries if module in entry[3]], "    ")
        change_section("Changes", [change for change in menu_of_changes if change[3] == [module]], "    ")
        if any(len(change[3]) > 1 and module in change[3] for change in menu_of_changes):
            lines.append(f"    - 'Multi-module Changes': {_multi_module_changes_page_path(module)}")
    element_lines([entry for entry in element_entries if not entry[3]], "  ")
    change_section("Multi-module Changes", [change for change in menu_of_changes if len(change[3]) > 1], "  ")
    change_section("Changes", [change for change in menu_of_changes if not change[3]], "  ")
    return lines


# spec: browse-documentation-site-by-module :: Module first menu
def _stage_multi_module_change_pages(menu_of_changes: list[tuple[str, str, list[tuple[str, str]], list[str]]], docs_folder: Path,
                                     links: LinkTargets, pending_names: set[str]) -> list[str]:
    """Write, for each module that shares changes with others, the table of those changes; return the pages written."""
    shared_changes = [change for change in menu_of_changes if len(change[3]) > 1]
    pages: list[str] = []
    for module in sorted({module for change in shared_changes for module in change[3]}):
        page_path = _multi_module_changes_page_path(module)
        rows = [f"| {links.link('changes', name, page_path)} | {', '.join(modules)} | {'Pending, not applied' if name in pending_names else 'Applied'} |"
                for name, _title, _entries, modules in shared_changes if module in modules]
        page = docs_folder / page_path
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(_page_name_bar(f"module {module}", "Multi-module Changes") + f"# Multi-module Changes of {module}\n\n"
                        "| Change | Modules | State |\n| --- | --- | --- |\n" + "\n".join(rows) + "\n", encoding="utf-8")
        pages.append(page_path)
    return pages


# spec: record-modules-as-openspec-areas :: Inherit the module
def _modules_of_elements(openspec_folder: Path) -> dict[tuple[str, str], list[str]]:
    """Return {(element type, name): modules} for the elements that belong to a module, applied or pending.

    A feature has the module of its capability and every other element that of its folder. The generated data model is left as it is.
    """
    modules: dict[tuple[str, str], set[str]] = {}
    capability_of_feature: dict[str, str] = {}
    # An archived change keeps the paths of its time; only the applied and pending folders say where an element is now.
    current_folders = [openspec_folder] + [folder for _name, folder in _pending_changes(openspec_folder)]
    sources = [openspec_folder] + [folder for _name, folder in _all_changes(openspec_folder)]
    applied_names: set[tuple[str, str]] = set()
    for source_folder in sources:
        for element_type in ALL_ELEMENT_TYPES:
            if element_type == ELEMENT_TYPE_DATA_MODEL:
                continue
            for element in list_element_folders(source_folder / SPECIFICATIONS_FOLDER_NAME, element_type):
                key = (element_type, element.name)
                is_applied = source_folder == openspec_folder
                if is_applied:
                    applied_names.add(key)
                if element_type == ELEMENT_TYPE_FEATURES and (element.folder / SPECIFICATION_FILE_NAME).exists():
                    capability = split_front_matter((element.folder / SPECIFICATION_FILE_NAME).read_text(encoding="utf-8"))[0].get("capability")
                    if capability:
                        capability_of_feature.setdefault(element.name, str(capability))
                elif element.module and source_folder in current_folders and (is_applied or key not in applied_names):
                    modules.setdefault(key, set()).add(element.module)
    for feature_name, capability_name in capability_of_feature.items():
        capability_modules = modules.get((ELEMENT_TYPE_CAPABILITIES, capability_name))
        if capability_modules:
            modules[(ELEMENT_TYPE_FEATURES, feature_name)] = set(capability_modules)
    return {key: sorted(value) for key, value in modules.items()}


def _module_name_parts(modules: list[str]) -> tuple[str, ...]:
    """The part of the name bar that says the module; nothing for an element without one."""
    return (f"module {', '.join(modules)}",) if modules else ()


def _module_property_rows(modules: list[str]) -> tuple:
    return (("module", ", ".join(modules)),) if modules else ()


@dataclass(frozen=True)
class PendingElement:
    """A specification element as a pending change describes it, and the page it gets."""
    change_name: str
    element_type: str
    element_name: str
    folder: Path
    is_new: bool
    change_folder: Path
    modules: tuple[str, ...] = ()

    # spec: show-elements-of-pending-changes :: Say the type of each pending element in the menu
    @property
    def menu_title(self) -> str:
        """The title of the element under its change, which starts with its type."""
        type_label = ELEMENT_TYPE_SINGULAR_LABELS[self.element_type].replace("-", " ").capitalize()
        return f"{type_label}: {self.element_name} (pending)"

    @property
    def page_path(self) -> str:
        return f"changes/{self.change_name}/elements/{self.element_type}/{self.element_name}.md"


# spec: show-elements-of-pending-changes :: List new pending elements by type
def _collect_pending_elements(openspec_folder: Path, links: LinkTargets, entities: LoadedEntityDefinitions) -> list[PendingElement]:
    """Return the elements of the pending changes, and make names and entities that are not applied yet link to their pending pages."""
    pending_elements: list[PendingElement] = []
    for change_name, change_folder in _pending_changes(openspec_folder):
        change_specifications = change_folder / SPECIFICATIONS_FOLDER_NAME
        for element_type in ALL_ELEMENT_TYPES:
            for delta in list_element_folders(change_specifications, element_type):
                if not (delta.folder / SPECIFICATION_FILE_NAME).exists():
                    continue
                name = delta.name
                applied = find_element_folder(openspec_folder / SPECIFICATIONS_FOLDER_NAME, element_type, name)
                is_new = not (applied and (applied.folder / SPECIFICATION_FILE_NAME).exists())
                element = PendingElement(change_name, element_type, name, delta.folder, is_new, change_folder)
                pending_elements.append(element)
                if element.is_new:
                    links.elements.setdefault(name, element.page_path)
        for name, definition in _load_entity_definitions(change_specifications).items():
            if name not in entities:
                entities[name] = definition
                entities.pages[name] = f"changes/{change_name}/elements/{ELEMENT_TYPE_ENTITY_DEFINITIONS}/{name}.md"
    return pending_elements


def _count_tasks(change_folder: Path) -> tuple[int, int]:
    """Return (done, all) of the checkboxes in the change's tasks file."""
    tasks_file = change_folder / "tasks.md"
    marks = re.findall(r"^\s*- \[([ xX])\]", tasks_file.read_text(encoding="utf-8"), re.MULTILINE) if tasks_file.exists() else []
    return sum(mark != " " for mark in marks), len(marks)


# spec: show-elements-of-pending-changes :: State that a pending element is not applied
def _pending_state(change_folder: Path) -> str:
    done, total = _count_tasks(change_folder)
    return f"{STATUS_LABEL_SYMBOLS['planned']} Pending change, not applied (tasks done: {done} of {total})"


def _epic_names_of_stories(change_folder: Path, story_names: list[str]) -> list[str]:
    """Return the epics of the named user stories of a change, once each, in the order of the stories."""
    epic_names: list[str] = []
    for story_name in story_names:
        story_file = change_folder / "stories" / f"{story_name}.md"
        if story_file.exists():
            epic_name = split_front_matter(story_file.read_text(encoding="utf-8"))[0].get("epic")
            if epic_name and str(epic_name) not in epic_names:
                epic_names.append(str(epic_name))
    return epic_names


# spec: show-pending-changes-in-status-summary :: Show the epics of every pending element
def _story_names_listing_element(change_folder: Path, element_type: str, element_name: str) -> list[str]:
    """Return the user stories of a change whose "Specification elements this story changes" list names the element.

    A pending capability or entity definition has no ``stories`` front matter, but its stories list it in their body.
    """
    listed_line = f"- {element_type}/{element_name}"
    story_names: list[str] = []
    for story_file in sorted((change_folder / "stories").glob("*.md")) if (change_folder / "stories").is_dir() else []:
        if any(line.strip() == listed_line for line in story_file.read_text(encoding="utf-8").splitlines()):
            story_names.append(story_file.stem)
    return story_names


# spec: show-elements-of-pending-changes :: Show pending elements on the status page
def _pending_status_rows(pending_elements: list[PendingElement], links: LinkTargets, page_path: str) -> list[list[str]]:
    """Return one row for each epic and pending element: epic, element type, element, change and tasks done."""
    rows: list[list[str]] = []
    for element in pending_elements:
        change_folder = element.change_folder
        front_matter = split_front_matter((element.folder / SPECIFICATION_FILE_NAME).read_text(encoding="utf-8"))[0]
        story_names = [str(name) for name in front_matter.get("stories") or []] \
            or _story_names_listing_element(change_folder, element.element_type, element.element_name)
        epic_names = _epic_names_of_stories(change_folder, story_names)
        done, total = _count_tasks(change_folder)
        target = os.path.relpath(element.page_path, os.path.dirname(page_path) or ".")
        for epic_name in epic_names or [""]:
            rows.append([links.link("epics", epic_name, page_path) if epic_name else "", element.element_type,
                         f"[{element.element_name}]({target})", links.link("changes", element.change_name, page_path), f"{done} of {total}"])
    return sorted(rows, key=lambda row: (row[0], row[1], row[2]))


# spec: show-elements-of-pending-changes :: Link a pending element to its related pages
def _pending_property_rows(element: PendingElement, front_matter: dict, links: LinkTargets) -> list[tuple[str, str]]:
    """Return the state of a pending element and the links to its change, user stories and epics."""
    change_folder = element.change_folder
    rows = [("implementation", _pending_state(change_folder)), ("change", links.link("changes", element.change_name, element.page_path))]
    story_names = [str(name) for name in front_matter.get("stories") or []] \
        or _story_names_listing_element(change_folder, element.element_type, element.element_name)
    epic_names = _epic_names_of_stories(change_folder, story_names)
    if story_names:
        rows.append(("user stories", "<br>".join(links.link("stories", name, element.page_path) for name in story_names)))
    if epic_names:
        rows.append(("epic", "<br>".join(links.link("epics", name, element.page_path) for name in epic_names)))
    return rows


# spec: show-elements-of-pending-changes :: Link a pending element to its related pages
def _pending_capability_features(capability_name: str, page_path: str, openspec_folder: Path,
                                 pending_elements: list[PendingElement], links: LinkTargets) -> str:
    """Return the list of the capability's features, applied and pending, each with a link and its state."""
    lines: dict[str, str] = {}
    for name in _features_by_capability(openspec_folder).get(capability_name, []):
        status_label = _status_of_feature(openspec_folder, name)
        lines[name] = f"- {links.link('elements', name, page_path)}" + (f": {status_label}" if status_label else "")
    for element in pending_elements:
        if element.element_type != ELEMENT_TYPE_FEATURES:
            continue
        front_matter = split_front_matter((element.folder / SPECIFICATION_FILE_NAME).read_text(encoding="utf-8"))[0]
        if front_matter.get("capability") == capability_name:
            target = os.path.relpath(element.page_path, os.path.dirname(page_path))
            lines[element.element_name] = f"- [{element.element_name}]({target}): {_pending_state(element.change_folder)}"
    listed = "\n".join(lines.values()) if lines else "No feature is specified for this capability yet."
    return f"\n\n## Features of this capability\n\n{listed}\n"


# spec: show-elements-of-pending-changes :: Page for each pending element
# spec: show-elements-of-pending-changes :: Keep applied pages unchanged
def _stage_pending_element_pages(pending_elements: list[PendingElement], docs_folder: Path, links: LinkTargets,
                                 entities: LoadedEntityDefinitions, openspec_folder: Path, editor_link_template: str | None = None) -> None:
    """Write a page for each element of a pending change, under that change, so applied pages stay as they are."""
    for element in pending_elements:
        front_matter, body_text = split_front_matter((element.folder / SPECIFICATION_FILE_NAME).read_text(encoding="utf-8"))
        title_heading, body_text = _split_leading_title(body_text, element.element_name)
        page = docs_folder / element.page_path
        page.parent.mkdir(parents=True, exist_ok=True)
        modules = list(element.modules)
        page.write_text(_page_name_bar(f"{element.change_name} (pending)", element.element_type, *_module_name_parts(modules), element.element_name)
                        + title_heading
                        + _pending_edit_button(element.folder / SPECIFICATION_FILE_NAME, editor_link_template)
                        + _metadata_table(front_matter, links, element.page_path,
                                          _module_property_rows(modules) + tuple(_pending_property_rows(element, front_matter, links)))
                        + _render_data_references(body_text, entities, element.page_path)
                        + (_pending_capability_features(element.element_name, element.page_path, openspec_folder, pending_elements, links)
                           if element.element_type == ELEMENT_TYPE_CAPABILITIES else "")
                        + _data_section(element.folder, front_matter, entities, element.page_path), encoding="utf-8")


# The script it copies implements this requirement; the indexer does not read markers there.
# spec: show-elements-of-pending-changes :: Search, sort and filter the status page tables
def _stage_table_assets(docs_folder: Path, sortable_pages: list[str]) -> None:
    """Copy the script and the style that sort and filter the list pages into the site, and tell the script which pages they are."""
    assets_folder = docs_folder / TABLE_ASSETS_FOLDER_NAME
    assets_folder.mkdir(parents=True, exist_ok=True)
    for asset_name in ("site_tables.js", "site_tables.css"):
        shutil.copy2(TABLE_ASSETS_SOURCE_FOLDER / asset_name, assets_folder / asset_name)
    (assets_folder / "site_tables_config.js").write_text(f"window.veloiqSortableTablePages = {json.dumps(sortable_pages)};\n"
                                                         f"window.veloiqFilterEveryTablePages = {json.dumps([STATUS_VIEW_NAME + '.html'])};\n", encoding="utf-8")


# The script and the styles it copies implement these requirements; the markers are here because the indexer does not read them there.
# spec: collapse-documentation-site-side-panels :: Collapse and expand each side panel
# spec: collapse-documentation-site-side-panels :: Remember the state of each side panel
# spec: collapse-documentation-site-side-panels :: Text uses the freed width
# spec: collapse-documentation-site-side-panels :: Keep the narrow window behaviour
# spec: keep-element-name-visible-while-reading :: Name bar stays visible
# spec: read-specifications-on-documentation-site :: Reader controls the reading width
# spec: collapse-documentation-site-side-panels :: No network access for the side panel controls
# The script it copies implements this requirement; the indexer does not read markers there.
# spec: open-specification-in-editor-from-site-page :: Works offline
def _stage_panel_assets(docs_folder: Path) -> None:
    """Copy the script and the style of the collapsible side panels into the site, so they work without network access."""
    shutil.copytree(PANEL_ASSETS_SOURCE_FOLDER, docs_folder / PANEL_ASSETS_FOLDER_NAME)


# spec: search-documentation-site-from-disk :: Search from disk
# spec: search-documentation-site-from-disk :: No network access for search
# spec: read-specifications-on-documentation-site :: Reader can search the site
def _search_configuration(docs_folder: Path) -> str:
    """Return the settings that let the site be searched from disk, after copying the bundled script they need."""
    shutil.copytree(SEARCH_ASSETS_SOURCE_FOLDER, docs_folder / SEARCH_ASSETS_FOLDER_NAME)
    return f"plugins:\n  - search\n  - offline\nextra:\n  polyfills:\n    - {SEARCH_ASSETS_FOLDER_NAME}/{SEARCH_SHIM_FILE_NAME}\n"


# spec: use-no-downloaded-fonts-on-documentation-site :: No network request from any page
# spec: switch-documentation-site-colour-mode :: Switch the colour mode
# spec: navigate-documentation-site-pages :: Back to top
# spec: navigate-documentation-site-pages :: Previous and next page
# spec: read-specifications-on-documentation-site :: Reader chooses light or dark
# spec: read-specifications-on-documentation-site :: Reader moves between pages
def _theme_configuration(color_mode_switch_name: str) -> str:
    """Return the theme settings: system fonts (none downloaded), page navigation controls and a light and dark switch that starts from the system preference."""
    palette = ""
    for mode, scheme, icon in (("light", "default", "material/weather-night"), ("dark", "slate", "material/weather-sunny")):
        palette += (f'    - media: "(prefers-color-scheme: {mode})"\n      scheme: {scheme}\n      toggle:\n        icon: {icon}\n'
                    f"        name: {json.dumps(color_mode_switch_name)}\n")
    return f"theme:\n  name: material\n  font: false\n  features:\n    - navigation.top\n    - navigation.footer\n  palette:\n{palette}"


# spec: show-documentation-site-diagrams-offline :: Bundled diagram library
def _diagram_script_line(docs_folder: Path) -> str:
    """Copy the diagram library into a site that has a diagram and return the line that lists it; empty for a site without diagrams."""
    if not any(DIAGRAM_FENCE_PATTERN.search(page.read_text(encoding="utf-8")) for page in docs_folder.rglob("*.md")):
        return ""
    shutil.copytree(DIAGRAM_ASSETS_SOURCE_FOLDER, docs_folder / DIAGRAM_ASSETS_FOLDER_NAME)
    return f"  - {DIAGRAM_ASSETS_FOLDER_NAME}/{DIAGRAM_LIBRARY_FILE_NAME}\n"


# spec: format-pending-change-notice :: Pending notice as a warning
# spec: count-pending-elements-on-home-page :: Pending count by element type
def stage_documentation_site(openspec_folder: Path, staging_folder: Path, site_name: str, color_mode_switch_name: str = "",
                             editor_link_template: str | None = None) -> Path:
    """Write the MkDocs project (docs folder and mkdocs.yml) into staging_folder; return the mkdocs.yml path.

    With an `editor_link_template`, each element page gets an Edit button; without one (a site built at a git tag) it gets none.
    """
    docs_folder = staging_folder / "docs"
    if staging_folder.exists():
        shutil.rmtree(staging_folder)
    docs_folder.mkdir(parents=True)
    specifications_root = openspec_folder / SPECIFICATIONS_FOLDER_NAME
    links = _collect_link_targets(openspec_folder)
    features_of_capability = _features_by_capability(openspec_folder)
    entities = _load_entity_definitions(specifications_root)
    navigation: list[str] = ["  - Home: index.md"]
    missing_by_element: dict[str, list[str]] = {}
    home_rows: list[tuple[str, int, Counter]] = []
    pending_counts: dict[str, int] = {}
    table_links = TableLinks(
        elements={f"{page.split('/', 1)[0]}/{name}": page for name, page in links.elements.items()}, changes=dict(links.changes), epics=dict(links.epics))
    element_modules = _modules_of_elements(openspec_folder)
    archived_changes = _archived_changes(openspec_folder)
    changes_of_requirements_by_element: dict[tuple[str, str], dict[str, ChangesOfRequirement]] = {
        (element.element_type, element.name): list_changes_of_each_requirement(archived_changes, element.element_type, element.name)
        for element_type in ALL_ELEMENT_TYPES for element in list_element_folders(specifications_root, element_type)}
    pending_elements = [replace(element, modules=tuple(element_modules.get((element.element_type, element.element_name), ())))
                        for element in _collect_pending_elements(openspec_folder, links, entities)]
    framework_entity_pages = _stage_framework_entity_pages(openspec_folder, docs_folder, entities)
    element_entries: list[tuple[str, str, str, list[str]]] = []  # (element type, menu title, page path, modules)
    module_counts: dict[tuple[str, str], list[int]] = {}  # (module, element type) -> [applied, pending]
    for element_type in ALL_ELEMENT_TYPES:
        element_folders = [element.folder for element in list_element_folders(specifications_root, element_type)
                           if (element.folder / SPECIFICATION_FILE_NAME).exists()]
        new_pending = [element for element in pending_elements if element.element_type == element_type and element.is_new]
        if not element_folders and not new_pending:
            continue
        status_counts: Counter = Counter()
        for element_folder in element_folders:
            front_matter, body_text = split_front_matter((element_folder / SPECIFICATION_FILE_NAME).read_text(encoding="utf-8"))
            if front_matter.get("implementation-status") in STATUS_LABEL_OF_VALUE:
                status_counts[STATUS_LABEL_OF_VALUE[front_matter["implementation-status"]]] += 1
            missing = front_matter.get("requirements-missing") or front_matter.get("features-missing")
            if missing:
                missing_by_element[f"{element_type}/{element_folder.name}"] = [str(name) for name in missing]
            page = docs_folder / element_type / f"{element_folder.name}.md"
            page.parent.mkdir(parents=True, exist_ok=True)
            page_path = f"{element_type}/{element_folder.name}.md"
            features_text = _features_section(element_folder.name, features_of_capability, links, page_path, openspec_folder) \
                if element_type == ELEMENT_TYPE_CAPABILITIES else ""
            title_heading, body_text = _split_leading_title(body_text, element_folder.name)
            modules = element_modules.get((element_type, element_folder.name), [])
            for module in modules:
                module_counts.setdefault((module, element_type), [0, 0])[0] += 1
            page.write_text(_page_name_bar(element_type, *_module_name_parts(modules), element_folder.name) + title_heading
                            + _applied_edit_button(element_type, element_folder.name, editor_link_template)
                            + _metadata_table(front_matter, links, page_path, _module_property_rows(modules)) + _show_changes_of_requirements(_render_data_references(body_text, entities, page_path), changes_of_requirements_by_element.get((element_type, element_folder.name), {}), links, page_path) + features_text
                            + _data_section(element_folder, front_matter, entities, page_path), encoding="utf-8")
            element_entries.append((element_type, element_folder.name, page_path, modules))
            for extra_file in sorted(element_folder.iterdir()):
                if extra_file.is_file() and extra_file.name != SPECIFICATION_FILE_NAME:
                    shutil.copy2(extra_file, page.parent / f"{element_folder.name}-{extra_file.name}")
        element_entries += [(element_type, f"{element.element_name} (pending)", element.page_path, list(element.modules)) for element in new_pending]
        for name, modules in {element.element_name: element.modules for element in new_pending}.items():
            for module in modules:
                module_counts.setdefault((module, element_type), [0, 0])[1] += 1
        if new_pending:
            pending_counts[element_type] = len({element.element_name for element in new_pending})
        home_rows.append((element_type, len(element_folders), status_counts))
    element_entries += [(ELEMENT_TYPE_ENTITY_DEFINITIONS, f"{name} ({FRAMEWORK_DEFINITIONS_LABEL})", page_path, [])
                        for name, page_path in framework_entity_pages]
    _stage_pending_element_pages(pending_elements, docs_folder, links, entities, openspec_folder, editor_link_template)
    menu_of_changes = _stage_change_pages(openspec_folder, docs_folder, links, pending_elements, editor_link_template)
    navigation += _module_menu_lines(element_entries, menu_of_changes)
    multi_module_change_pages = _stage_multi_module_change_pages(menu_of_changes, docs_folder, links,
                                                                 {name for name, _folder in _pending_changes(openspec_folder)})
    for extra_name, source_path in ((CHANGELOG_FILE_NAME, openspec_folder / CHANGELOG_FILE_NAME),):
        if source_path.exists():
            (docs_folder / extra_name).write_text(render_changelog_page(source_path.read_text(encoding="utf-8"), table_links, extra_name), encoding="utf-8")
            navigation.append(f"  - Changelog: {extra_name}")
    reverse_views_folder = openspec_folder / "reverse-views"
    modules_by_element_key = {f"{element_type}/{name}": modules for (element_type, name), modules in element_modules.items()}
    if reverse_views_folder.exists():
        navigation.append("  - Traceability:")
        for view_file in sorted(reverse_views_folder.glob("*.md")):
            if view_file.stem == STATUS_VIEW_NAME:
                pending_total = len({(element.element_type, element.element_name) for element in pending_elements})
                (docs_folder / view_file.name).write_text(render_status_view(
                    view_file.read_text(encoding="utf-8"), table_links, view_file.name,
                    _pending_status_rows(pending_elements, links, view_file.name), pending_total,
                    modules_by_element_key, missing_by_element), encoding="utf-8")
            elif view_file.stem in TABLE_RENDERERS:
                (docs_folder / view_file.name).write_text(TABLE_RENDERERS[view_file.stem](view_file.read_text(encoding="utf-8"), table_links, view_file.name,
                                                                                  modules_by_element_key), encoding="utf-8")
            else:
                view_text = _link_names_in_lists(view_file.read_text(encoding="utf-8"), links, view_file.name)
                (docs_folder / view_file.name).write_text(_link_epic_headings(view_text, links, view_file.name), encoding="utf-8")
            navigation.append(f"    - {view_file.stem}: {view_file.name}")
    module_rows = [(module, element_type, applied, pending) for (module, element_type), (applied, pending) in sorted(module_counts.items())]
    (docs_folder / "index.md").write_text(render_home_page(site_name, home_rows, pending_counts, module_rows), encoding="utf-8")
    sortable_pages = [f"{Path(CHANGELOG_FILE_NAME).stem}.html"] + [f"{stem}.html" for stem in TABLE_RENDERERS if (docs_folder / f"{stem}.md").exists()]
    # The script knows a page by its file name, which is the same for every module.
    if multi_module_change_pages:
        sortable_pages.append(f"{MULTI_MODULE_CHANGES_PAGE_NAME}.html")
    _stage_table_assets(docs_folder, sortable_pages)
    _stage_panel_assets(docs_folder)
    configuration_file = staging_folder / "mkdocs.yml"
    configuration_file.write_text(
        f"site_name: {site_name}\nuse_directory_urls: false\n{_theme_configuration(color_mode_switch_name)}{_search_configuration(docs_folder)}{MERMAID_FENCE_CONFIGURATION}"
        f"extra_css:\n  - {TABLE_ASSETS_FOLDER_NAME}/site_tables.css\n  - {PANEL_ASSETS_FOLDER_NAME}/collapse_side_panels.css\n  - {PANEL_ASSETS_FOLDER_NAME}/page_name_bar.css\n  - {PANEL_ASSETS_FOLDER_NAME}/folded_properties.css\n  - {PANEL_ASSETS_FOLDER_NAME}/edit_specification_button.css\nextra_javascript:\n  - {TABLE_ASSETS_FOLDER_NAME}/site_tables_config.js\n"
        f"  - {TABLE_ASSETS_FOLDER_NAME}/site_tables.js\n  - {PANEL_ASSETS_FOLDER_NAME}/collapse_side_panels.js\n  - {PANEL_ASSETS_FOLDER_NAME}/edit_specification_button.js\n{_diagram_script_line(docs_folder)}nav:\n" + "\n".join(navigation) + "\n",
        encoding="utf-8")
    return configuration_file


# spec: open-specification-in-editor-from-site-page :: No button without a source file
@dataclass(frozen=True)
class SiteBuildResult:
    """What a site build says, and the home page of the built site (None when MkDocs did not build it)."""
    message: str
    home_page: Path | None = None


def build_documentation_site(project_root: Path, product_version: str, git_tag: str | None = None) -> SiteBuildResult:
    """Stage the site and build it with MkDocs when installed; return a message saying where the result is, and its home page."""
    build_root = project_root / SITE_BUILD_FOLDER_NAME
    staging_folder = build_root / "source" / product_version
    settings = read_documentation_settings(project_root)
    # A site built at a git tag has no source files in the working folder to edit.
    editor_link_template = None
    if not git_tag:
        editor_choice = choose_specification_editor(settings.editor_link_template, settings.extra_editors)
        editor_link_template = editor_choice.link_template
        print(describe_editor_choice(editor_choice, bool(settings.editor_link_template)))
    with tempfile.TemporaryDirectory() as export_folder:
        openspec_folder = export_openspec_folder_at_tag(project_root, git_tag, Path(export_folder)) if git_tag \
            else (project_root / OPENSPEC_FOLDER_NAME).resolve()
        configuration_file = stage_documentation_site(openspec_folder, staging_folder, f"{project_root.name} specification {product_version}",
                                                      settings.color_mode_switch_name, editor_link_template)
    output_folder = build_root / "site" / product_version
    result = subprocess.run([sys.executable, "-m", "mkdocs", "build", "-q", "-f", str(configuration_file), "-d", str(output_folder)],
                            capture_output=True, text=True)
    if result.returncode != 0:
        return SiteBuildResult(f"Site source staged at {staging_folder}. MkDocs Material is not available or failed "
                               f"({(result.stderr or result.stdout).strip().splitlines()[-1:]}); install it with `pip install mkdocs-material` and run `mkdocs build -f {configuration_file}`.")
    return SiteBuildResult(f"Site built at {output_folder}", output_folder / "index.html")
