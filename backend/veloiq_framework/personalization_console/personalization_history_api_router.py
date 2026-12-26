"""Endpoints of the history of personalizations, under ``/api``. Only administrators use them."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from sqlmodel import Session

from veloiq_framework.db import get_session
from veloiq_framework.personalization_console import manage_personalization_history as history
from veloiq_framework.personalization_console.personalization_plan_api_router import (
    require_personalization_administrator,
)

router = APIRouter(prefix="/veloiq/personalization-history", tags=["personalization-console"])


@router.get("")
def get_elements_with_history(model: Optional[str] = None, module: Optional[str] = None,
                              context=Depends(require_personalization_administrator),
                              session: Session = Depends(get_session)):
    """List the elements of a model, module or the whole application that have revisions."""
    return history.list_elements_with_history(session, context, model, module)


@router.get("/revisions")
def get_revisions(element_type_key: str, element_key: str, listed: bool = False,
                  context=Depends(require_personalization_administrator),
                  session: Session = Depends(get_session)):
    """Return the revisions of one element and its current definition."""
    return history.read_history(session, context, element_type_key, element_key, listed)


@router.post("/revisions/{revision_id}/restore")
def restore_personalization_revision(revision_id: int, context=Depends(require_personalization_administrator),
                                     session: Session = Depends(get_session)):
    """Restore a revision the administrator confirmed."""
    history.restore_revision(session, context, revision_id)
    return {"restored": True}
