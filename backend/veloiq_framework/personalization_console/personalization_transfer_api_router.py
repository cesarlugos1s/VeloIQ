"""Endpoints of moving personalizations between environments, under ``/api``. Only administrators use them."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from veloiq_framework.personalization_console import manage_personalization_transfer as transfer
from veloiq_framework.personalization_console.personalization_plan_api_router import (
    require_personalization_administrator,
)

router = APIRouter(prefix="/veloiq/personalization-transfer", tags=["personalization-console"])


class ExportRequest(BaseModel):
    """The elements chosen for the file."""
    elements: list[dict]


class ImportRequest(BaseModel):
    """An exported file and, to import it, the entries chosen in the preview."""
    file: dict
    selected: list[int] = Field(default_factory=list)


@router.get("/exportable")
def get_exportable_personalizations(model: Optional[str] = None, module: Optional[str] = None,
                                    context=Depends(require_personalization_administrator)):
    """List the personalizations of a model, a module or the whole application that can be exported."""
    return transfer.list_exportable(context, model, module)


@router.post("/export")
def export_personalizations(body: ExportRequest, context=Depends(require_personalization_administrator)):
    """Return one file with the chosen personalizations."""
    return transfer.build_export_file(context, body.elements)


@router.post("/preview")
def preview_personalization_import(body: ImportRequest, context=Depends(require_personalization_administrator)):
    """Return what importing a file would add, change or refuse."""
    try:
        return transfer.preview_import(context, body.file)
    except ValueError as wrong_file:
        raise HTTPException(status_code=422, detail=str(wrong_file)) from wrong_file


@router.post("/import")
def import_personalizations(body: ImportRequest, context=Depends(require_personalization_administrator)):
    """Import the selected entries of a file and report each."""
    try:
        return transfer.import_elements(context, body.file, body.selected)
    except ValueError as wrong_file:
        raise HTTPException(status_code=422, detail=str(wrong_file)) from wrong_file
