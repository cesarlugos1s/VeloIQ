"""Endpoints of Describe what you want, mounted under ``/api``. Only administrators use them."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlmodel import Session

from veloiq_framework.db import get_session
from veloiq_framework.personalization_console import manage_personalization_plans as plans
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
)
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.utils.i18n_utils import _


# spec: describe-a-personalization-in-the-personalization-console :: Sentence box in the Personalization Console
def require_personalization_administrator(request: Request) -> PersonalizationListingContext:
    """Return the request's context, refusing a user who is not an administrator."""
    context = PersonalizationListingContext(getattr(request.state, "user", None), request)
    if not PersonalizationReadAccess(context).is_administrator:
        raise HTTPException(status_code=403, detail=_("Administrator access is required."))
    return context


def _user_name(context: PersonalizationListingContext) -> str:
    user = context.user or {}
    return str(user.get("username") or user.get("sub") or user.get("user_id") or "")


router = APIRouter(prefix="/veloiq/personalization-plans", tags=["personalization-console"])


class ProposePlanRequest(BaseModel):
    """The sentence and what was chosen in the console."""
    sentence: str
    model_name: Optional[str] = None
    module_name: Optional[str] = None
    replaced_plan_id: Optional[int] = None


class ChangeItemRequest(BaseModel):
    """What an item should do now, or that it is removed."""
    instruction: Optional[str] = None
    remove: bool = False


class SavedElementRequest(BaseModel):
    """The key of the element a page saved from a draft."""
    element_key: str


def _content(session: Session, plan, context: PersonalizationListingContext) -> dict:
    return plans.plan_content(session, plan, PersonalizationReadAccess(context))


@router.get("")
def get_personalization_plans(context=Depends(require_personalization_administrator),
                              session: Session = Depends(get_session)):
    """Return whether a language model is configured and the administrator's unfinished plans."""
    open_plans = plans.open_plans_of_user(session, _user_name(context))
    return {
        "language_model_available": plans.find_personalization_language_model() is not None,
        "plans": [_content(session, plan, context) for plan in open_plans],
    }


@router.post("")
def post_personalization_plan(body: ProposePlanRequest, context=Depends(require_personalization_administrator),
                              session: Session = Depends(get_session)):
    """Propose the plan of a sentence."""
    if not body.sentence.strip():
        raise HTTPException(status_code=400, detail=_("Describe what you want."))
    plan = plans.propose_plan(session, context, _user_name(context), body.sentence.strip(), body.model_name,
                              body.module_name, body.replaced_plan_id)
    return _content(session, plan, context)


@router.patch("/items/{item_id}")
def patch_personalization_plan_item(item_id: int, body: ChangeItemRequest,
                                    context=Depends(require_personalization_administrator),
                                    session: Session = Depends(get_session)):
    """Change or remove one item."""
    plan = plans.change_item(session, _user_name(context), item_id, body.instruction, body.remove)
    return _content(session, plan, context)


@router.post("/{plan_id}/accept")
def post_accept_personalization_plan(plan_id: int, context=Depends(require_personalization_administrator),
                                     session: Session = Depends(get_session)):
    """Accept a plan so that its items can be drafted."""
    plan = plans.read_plan_of_user(session, plan_id, _user_name(context))
    plans.accept_plan(session, plan)
    return _content(session, plan, context)


@router.post("/items/{item_id}/draft")
def post_draft_personalization(item_id: int, context=Depends(require_personalization_administrator),
                               session: Session = Depends(get_session)):
    """Draft an item and return the address that opens it."""
    return {"url": plans.draft_item(session, context, _user_name(context), item_id)}


@router.get("/items/{item_id}/draft")
def get_personalization_draft(item_id: int, context=Depends(require_personalization_administrator),
                              session: Session = Depends(get_session)):
    """Return the draft a configuration page fills itself with."""
    import json

    _plan, item = plans.read_item_of_user(session, item_id, _user_name(context))
    if item.state != "drafted":
        raise HTTPException(status_code=404, detail=_("The plan was not found."))
    return {"title": item.title, "element_type_key": item.element_type_key,
            "content": json.loads(item.draft_content_json or "{}")}


@router.post("/items/{item_id}/saved")
def post_saved_personalization(item_id: int, body: SavedElementRequest,
                               context=Depends(require_personalization_administrator),
                               session: Session = Depends(get_session)):
    """Record that a page saved the drafted element."""
    plan = plans.record_saved_element(session, context, _user_name(context), item_id, body.element_key)
    return _content(session, plan, context)


@router.post("/{plan_id}/keep")
def post_keep_personalization_plan(plan_id: int, context=Depends(require_personalization_administrator),
                                   session: Session = Depends(get_session)):
    """Close a plan and keep what was saved."""
    plans.keep_plan(session, plans.read_plan_of_user(session, plan_id, _user_name(context)))
    return {}


@router.delete("/{plan_id}")
def delete_personalization_plan(plan_id: int, context=Depends(require_personalization_administrator),
                                session: Session = Depends(get_session)):
    """Discard a plan from which nothing was saved."""
    plans.discard_plan(session, plans.read_plan_of_user(session, plan_id, _user_name(context)))
    return {}


@router.get("/{plan_id}/roll-back")
def get_roll_back_preview(plan_id: int, context=Depends(require_personalization_administrator),
                          session: Session = Depends(get_session)):
    """List what a roll back would delete and what it would leave, without deleting."""
    plan = plans.read_plan_of_user(session, plan_id, _user_name(context))
    return {"elements": [{"title": step.item.title, "reason": step.reason}
                         for step in plans.plan_roll_back_steps(session, context, plan)]}


@router.post("/{plan_id}/roll-back")
def post_roll_back(plan_id: int, context=Depends(require_personalization_administrator),
                   session: Session = Depends(get_session)):
    """Delete what the plan created, after the administrator confirmed."""
    plan = plans.read_plan_of_user(session, plan_id, _user_name(context))
    return {"sentence": plan.sentence, "elements": plans.roll_back_plan(session, context, plan)}
