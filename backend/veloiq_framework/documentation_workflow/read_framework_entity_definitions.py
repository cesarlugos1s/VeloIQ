"""The entity definitions of the VeloIQ framework, which specifications of extension packages and host applications point to.

An installation from the framework's repository reads them from the repository's specification. An installed package has no
specification, so it carries a copy in `framework_entity_definitions/<Entity>/definition.md`, refreshed with
`dev_tools/copy_entity_definitions_into_framework_package.py`.
"""
from __future__ import annotations

from pathlib import Path

from veloiq_framework.documentation_workflow.find_specification_elements_in_modules import list_element_folders
from veloiq_framework.documentation_workflow.workflow_constants import (
    ELEMENT_TYPE_ENTITY_DEFINITIONS, ENTITY_DEFINITION_FILE_NAME, OPENSPEC_FOLDER_NAME, SPECIFICATIONS_FOLDER_NAME,
)

CARRIED_ENTITY_DEFINITIONS_FOLDER = Path(__file__).resolve().parent / "framework_entity_definitions"
# The framework package inside its repository: how both the installation and a specification folder are recognised.
PACKAGE_FOLDER_IN_REPOSITORY = Path("backend") / "veloiq_framework"
FRAMEWORK_DEFINITIONS_LABEL = "VeloIQ framework"


def find_repository_specifications_folder() -> Path | None:
    """Return `openspec/specs` of the framework's repository when the running package sits in it, otherwise None."""
    package_folder = Path(__file__).resolve().parents[1]
    repository_root = package_folder.parents[1]
    specifications_folder = repository_root / OPENSPEC_FOLDER_NAME / SPECIFICATIONS_FOLDER_NAME
    return specifications_folder if package_folder == repository_root / PACKAGE_FOLDER_IN_REPOSITORY and specifications_folder.is_dir() else None


def list_definition_files_of_specification(specifications_root: Path) -> dict[str, Path]:
    """Return {entity name: its `definition.md`} of one specification, in and out of modules."""
    return {element.name: element.folder / ENTITY_DEFINITION_FILE_NAME
            for element in list_element_folders(specifications_root, ELEMENT_TYPE_ENTITY_DEFINITIONS)
            if (element.folder / ENTITY_DEFINITION_FILE_NAME).exists()}


# spec: point-to-framework-entity-definitions :: Framework definitions travel with the package
def list_framework_definition_files() -> dict[str, Path]:
    """Return {entity name: its `definition.md`} of the installed framework, without a network connection or a project setting."""
    repository_specifications = find_repository_specifications_folder()
    if repository_specifications is not None:
        return list_definition_files_of_specification(repository_specifications)
    return {definition_file.parent.name: definition_file
            for definition_file in sorted(CARRIED_ENTITY_DEFINITIONS_FOLDER.glob(f"*/{ENTITY_DEFINITION_FILE_NAME}"))}


def is_framework_specification(specifications_root: Path) -> bool:
    """Whether `openspec/specs` is the one of the VeloIQ framework itself."""
    return (specifications_root.resolve().parents[1] / PACKAGE_FOLDER_IN_REPOSITORY / "__init__.py").is_file()


# spec: point-to-framework-entity-definitions :: Only the framework's definitions are shared
def list_definition_files_shared_with(specifications_root: Path) -> dict[str, Path]:
    """Return the framework definitions a specification may point to: none for the framework's own specification."""
    return {} if is_framework_specification(specifications_root) else list_framework_definition_files()
