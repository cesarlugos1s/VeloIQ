#!/usr/bin/env python3
"""Refresh the copy of the common specification workflow that `veloiq new` gives to each host application.

`docs/common-specification-workflow.md` is the only source. Run this after changing it:

    python dev_tools/copy_specification_workflow_into_scaffold.py

An automated test fails while the copy differs from the source.
"""
from __future__ import annotations

import shutil
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
COMMON_SPECIFICATION_WORKFLOW = REPOSITORY_ROOT / "docs" / "common-specification-workflow.md"
SCAFFOLD_COPY_OF_COMMON_SPECIFICATION_WORKFLOW = (
    REPOSITORY_ROOT / "backend" / "veloiq_framework" / "scaffold" / "docs" / "common-specification-workflow.md")


# spec: ship-specification-workflow-with-new-applications :: Keep one source of the workflow text
def copy_common_specification_workflow_into_scaffold() -> Path:
    """Overwrite the scaffold copy with the source text and return the path of the copy."""
    shutil.copyfile(COMMON_SPECIFICATION_WORKFLOW, SCAFFOLD_COPY_OF_COMMON_SPECIFICATION_WORKFLOW)
    return SCAFFOLD_COPY_OF_COMMON_SPECIFICATION_WORKFLOW


if __name__ == "__main__":
    print(f"Copied into {copy_common_specification_workflow_into_scaffold()}")
