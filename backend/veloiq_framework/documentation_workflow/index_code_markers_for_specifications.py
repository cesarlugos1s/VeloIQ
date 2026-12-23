"""Find the code that implements each specification element (`veloiq docs spec index-code`).

A marker comment above or inside a function, class or component names the element it implements:
    # spec: bulk-reassign-tasks        (Python)
    // spec: features/bulk-reassign-tasks   (TypeScript; the element type may be given to disambiguate)
    # spec: bulk-reassign-tasks :: Reassign selected tasks   (one requirement of the element)
The scan writes `implemented-by` and the implementation status into the element's front matter, and builds reverse
views by module, by epic and by implementation status.

The implementation status is computed, never typed: no marker means `planned`; markers for some requirements mean
`partial`; markers for every requirement mean `implemented`, in the version of the oldest git tag that contains the
commit that added the last of those markers. A marker without a requirement covers every requirement of its element.

A marker belongs to the definition that follows it (blank lines, comments and decorators of any length are skipped), else to the
definition that contains it, else, in Python, to the module-level assignment that follows it. A marker that belongs to no code is
reported as a problem, never dropped.

A requirement implemented in another application, or one whose status has to be set by hand, is listed in
`openspec/implementation-status-overrides.yaml` (see manual_implementation_statuses.py); that entry wins over the markers.
"""
from __future__ import annotations

import ast
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from veloiq_framework.documentation_workflow.find_specification_elements_in_modules import list_element_folders
from veloiq_framework.documentation_workflow.manual_implementation_statuses import (
    ALL_REQUIREMENTS_KEY, MANUAL_STATUS_FILE_NAME, MANUAL_STATUS_IMPLEMENTED, ManualStatuses, read_manual_statuses,
)
from veloiq_framework.documentation_workflow.release_version_of_code_markers import (
    earliest_release_version, latest_release_version, release_tags_oldest_first, release_version_of_marker,
)
from veloiq_framework.documentation_workflow.specification_front_matter import (
    join_front_matter, split_front_matter,
)
from veloiq_framework.documentation_workflow.workflow_constants import (
    ALL_ELEMENT_TYPES, CODE_MARKER_KEYWORD, ELEMENT_TYPE_CAPABILITIES, ELEMENT_TYPE_DATA_MODEL, OPENSPEC_FOLDER_NAME,
    SPECIFICATION_FILE_NAME, SPECIFICATIONS_FOLDER_NAME, UNRELEASED_VERSION_LABEL,
)

REVERSE_VIEWS_FOLDER_NAME = "reverse-views"
MARKER_PATTERN = re.compile(r"^\s*(?:#|//)\s*" + re.escape(CODE_MARKER_KEYWORD) + r"\s*([A-Za-z0-9_./-]+)(?:\s*::\s*(.+?))?\s*$")
REQUIREMENT_HEADING_PATTERN = re.compile(r"^### Requirement:\s*(.+?)\s*$", re.MULTILINE)

IMPLEMENTATION_STATUS_PLANNED = "planned"
IMPLEMENTATION_STATUS_PARTIAL = "partial"
IMPLEMENTATION_STATUS_IMPLEMENTED = "implemented"
#: Front matter keys written by the scan from the code and git; nobody edits them.
IMPLEMENTATION_STATUS_KEYS = ("implementation-status", "requirements-implemented", "requirements-total",
                              "features-implemented", "features-total", "requirements-missing", "features-missing", "implemented-in-version", "requirements-marked-by-hand", "marked-by-hand-in")
PYTHON_DEFINITION_PATTERN = re.compile(r"^\s*(?:async\s+)?(def|class)\s+([A-Za-z_][A-Za-z0-9_]*)")
TYPESCRIPT_DEFINITION_PATTERN = re.compile(
    r"^\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function|class|const|let|interface|type|enum)\s+([A-Za-z_$][A-Za-z0-9_$]*)")
SCANNED_FOLDERS = (("backend", "app"), ("frontend", "src", "pages"))
SCANNED_SUFFIXES = {".py", ".ts", ".tsx"}
SKIPPED_NAMES = {"node_modules", "__pycache__", ".venv"}


@dataclass
class CodeReference:
    marker_name: str
    kind: str          # "functions", "classes" or "components"
    reference_text: str  # path::name relative to the project root
    requirement_name: str | None = None  # the requirement the marker covers; None covers every requirement of the element
    source_path: str = ""  # path relative to the project root
    marker_text: str = ""  # the marker line as written in the code


@dataclass
class IndexResult:
    references_by_element: dict[str, list[CodeReference]] = field(default_factory=dict)
    unresolved_markers: list[str] = field(default_factory=list)
    ambiguous_markers: list[str] = field(default_factory=list)
    manual_status_problems: list[str] = field(default_factory=list)


def _iter_source_files(project_root: Path):
    for folder_parts in SCANNED_FOLDERS:
        folder = project_root.joinpath(*folder_parts)
        if not folder.exists():
            continue
        for source_file in sorted(folder.rglob("*")):
            if source_file.suffix in SCANNED_SUFFIXES and not (SKIPPED_NAMES & set(source_file.parts)) \
                    and not source_file.name.endswith(".gen.ts"):
                yield source_file


# spec: read-a-code-marker-wherever-it-is-written :: A code marker above a definition
# spec: read-a-code-marker-wherever-it-is-written :: A code marker inside a definition
# spec: compute-implementation-status-from-code :: Every code marker counts or is reported
def _scan_file(project_root: Path, source_file: Path) -> tuple[list[CodeReference], list[str]]:
    """Return the code references of the markers of one source file, and a problem for each marker attached to no code."""
    source_text = source_file.read_text(encoding="utf-8", errors="replace")
    lines = source_text.split("\n")
    relative_path = source_file.relative_to(project_root).as_posix()
    syntax_tree = None
    if source_file.suffix == ".py":
        try:
            syntax_tree = ast.parse(source_text)
        except (SyntaxError, ValueError):
            pass  # A file that does not parse is read line by line.
    definitions, assignments, string_lines = _structure_of_python_source(syntax_tree) if syntax_tree else ([], {}, set())
    references: list[CodeReference] = []
    unattached: list[str] = []
    for line_index, line in enumerate(lines):
        marker = MARKER_PATTERN.match(line)
        if not marker or line_index + 1 in string_lines:  # a marker written inside a string is text, not a comment
            continue
        if syntax_tree:
            attached = _attach_marker_in_python(lines, line_index, definitions, assignments)
        else:
            attached = _attach_marker_by_indentation(lines, line_index, source_file.suffix)
        if attached is None:
            unattached.append(f"{relative_path}:{line_index + 1}: the code marker `{line.strip()}` is attached to no code, "
                              "so it does not count")
            continue
        kind, name = attached
        references.append(CodeReference(marker.group(1), kind, f"{relative_path}::{name}", marker.group(2), relative_path,
                                        line.strip()))
    return references, unattached


def _structure_of_python_source(syntax_tree: ast.Module) -> tuple[list[tuple[int, int, str, str]], dict[int, str], set[int]]:
    """Return the definitions (first line with decorators, last line, kind, name), the module-level assignments by their
    first line, and the lines that are inside a string of several lines."""
    definitions: list[tuple[int, int, str, str]] = []
    string_lines: set[int] = set()
    for node in ast.walk(syntax_tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            first_line = min([node.lineno] + [decorator.lineno for decorator in node.decorator_list])
            kind = "classes" if isinstance(node, ast.ClassDef) else "functions"
            definitions.append((first_line, node.end_lineno, kind, node.name))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.end_lineno > node.lineno:
            string_lines.update(range(node.lineno + 1, node.end_lineno + 1))
    assignments: dict[int, str] = {}
    for node in syntax_tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            assignments[node.lineno] = ast.unparse(target)
    return definitions, assignments, string_lines


def _index_of_next_code_line(lines: list[str], line_index: int, comment_starts: tuple[str, ...]) -> int | None:
    """Return the index of the first line after `line_index` that is neither blank nor a comment."""
    for following_index in range(line_index + 1, len(lines)):
        stripped = lines[following_index].strip()
        if stripped and not stripped.startswith(comment_starts):
            return following_index
    return None


# spec: read-a-code-marker-wherever-it-is-written :: A code marker above a module-level assignment
def _attach_marker_in_python(lines: list[str], line_index: int, definitions: list[tuple[int, int, str, str]],
                             assignments: dict[int, str]) -> tuple[str, str] | None:
    """Return (kind, name) of the code a Python marker belongs to, or None."""
    marker_line = line_index + 1
    following_index = _index_of_next_code_line(lines, line_index, ("#",))
    following_line = following_index + 1 if following_index is not None else None
    for first_line, _, kind, name in definitions:
        if first_line == following_line:
            return kind, name
    containing = [definition for definition in definitions if definition[0] <= marker_line <= definition[1]]
    if containing:
        _, _, kind, name = max(containing, key=lambda definition: definition[0])
        return kind, name
    if following_line in assignments:
        return "functions", assignments[following_line]
    return None


def _indentation(line: str) -> int:
    return len(line) - len(line.lstrip())


def _attach_marker_by_indentation(lines: list[str], line_index: int, suffix: str) -> tuple[str, str] | None:
    """Return (kind, name) of the code a marker belongs to in a TypeScript file (or a Python file that does not parse)."""
    if suffix == ".py":
        pattern, comment_starts = PYTHON_DEFINITION_PATTERN, ("#", "@")
    else:
        pattern, comment_starts = TYPESCRIPT_DEFINITION_PATTERN, ("//", "/*", "*", "@")

    def reference_of(definition: re.Match) -> tuple[str, str]:
        if suffix != ".py":
            return "components", definition.group(1)
        return ("classes" if definition.group(1) == "class" else "functions"), definition.group(2)

    following_index = _index_of_next_code_line(lines, line_index, comment_starts)
    if following_index is not None:
        definition = pattern.match(lines[following_index])
        if definition:
            return reference_of(definition)
    for definition_index in range(line_index - 1, -1, -1):
        definition = pattern.match(lines[definition_index])
        if not definition or _indentation(lines[definition_index]) >= _indentation(lines[line_index]):
            continue
        if _definition_is_still_open(lines, definition_index, line_index, comment_starts):
            return reference_of(definition)
    return None


def _definition_is_still_open(lines: list[str], definition_index: int, line_index: int, comment_starts: tuple[str, ...]) -> bool:
    """True when no line between the definition and `line_index` ends it. A line at the definition's indentation or less
    ends it, except a line of its signature, which starts with a closing bracket and opens the next block."""
    definition_indentation = _indentation(lines[definition_index])
    for line in lines[definition_index + 1:line_index]:
        stripped = line.strip()
        if not stripped or stripped.startswith(comment_starts) or _indentation(line) > definition_indentation:
            continue
        if not (stripped.startswith((")", "]", "}", ">")) and stripped.endswith(("{", "(", "[", "=>"))):
            return False
    return True


def _element_files(project_root: Path) -> dict[str, Path]:
    """Return {'type/name': spec file} for every authored element of the Product Specification."""
    specifications_root = project_root / OPENSPEC_FOLDER_NAME / SPECIFICATIONS_FOLDER_NAME
    element_files: dict[str, Path] = {}
    for element_type in ALL_ELEMENT_TYPES:
        if element_type == ELEMENT_TYPE_DATA_MODEL:
            continue
        for element in list_element_folders(specifications_root, element_type):
            spec_file = element.folder / SPECIFICATION_FILE_NAME
            if spec_file.exists():
                element_files[f"{element_type}/{element.name}"] = spec_file
    return element_files


def _requirement_names_of(spec_file: Path) -> list[str]:
    return REQUIREMENT_HEADING_PATTERN.findall(split_front_matter(spec_file.read_text(encoding="utf-8"))[1])


def scan_code_markers(project_root: Path) -> IndexResult:
    element_files = _element_files(project_root)
    elements_by_name: dict[str, list[str]] = defaultdict(list)
    for element_key in element_files:
        elements_by_name[element_key.split("/", 1)[1]].append(element_key)
    result = IndexResult()
    for source_file in _iter_source_files(project_root):
        # spec: report-a-code-marker-that-cannot-be-read :: Report a code marker that is attached to nothing
        references, unattached = _scan_file(project_root, source_file)
        result.unresolved_markers.extend(unattached)
        for reference in references:
            if "/" in reference.marker_name:
                element_key = reference.marker_name if reference.marker_name in element_files else None
            else:
                candidates = elements_by_name.get(reference.marker_name, [])
                element_key = candidates[0] if len(candidates) == 1 else None
                if len(candidates) > 1:
                    result.ambiguous_markers.append(f"{reference.reference_text}: `{reference.marker_name}` matches {', '.join(candidates)}")
                    continue
            if element_key is None:
                result.unresolved_markers.append(f"{reference.reference_text}: no element named `{reference.marker_name}`")
                continue
            if reference.requirement_name and reference.requirement_name not in _requirement_names_of(element_files[element_key]):
                result.unresolved_markers.append(
                    f"{reference.reference_text}: `{element_key}` has no requirement named `{reference.requirement_name}`")
                continue
            result.references_by_element.setdefault(element_key, []).append(reference)
    return result


def _implemented_by_for(existing: dict, references: list[CodeReference]) -> dict:
    implemented_by = {key: value for key, value in (existing or {}).items() if key not in ("functions", "classes", "components")}
    for kind in ("functions", "classes", "components"):
        values = sorted({reference.reference_text for reference in references if reference.kind == kind})
        if values:
            implemented_by[kind] = values
    return implemented_by


def _implementation_of_element(project_root: Path, spec_file: Path, references: list[CodeReference],
                               tags_oldest_first: list[str], element_key: str = "", manual_statuses: ManualStatuses | None = None) -> dict:
    """Return the implementation status keys of one element: for each requirement, its manual status when it has one, else the markers that cover it."""
    manual_statuses = manual_statuses or ManualStatuses()
    requirement_names = _requirement_names_of(spec_file)
    covering_references: dict[str | None, list[CodeReference]] = {}
    manual_versions: list[str] = []
    marked_by_hand: dict[str, str] = {}
    if requirement_names:
        whole_element_references = [reference for reference in references if reference.requirement_name is None]
        for requirement_name in requirement_names:
            manual = manual_statuses.for_requirement(element_key, requirement_name)
            if manual is not None:
                marked_by_hand[requirement_name] = manual.where
                if manual.status == MANUAL_STATUS_IMPLEMENTED:
                    covering_references[requirement_name] = []
                    manual_versions.append(manual.since)
                continue
            own_references = [reference for reference in references if reference.requirement_name == requirement_name]
            if own_references or whole_element_references:
                covering_references[requirement_name] = own_references + whole_element_references
    elif references:
        covering_references[None] = references
    total = len(requirement_names) or 1
    implemented_count = len(covering_references)
    by_hand_keys = {"requirements-marked-by-hand": len(marked_by_hand), "marked-by-hand-in": sorted({where for where in marked_by_hand.values() if where})} if marked_by_hand else {}
    if implemented_count == 0:
        return {"implementation-status": IMPLEMENTATION_STATUS_PLANNED, **by_hand_keys}
    if implemented_count < total:
        # spec: list-unfinished-elements-apart :: Name what is missing
        return {"implementation-status": IMPLEMENTATION_STATUS_PARTIAL,
                "requirements-implemented": implemented_count, "requirements-total": total,
                "requirements-missing": [name for name in requirement_names if name not in covering_references], **by_hand_keys}
    versions_by_requirement = [
        earliest_release_version([release_version_of_marker(project_root, reference.source_path, reference.marker_text)
                                  for reference in covering], tags_oldest_first)
        for covering in covering_references.values() if covering] + manual_versions
    return {"implementation-status": IMPLEMENTATION_STATUS_IMPLEMENTED,
            "implemented-in-version": latest_release_version(versions_by_requirement, tags_oldest_first), **by_hand_keys}


def _implementation_of_capability(features: list[dict], tags_oldest_first: list[str]) -> dict:
    """Roll the status of a capability up from its features."""
    implemented = [feature for feature in features if feature.get("implementation-status") == IMPLEMENTATION_STATUS_IMPLEMENTED]
    started = [feature for feature in features if feature.get("implementation-status") != IMPLEMENTATION_STATUS_PLANNED]
    if not started:
        return {"implementation-status": IMPLEMENTATION_STATUS_PLANNED}
    if len(implemented) < len(features):
        return {"implementation-status": IMPLEMENTATION_STATUS_PARTIAL,
                "features-implemented": len(implemented), "features-total": len(features),
                "features-missing": sorted(str(feature.get("name")) for feature in features if feature not in implemented)}
    return {"implementation-status": IMPLEMENTATION_STATUS_IMPLEMENTED,
            "implemented-in-version": latest_release_version([str(feature["implemented-in-version"]) for feature in implemented], tags_oldest_first)}


def implementation_status_label(front_matter: dict) -> str | None:
    """Return the status as a sentence for readers, or None when the element has no status yet."""
    status = front_matter.get("implementation-status")
    by_hand = front_matter.get("requirements-marked-by-hand")
    where = ", ".join(front_matter.get("marked-by-hand-in") or [])
    by_hand_note = f" ({by_hand} marked by hand{' in ' + where if where else ''})" if by_hand else ""
    if status == IMPLEMENTATION_STATUS_PLANNED:
        return "Planned, not implemented yet" + by_hand_note
    if status == IMPLEMENTATION_STATUS_PARTIAL:
        if "features-total" in front_matter:
            return f"Partially implemented: {front_matter.get('features-implemented')} of {front_matter.get('features-total')} features"
        return f"Partially implemented: {front_matter.get('requirements-implemented')} of {front_matter.get('requirements-total')} requirements" + by_hand_note
    if status == IMPLEMENTATION_STATUS_IMPLEMENTED:
        return f"Implemented in {front_matter.get('implemented-in-version', UNRELEASED_VERSION_LABEL)}" + by_hand_note
    return None


def count_elements_by_implementation_status(project_root: Path) -> dict[str, int]:
    """Return how many elements are implemented, partial and planned, as written in their front matter."""
    counts = {IMPLEMENTATION_STATUS_IMPLEMENTED: 0, IMPLEMENTATION_STATUS_PARTIAL: 0, IMPLEMENTATION_STATUS_PLANNED: 0}
    for spec_file in _element_files(project_root).values():
        status = split_front_matter(spec_file.read_text(encoding="utf-8"))[0].get("implementation-status", IMPLEMENTATION_STATUS_PLANNED)
        counts[status] = counts.get(status, 0) + 1
    return counts


def _problems_of_manual_statuses(project_root: Path, manual_statuses: ManualStatuses, result: IndexResult) -> list[str]:
    """Problems of the manual statuses: a malformed entry, an element or requirement that does not exist, and an implemented entry that a marker of this
    application already covers (the entry is then redundant and hides the marker)."""
    problems = list(manual_statuses.problems)
    element_files = _element_files(project_root)
    for element_key, entries in manual_statuses.by_element.items():
        if element_key not in element_files:
            problems.append(f"{MANUAL_STATUS_FILE_NAME}: no element named `{element_key}`")
            continue
        requirement_names = _requirement_names_of(element_files[element_key])
        marked_requirements = {reference.requirement_name for reference in result.references_by_element.get(element_key, [])}
        for requirement_name, manual in entries.items():
            if requirement_name != ALL_REQUIREMENTS_KEY and requirement_name not in requirement_names:
                problems.append(f"{MANUAL_STATUS_FILE_NAME}: `{element_key}` has no requirement named `{requirement_name}`")
            elif manual.status == MANUAL_STATUS_IMPLEMENTED and (None in marked_requirements or requirement_name in marked_requirements):
                problems.append(f"{MANUAL_STATUS_FILE_NAME}: `{element_key}` / `{requirement_name}` has a marker in this application; remove the manual entry")
    return problems


def compute_front_matter_updates(project_root: Path) -> tuple[dict[Path, dict], IndexResult]:
    """Return ({spec file: new front matter}, scan result) for the elements whose implemented-by or status changes."""
    result = scan_code_markers(project_root)
    manual_statuses = read_manual_statuses(project_root)
    result.manual_status_problems = _problems_of_manual_statuses(project_root, manual_statuses, result)
    tags_oldest_first = release_tags_oldest_first(project_root)
    element_files = _element_files(project_root)
    current: dict[str, dict] = {key: split_front_matter(spec_file.read_text(encoding="utf-8"))[0] for key, spec_file in element_files.items()}
    computed: dict[str, dict] = {}
    for element_key, spec_file in element_files.items():
        if not element_key.startswith(ELEMENT_TYPE_CAPABILITIES + "/"):
            computed[element_key] = _implementation_of_element(
                project_root, spec_file, result.references_by_element.get(element_key, []), tags_oldest_first, element_key, manual_statuses)
    for element_key, spec_file in element_files.items():
        if element_key.startswith(ELEMENT_TYPE_CAPABILITIES + "/"):
            capability_name = element_key.split("/", 1)[1]
            features = [{**computed[key], "name": key.split("/", 1)[1]} for key, front_matter in current.items()
                        if key in computed and front_matter.get("capability") == capability_name]
            computed[element_key] = _implementation_of_capability(features, tags_oldest_first) if features else \
                _implementation_of_element(project_root, spec_file, result.references_by_element.get(element_key, []), tags_oldest_first, element_key, manual_statuses)
    updates: dict[Path, dict] = {}
    for element_key, spec_file in element_files.items():
        front_matter = current[element_key]
        references = result.references_by_element.get(element_key, [])
        new_implemented_by = _implemented_by_for(front_matter.get("implemented-by"), references)
        changed = {key: value for key, value in front_matter.items() if key not in IMPLEMENTATION_STATUS_KEYS and key != "implemented-by"}
        if new_implemented_by:
            changed["implemented-by"] = new_implemented_by
        changed.update(computed[element_key])
        if changed != front_matter:
            updates[spec_file] = changed
    return updates, result


def index_code_for_specifications(project_root: Path) -> IndexResult:
    """Write implemented-by into the elements' front matter and rebuild the reverse views."""
    updates, result = compute_front_matter_updates(project_root)
    for spec_file, front_matter in updates.items():
        _, body_text = split_front_matter(spec_file.read_text(encoding="utf-8"))
        spec_file.write_text(join_front_matter(front_matter, body_text), encoding="utf-8")
    write_reverse_views(project_root)
    return result


def _module_of_reference(reference_text: str) -> str:
    parts = reference_text.split("::")[0].split("/")
    if len(parts) >= 4 and parts[:3] == ["backend", "app", "modules"]:
        return parts[3]
    if len(parts) >= 4 and parts[:3] == ["frontend", "src", "pages"]:
        return parts[3]
    return parts[0]


def write_reverse_views(project_root: Path) -> None:
    """Write openspec/reverse-views/ pages: which elements each module and each epic implements, and the status per epic."""
    by_module: dict[str, set[str]] = defaultdict(set)
    by_epic: dict[str, set[str]] = defaultdict(set)
    status_by_epic: dict[str, dict[str, str]] = defaultdict(dict)
    for element_key, spec_file in _element_files(project_root).items():
        front_matter, _ = split_front_matter(spec_file.read_text(encoding="utf-8"))
        implemented_by = front_matter.get("implemented-by") or {}
        for kind in ("functions", "classes", "components"):
            for reference_text in implemented_by.get(kind, []):
                by_module[_module_of_reference(reference_text)].add(element_key)
        for epic_name in (front_matter.get("origin") or {}).get("epics", []):
            if implemented_by:  # only elements that have code; the status view below lists all of them
                by_epic[str(epic_name)].add(element_key)
            status_label = implementation_status_label(front_matter)
            if status_label:
                status_by_epic[str(epic_name)][element_key] = status_label
    folder = project_root / OPENSPEC_FOLDER_NAME / REVERSE_VIEWS_FOLDER_NAME
    folder.mkdir(parents=True, exist_ok=True)
    for file_name, title, groups in (("implemented-by-module.md", "Specification elements by code module", by_module),
                                     ("implemented-by-epic.md", "Implemented specification elements by epic", by_epic)):
        lines = [f"# {title}", "", "Generated by `veloiq docs spec index-code`; do not edit.", ""]
        if not groups:
            lines += ["No specification element has code markers yet.", ""]
        for group_name in sorted(groups):
            lines += [f"## {group_name}", ""] + [f"- {element_key}" for element_key in sorted(groups[group_name])] + [""]
        (folder / file_name).write_text("\n".join(lines), encoding="utf-8")
    status_lines = ["# Implementation status by epic", "",
                    "Generated by `veloiq docs spec index-code` from the code markers and the git tags; do not edit.", ""]
    for epic_name in sorted(status_by_epic):
        status_lines += [f"## {epic_name}", ""]
        for element_key, status_label in sorted(status_by_epic[epic_name].items(), key=lambda item: (item[1].startswith("Implemented"), item[0])):
            status_lines.append(f"- {element_key}: {status_label}")
        status_lines.append("")
    (folder / "implementation-status-by-epic.md").write_text("\n".join(status_lines), encoding="utf-8")


def check_code_markers(project_root: Path) -> list[str]:
    """Return problems: unresolved or ambiguous markers, and elements whose implemented-by or implementation status is out of date."""
    updates, result = compute_front_matter_updates(project_root)
    problems = list(result.unresolved_markers) + list(result.ambiguous_markers) + list(result.manual_status_problems)
    element_keys = {spec_file: element_key for element_key, spec_file in _element_files(project_root).items()}
    problems += [f"{element_keys.get(spec_file, spec_file.parent.name)}: implemented-by or the implementation status is out of date; run `veloiq docs spec index-code`"
                 for spec_file in updates]
    return problems
