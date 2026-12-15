"""Read and write the Priority of a change, kept as `priority` in the change's `.openspec.yaml`."""
from __future__ import annotations

from pathlib import Path

import yaml

from veloiq_framework.documentation_workflow.find_specification_elements_in_modules import CHANGE_METADATA_FILE_NAME
from veloiq_framework.documentation_workflow.workflow_constants import (
    ARCHIVE_FOLDER_NAME, CHANGE_PRIORITIES, CHANGES_FOLDER_NAME, DEFAULT_CHANGE_PRIORITY, OPENSPEC_FOLDER_NAME,
)

#: OpenSpec accepts tool-specific metadata keys that start with `x-` without a warning.
CHANGE_PRIORITY_KEY = "x-priority"
#: Key used before the rename; still read, and replaced when a Priority is written.
EARLIER_CHANGE_PRIORITY_KEY = "priority"
VALID_CHANGE_PRIORITY_VALUES = [value for value, _label in CHANGE_PRIORITIES]


class ChangePriorityError(Exception):
    """A Priority or a change that cannot be used."""


def _read_change_metadata(change_folder: Path) -> dict:
    metadata_file = change_folder / CHANGE_METADATA_FILE_NAME
    if not metadata_file.exists():
        return {}
    return yaml.safe_load(metadata_file.read_text(encoding="utf-8")) or {}


# spec: record-priority-of-a-change :: Record the Priority in the change metadata
def recorded_priority_of_change(change_folder: Path) -> str | None:
    """Return the `priority` value written in the change metadata, or None when it records none."""
    metadata = _read_change_metadata(change_folder)
    recorded = metadata.get(CHANGE_PRIORITY_KEY, metadata.get(EARLIER_CHANGE_PRIORITY_KEY))
    return None if recorded is None else str(recorded)


# spec: prioritize-specification-changes :: Priority of a change
def priority_of_change(change_folder: Path) -> str:
    """Return the Priority of a change: the recorded one, or the default (high) when it records none or an unknown value."""
    recorded = recorded_priority_of_change(change_folder)
    return recorded if recorded in VALID_CHANGE_PRIORITY_VALUES else DEFAULT_CHANGE_PRIORITY


# spec: record-priority-of-a-change :: Refuse an unknown Priority
def check_priority_value(priority: str) -> str:
    """Return the Priority, or raise ChangePriorityError naming the valid values."""
    if priority not in VALID_CHANGE_PRIORITY_VALUES:
        raise ChangePriorityError(f"Not a Priority: {priority}. Valid Priorities: {', '.join(VALID_CHANGE_PRIORITY_VALUES)}.")
    return priority


# spec: record-priority-of-a-change :: Record the Priority in the change metadata
def record_priority_of_change(change_folder: Path, priority: str) -> None:
    """Write the Priority into `.openspec.yaml`, keeping the rest of the metadata."""
    check_priority_value(priority)
    metadata = _read_change_metadata(change_folder)
    metadata.pop(EARLIER_CHANGE_PRIORITY_KEY, None)
    metadata[CHANGE_PRIORITY_KEY] = priority
    (change_folder / CHANGE_METADATA_FILE_NAME).write_text(yaml.safe_dump(metadata, sort_keys=False), encoding="utf-8")


# spec: record-priority-of-a-change :: Set the Priority of an existing change
def find_pending_or_archived_change_folder(project_root: Path, change_name: str) -> Path:
    """Return the folder of a pending change, or of the archived change with this name (the newest when several)."""
    changes_folder = project_root / OPENSPEC_FOLDER_NAME / CHANGES_FOLDER_NAME
    pending_folder = changes_folder / change_name
    if pending_folder.is_dir() and change_name != ARCHIVE_FOLDER_NAME:
        return pending_folder
    archive_folder = changes_folder / ARCHIVE_FOLDER_NAME
    archived_folders = sorted(folder for folder in archive_folder.glob(f"*-{change_name}") if folder.is_dir()
                              and folder.name[:-len(change_name) - 1].replace("-", "").isdigit()) if archive_folder.is_dir() else []
    if not archived_folders:
        raise ChangePriorityError(f"No pending or archived change named {change_name}.")
    return archived_folders[-1]
