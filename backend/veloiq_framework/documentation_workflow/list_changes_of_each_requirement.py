"""Which archived change added, and which later changes modified, each requirement of an element."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from veloiq_framework.documentation_workflow.find_specification_elements_in_modules import find_element_folder
from veloiq_framework.documentation_workflow.workflow_constants import SPECIFICATION_FILE_NAME, SPECIFICATIONS_FOLDER_NAME

DELTA_SECTION_PATTERN = re.compile(r"^## (ADDED|MODIFIED|REMOVED|RENAMED) Requirements\s*$")
REQUIREMENT_HEADING_PATTERN = re.compile(r"^### Requirement: (.+?)\s*$")


@dataclass
class ChangesOfRequirement:
    """The change that added a requirement and the changes that modified it, in the order they were applied."""
    added_by: str | None = None
    modified_by: list[str] = field(default_factory=list)


def read_requirement_names_by_delta_kind(delta_text: str) -> dict[str, list[str]]:
    """Return the requirement names a delta specification lists, by section: `ADDED` and `MODIFIED`."""
    names: dict[str, list[str]] = {"ADDED": [], "MODIFIED": []}
    current_section = None
    for line in delta_text.splitlines():
        section_match = DELTA_SECTION_PATTERN.match(line)
        if section_match:
            current_section = section_match.group(1)
            continue
        heading_match = REQUIREMENT_HEADING_PATTERN.match(line)
        if heading_match and current_section in names:
            names[current_section].append(heading_match.group(1))
    return names


# spec: show-the-change-of-each-requirement-on-element-pages :: Change of each requirement
# spec: show-the-change-of-each-requirement-on-element-pages :: Stages of one element
def list_changes_of_each_requirement(archived_changes: list[tuple[str, Path]], element_type: str, element_name: str) -> dict[str, ChangesOfRequirement]:
    """Return, by requirement name, the archived change that added it and the ones that modified it.

    `archived_changes` are (change name, folder) pairs, oldest first. The delta specification of the element is read
    from each change, wherever its module folder is; a change that does not touch the element is skipped.
    """
    changes_of_requirement: dict[str, ChangesOfRequirement] = {}
    for change_name, change_folder in archived_changes:
        element = find_element_folder(change_folder / SPECIFICATIONS_FOLDER_NAME, element_type, element_name)
        if element is None or not (element.folder / SPECIFICATION_FILE_NAME).exists():
            continue
        names = read_requirement_names_by_delta_kind((element.folder / SPECIFICATION_FILE_NAME).read_text(encoding="utf-8"))
        for name in names["ADDED"]:
            changes_of_requirement.setdefault(name, ChangesOfRequirement()).added_by = change_name
        for name in names["MODIFIED"]:
            modified_by = changes_of_requirement.setdefault(name, ChangesOfRequirement()).modified_by
            if change_name not in modified_by:
                modified_by.append(change_name)
    return changes_of_requirement
