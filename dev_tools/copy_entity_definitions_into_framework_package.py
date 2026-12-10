#!/usr/bin/env python3
"""Refresh the copy of the framework's entity definitions that the package carries.

Run it from the framework's virtual environment after `veloiq docs change apply` changes an entity definition:

    python dev_tools/copy_entity_definitions_into_framework_package.py

An automated test fails while the copy differs from the specification.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from veloiq_framework.documentation_workflow.read_framework_entity_definitions import (
    CARRIED_ENTITY_DEFINITIONS_FOLDER, list_definition_files_of_specification,
)


def copy_entity_definitions(specifications_root: Path, destination: Path) -> list[str]:
    """Replace the destination with one folder per entity definition of the specification; return the entity names."""
    definition_files = list_definition_files_of_specification(specifications_root)
    shutil.rmtree(destination, ignore_errors=True)
    for entity_name, definition_file in definition_files.items():
        (destination / entity_name).mkdir(parents=True)
        shutil.copy2(definition_file, destination / entity_name / definition_file.name)
    return sorted(definition_files)


if __name__ == "__main__":
    repository_root = Path(__file__).resolve().parents[1]
    copied = copy_entity_definitions(repository_root / "openspec" / "specs", CARRIED_ENTITY_DEFINITIONS_FOLDER)
    print(f"Copied {len(copied)} entity definitions into {CARRIED_ENTITY_DEFINITIONS_FOLDER}")
