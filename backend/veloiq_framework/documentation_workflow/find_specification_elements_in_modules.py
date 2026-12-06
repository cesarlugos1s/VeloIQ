"""Find the elements of a specification, which may be grouped in modules.

A module is an OpenSpec area: a folder between the element type and the element (`specs/<type>/<module>/<name>/`), and the
`affected_areas` list of a change's `.openspec.yaml`. Features take their capability's module and the data model comes from the code, so
neither has a module folder. Every command finds elements through this file.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from veloiq_framework.documentation_workflow.workflow_constants import (
    AUTHORED_ELEMENT_TYPES, ELEMENT_TYPE_FEATURES, ENTITY_DEFINITION_FILE_NAME, SPECIFICATION_FILE_NAME,
)

#: The element types whose elements may sit in a module folder.
ELEMENT_TYPES_IN_MODULE_FOLDERS = tuple(element_type for element_type in AUTHORED_ELEMENT_TYPES if element_type != ELEMENT_TYPE_FEATURES)
#: A module is named like the code's module folder (`exception_alert`) or in lower case words joined by hyphens.
MODULE_NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")
CHANGE_METADATA_FILE_NAME = ".openspec.yaml"
CHANGE_MODULES_KEY = "affected_areas"


@dataclass(frozen=True)
class ElementFolder:
    """The folder of one element and the module it is in (empty for none)."""
    element_type: str
    name: str
    folder: Path
    module: str = ""


def _holds_an_element(folder: Path) -> bool:
    return (folder / SPECIFICATION_FILE_NAME).exists() or (folder / ENTITY_DEFINITION_FILE_NAME).exists()


def element_folder_path(specifications_root: Path, element_type: str, name: str, module: str = "") -> Path:
    """Return where the folder of an element belongs, with or without a module."""
    return specifications_root / element_type / module / name


# spec: record-modules-as-openspec-areas :: Module of a capability or entity definition
# spec: record-modules-as-openspec-areas :: Every command understands areas
def list_element_folders(specifications_root: Path, element_type: str) -> list[ElementFolder]:
    """Return the elements of one type, in and out of modules, ordered by name."""
    type_folder = specifications_root / element_type
    if not type_folder.is_dir():
        return []
    found: list[ElementFolder] = []
    for child in sorted(path for path in type_folder.iterdir() if path.is_dir()):
        if _holds_an_element(child):
            found.append(ElementFolder(element_type, child.name, child))
            continue
        found += [ElementFolder(element_type, folder.name, folder, child.name)
                  for folder in sorted(path for path in child.iterdir() if path.is_dir()) if _holds_an_element(folder)]
    return sorted(found, key=lambda element: (element.name, element.module))


def find_element_folder(specifications_root: Path, element_type: str, name: str) -> ElementFolder | None:
    """Return the folder of the element with this type and name, whatever its module."""
    return next((element for element in list_element_folders(specifications_root, element_type) if element.name == name), None)


def remove_empty_module_folder(specifications_root: Path, element_type: str, module: str) -> None:
    """Remove a module folder that no longer holds anything."""
    module_folder = specifications_root / element_type / module
    if module and module_folder.is_dir() and not any(module_folder.iterdir()):
        module_folder.rmdir()


# spec: record-modules-as-openspec-areas :: Modules of a change
def modules_of_change(change_folder: Path) -> list[str]:
    """Return the modules a change names in `affected_areas`."""
    metadata_file = change_folder / CHANGE_METADATA_FILE_NAME
    if not metadata_file.exists():
        return []
    metadata = yaml.safe_load(metadata_file.read_text(encoding="utf-8")) or {}
    return [str(module) for module in metadata.get(CHANGE_MODULES_KEY) or []]


# spec: record-modules-as-openspec-areas :: Modules of a change
def record_modules_of_change(change_folder: Path, modules: list[str]) -> None:
    """Write the modules of a change into `affected_areas`, keeping the rest of its metadata."""
    metadata_file = change_folder / CHANGE_METADATA_FILE_NAME
    metadata = (yaml.safe_load(metadata_file.read_text(encoding="utf-8")) if metadata_file.exists() else None) or {}
    metadata[CHANGE_MODULES_KEY] = list(dict.fromkeys(modules))
    metadata_file.write_text(yaml.safe_dump(metadata, sort_keys=False), encoding="utf-8")
