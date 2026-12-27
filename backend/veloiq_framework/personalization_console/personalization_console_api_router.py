"""Endpoints of the Personalization Console, mounted under ``/api``. None of them stores anything."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from veloiq_framework.access.registry import get_modules
from veloiq_framework.personalization_console.answer_questions_about_personalizations import (
    answer_question_about_personalizations,
)
from veloiq_framework.personalization_console.build_personalization_map import build_personalization_map
from veloiq_framework.personalization_console.build_personalization_scope import (
    build_personalization_scope,
    translated_module_name,
)
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
)
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext

router = APIRouter(tags=["personalization-console"])


def _listing_context(request: Request) -> PersonalizationListingContext:
    return PersonalizationListingContext(getattr(request.state, "user", None), request)


@router.get("/veloiq/personalization-console/scope")
def get_personalization_scope(request: Request, model: Optional[str] = None, module: Optional[str] = None):
    """Return the modules and the groups of one model, one module or the whole application."""
    return build_personalization_scope(_listing_context(request), model_name=model, module_key=module)


@router.get("/veloiq/personalization-console/map")
def get_personalization_map(request: Request, title: str = "", model: Optional[str] = None,
                            module: Optional[str] = None):
    """Return the map of a model or a module as chart HTML and its nodes; empty for one the user may not read.

    """
    context = _listing_context(request)
    access = PersonalizationReadAccess(context)
    readable = ((model and access.can_read_model(model))
                or (not model and module in get_modules() and access.can_read_module(module)))
    if not readable:
        return {"html": "", "nodes": []}
    if not title:
        title = model or translated_module_name(get_modules()[module].name)
    return build_personalization_map(context, title, model_name=model, module_key=module)


class PersonalizationQuestion(BaseModel):
    """A question about a model, a module or, with neither, the whole application."""

    question: str = Field(min_length=1, max_length=1000)
    model: Optional[str] = None
    module: Optional[str] = None


@router.post("/veloiq/personalization-console/question")
def ask_about_personalizations(request: Request, asked: PersonalizationQuestion):
    """Return the answer to a question about the chosen model, module or whole application."""
    return {"answer": answer_question_about_personalizations(
        _listing_context(request), asked.question, model_name=asked.model, module_name=asked.module)}
