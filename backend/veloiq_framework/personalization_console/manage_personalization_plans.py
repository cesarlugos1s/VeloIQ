"""The rules of Describe what you want: propose a plan, draft its items, follow what is saved and roll back."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import inspect as sqlalchemy_inspect
from sqlmodel import Session, SQLModel, select

from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
    list_readable_personalization_element_types,
)
from veloiq_framework.personalization_console.personalization_drafting_contracts import (
    PersonalizationDraftingContext,
    PersonalizationLanguageModel,
    SavedPlanElement,
)
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.personalization_console.personalization_plan_models import (
    PersonalizationPlan,
    PersonalizationPlanItem,
)
from veloiq_framework.personalization_console.register_personalization_element_providers import (
    collect_personalization_element_providers,
)
from veloiq_framework.personalization_console.resolve_personalization_attachments import (
    table_names_by_model_name,
)
from veloiq_framework.utils.data_mgmt_utils import jm_log
from veloiq_framework.utils.i18n_utils import _

#: Days after which a plan with nothing saved is deleted.
DAYS_A_PLAN_WITH_NOTHING_SAVED_IS_KEPT = 30
#: States of a plan that is still worked on.
OPEN_PLAN_STATES = ("proposed", "accepted")
#: Most existing element names of one type told to the language model.
MAXIMUM_ELEMENT_NAMES_TOLD_PER_TYPE = 100


# ── The shape of the language model's answer ─────────────────────────────────

class ModelFieldsNamed(BaseModel):
    """A model an item uses, and the fields of it."""
    model: str
    fields: list[str] = Field(default_factory=list)


class ProposedPlanItem(BaseModel):
    """One element the language model proposes."""
    key: str = Field(description="A short identifier, unique in the plan")
    element_type_key: str
    title: str
    instruction: str = Field(description="What the element should do, enough to draft it on its own")
    needs: list[str] = Field(default_factory=list, description="Keys of the items that must be saved before this one")
    uses: list[ModelFieldsNamed] = Field(default_factory=list, description="The models and fields it works with")


class ProposedPlan(BaseModel):
    """The plan for one sentence."""
    items: list[ProposedPlanItem] = Field(default_factory=list)
    missing_types: list[str] = Field(default_factory=list, description="Kinds of element the sentence needs that are not offered")
    nothing_fits_reason: str = ""


# ── Providers, language model and application names ──────────────────────────

def find_personalization_language_model() -> Optional[PersonalizationLanguageModel]:
    """Return the first configured language model of the installed packages, or ``None``."""
    from veloiq_framework.access.registry import get_extensions

    for extension in get_extensions():
        language_model = getattr(extension, "personalization_language_model", None)
        if language_model is None:
            continue
        try:
            if language_model.is_available():
                return language_model
        except Exception as availability_error:
            jm_log(3, f"describe what you want: the language model of '{extension.name}' failed:", availability_error)
    return None


# spec: describe-a-personalization-in-the-personalization-console :: Types drafted from the first phase
def draftable_providers(access: PersonalizationReadAccess) -> dict:
    """Return ``{element_type_key: provider}`` of the types that are licensed and can be drafted."""
    providers = {}
    for registered in collect_personalization_element_providers():
        provider = registered.provider
        if provider.drafting is None or provider.build_creation_url is None:
            continue
        if (access.is_licensed(provider.licensed_module, registered.source_name)
                and access.is_write_allowed(provider.licensed_module, registered.source_name)):
            providers[provider.element_type_key] = provider
    return providers


def readable_model_fields(access: PersonalizationReadAccess) -> dict[str, list[str]]:
    """Return ``{table name: [field and relation names]}`` of the models the user may read."""
    from veloiq_framework.load_app_and_extension_modules import _iter_sqlmodel_subclasses

    models: dict[str, list[str]] = {}
    for model_class in _iter_sqlmodel_subclasses(SQLModel):
        if getattr(model_class, "__table__", None) is None:
            continue
        table_name = str(model_class.__tablename__)
        if table_name.startswith("veloiq_") or not access.can_read_model(table_name):
            continue
        names = [column.name for column in model_class.__table__.columns]
        try:
            names += list(sqlalchemy_inspect(model_class).attrs.keys())
        except Exception:  # a model whose mapper cannot be configured still has its columns
            pass
        models[table_name] = list(dict.fromkeys(names))
    return models


# spec: describe-a-personalization-in-the-personalization-console :: Only real types and fields
def unknown_names(referenced_fields: list, models: dict[str, list[str]]) -> list[str]:
    """Return the models and fields of *referenced_fields* that the application does not have."""
    table_names = table_names_by_model_name()
    unknown = []
    for model_name, field_name in referenced_fields:
        table_name = table_names.get(str(model_name).lower())
        if table_name not in models:
            unknown.append(str(model_name))
        elif field_name and field_name not in models[table_name]:
            unknown.append(f"{model_name}.{field_name}")
    return list(dict.fromkeys(unknown))


def _unknown_names_of_answer(answer: ProposedPlan, models: dict[str, list[str]]) -> list[str]:
    """Return the models and fields the items of *answer* use that the application does not have."""
    return unknown_names([(used.model, name) for item in answer.items for used in item.uses
                          for name in (used.fields or [""])], models)


# spec: describe-a-personalization-in-the-personalization-console :: Only real types and fields
def _ask_for_a_plan(language_model: PersonalizationLanguageModel, instructions: str, sentence: str,
                    models: dict[str, list[str]]) -> ProposedPlan:
    """Return the model's plan, asking it once more when the plan uses names the application does not have."""
    answer = language_model.answer_structured(instructions, sentence, ProposedPlan)
    unknown = _unknown_names_of_answer(answer, models)
    if not unknown:
        return answer
    corrected = language_model.answer_structured(
        f"{instructions}\n\nYour previous plan used names that do not exist: {', '.join(unknown)}. "
        "Propose it again using only the listed models and fields.", sentence, ProposedPlan)
    return corrected if len(_unknown_names_of_answer(corrected, models)) < len(unknown) else answer


# spec: describe-a-personalization-in-the-personalization-console :: What the language model is told
def describe_application_for_the_language_model(listing_context: PersonalizationListingContext,
                                                access: PersonalizationReadAccess, providers: dict,
                                                models: dict, model_name: Optional[str],
                                                saved_names: list[str]) -> str:
    """Return the instructions: the models and fields, the types and the names of existing elements.

    It holds names and descriptions only: no record of the application and no secret.
    """
    existing = {element_type.provider.element_type_key: [readable.element.name for readable in element_type.elements]
                for element_type in list_readable_personalization_element_types(listing_context, access, set(providers))}
    types = "\n".join(
        f"- {key}: {provider.drafting.description} Existing: "
        f"{', '.join(existing.get(key, [])[:MAXIMUM_ELEMENT_NAMES_TOLD_PER_TYPE]) or '-'}"
        for key, provider in providers.items())
    model_lines = "\n".join(f"- {table_name}: {', '.join(fields)}" for table_name, fields in sorted(models.items()))
    saved = f"\nAlready created for this request, do not propose again: {', '.join(saved_names)}." if saved_names else ""
    chosen = f"\nThe request is about the model {model_name}." if model_name else ""
    return ("You plan the configuration of a business application without code. Propose the smallest set of elements "
            "that does what the request asks, using only these element types, models and fields. An element that "
            "another one runs or refers to must be listed in that other element's 'needs'. When no type fits, propose "
            "nothing and say why in the language of the request. A request that only asks a question configures nothing. "
            "Write titles and instructions in the language of the request, and in them never write item keys: name an "
            "element by what it does."
            f"\n\nElement types:\n{types}\n\nModels and fields:\n{model_lines}{chosen}{saved}")


# ── Reading plans ────────────────────────────────────────────────────────────

def _items_of(session: Session, plan_id: int) -> list[PersonalizationPlanItem]:
    return list(session.exec(select(PersonalizationPlanItem).where(PersonalizationPlanItem.plan_id == plan_id)
                             .order_by(PersonalizationPlanItem.id)).all())


def read_plan_of_user(session: Session, plan_id: int, user_name: str) -> PersonalizationPlan:
    """Return the plan, or raise 404 when it is not this administrator's."""
    plan = session.get(PersonalizationPlan, plan_id)
    if plan is None or plan.user_name != user_name:
        raise HTTPException(status_code=404, detail=_("The plan was not found."))
    return plan


def read_item_of_user(session: Session, item_id: int, user_name: str) -> tuple[PersonalizationPlan, PersonalizationPlanItem]:
    """Return an item and its plan, or raise 404 when the plan is not this administrator's."""
    item = session.get(PersonalizationPlanItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail=_("The plan was not found."))
    return read_plan_of_user(session, item.plan_id, user_name), item


def _delete_plan(session: Session, plan: PersonalizationPlan) -> None:
    for item in _items_of(session, plan.id):
        session.delete(item)
    session.delete(plan)


def open_plans_of_user(session: Session, user_name: str) -> list[PersonalizationPlan]:
    """Return the administrator's unfinished plans, newest first, deleting the old ones with nothing saved."""
    plans = session.exec(select(PersonalizationPlan).where(PersonalizationPlan.user_name == user_name)
                         .order_by(PersonalizationPlan.id.desc())).all()
    oldest_kept = datetime.now(timezone.utc) - timedelta(days=DAYS_A_PLAN_WITH_NOTHING_SAVED_IS_KEPT)
    open_plans = []
    for plan in plans:
        saved = any(item.state == "saved" for item in _items_of(session, plan.id))
        created_at = plan.created_at if plan.created_at.tzinfo else plan.created_at.replace(tzinfo=timezone.utc)
        if plan.state not in OPEN_PLAN_STATES or (not saved and created_at < oldest_kept):
            _delete_plan(session, plan)
        else:
            open_plans.append(plan)
    session.commit()
    return open_plans


# spec: describe-a-personalization-in-the-personalization-console :: Incomplete plans are made known
def plan_content(session: Session, plan: PersonalizationPlan, access: PersonalizationReadAccess) -> dict:
    """Return the plan and its items as the console shows them."""
    providers = draftable_providers(access)
    items = _items_of(session, plan.id)
    by_key = {item.item_key: item for item in items}
    content_items = []
    for number, item in enumerate(items, start=1):
        provider = providers.get(item.element_type_key)
        needs = [by_key[key] for key in json.loads(item.needs_json) if key in by_key]
        content_items.append({
            "id": item.id,
            "number": number,
            "element_type_key": item.element_type_key,
            "element_type_label": _(provider.label) if provider else item.element_type_key,
            "title": item.title,
            "instruction": item.instruction,
            "needs": [items.index(needed) + 1 for needed in needs],
            "state": item.state,
            "waiting": item.state != "saved" and any(needed.state != "saved" for needed in needs),
            "problems": json.loads(item.problems_json),
        })
    remaining = [item for item in items if item.state not in ("saved", "removed")]
    saved_count = sum(1 for item in items if item.state == "saved")
    # A saved element that waits for others: what needs it, or what it needs, is missing.
    without_effect = [
        {"saved": saved.title, "missing": other.title}
        for saved in items if saved.state == "saved"
        for other in remaining if saved.item_key in json.loads(other.needs_json)
    ]
    return {
        "id": plan.id,
        "sentence": plan.sentence,
        "model_name": plan.model_name,
        "state": plan.state,
        "was_changed": plan.was_changed,
        "missing_types": json.loads(plan.missing_types_json),
        "nothing_fits_reason": plan.nothing_fits_reason,
        "items": content_items,
        "saved_count": saved_count,
        "total_count": saved_count + len(remaining),
        "incomplete": saved_count > 0 and bool(remaining),
        "without_effect": without_effect,
    }


# ── Proposing and changing a plan ────────────────────────────────────────────

def _without_cycles(needs_by_key: dict[str, list[str]]) -> dict[str, list[str]]:
    """Return *needs_by_key* without unknown keys and without the needs that would close a cycle."""
    kept: dict[str, list[str]] = {key: [] for key in needs_by_key}

    def reaches(start: str, goal: str) -> bool:
        return start == goal or any(reaches(needed, goal) for needed in kept[start])

    for key, needs in needs_by_key.items():
        for needed in needs:
            if needed in kept and not reaches(needed, key):
                kept[key].append(needed)
    return kept


# spec: describe-a-personalization-in-the-personalization-console :: Proposal of elements
# spec: describe-a-personalization-in-the-personalization-console :: Asking for a new plan
def propose_plan(session: Session, listing_context: PersonalizationListingContext, user_name: str, sentence: str,
                 model_name: Optional[str], module_name: Optional[str], replaced_plan_id: Optional[int]) -> PersonalizationPlan:
    """Ask the language model for the plan of *sentence* and store it, replacing the one it was asked from.

    Elements already saved from the replaced plan stay, and the model is told about them.
    """
    language_model = find_personalization_language_model()
    if language_model is None:
        raise HTTPException(status_code=503, detail=_("A language model is required."))
    access = PersonalizationReadAccess(listing_context)
    providers = draftable_providers(access)
    models = readable_model_fields(access)
    replaced = read_plan_of_user(session, replaced_plan_id, user_name) if replaced_plan_id else None
    saved_names = [item.title for item in _items_of(session, replaced.id) if item.state == "saved"] if replaced else []
    instructions = describe_application_for_the_language_model(
        listing_context, access, providers, models, model_name, saved_names)
    try:
        answer = _ask_for_a_plan(language_model, instructions, sentence, models)
    except Exception as model_error:
        jm_log(3, "describe what you want: the language model did not answer:", model_error)
        raise HTTPException(status_code=502, detail=_("The language model did not answer.")) from model_error

    if replaced is not None:
        _delete_plan(session, replaced)
    plan = PersonalizationPlan(
        user_name=user_name, sentence=sentence, model_name=model_name, module_name=module_name,
        missing_types_json=json.dumps(answer.missing_types), nothing_fits_reason=answer.nothing_fits_reason)
    session.add(plan)
    session.commit()
    session.refresh(plan)

    keys = [item.key[:60] for item in answer.items]
    needs = _without_cycles({item.key[:60]: [needed[:60] for needed in item.needs] for item in answer.items})
    for key, proposed in dict(zip(keys, answer.items)).items():
        referenced = [(used.model, name) for used in proposed.uses for name in (used.fields or [""])]
        problems = unknown_names(referenced, models)
        if proposed.element_type_key not in providers:
            problems.insert(0, proposed.element_type_key)
        session.add(PersonalizationPlanItem(
            plan_id=plan.id, item_key=key, element_type_key=proposed.element_type_key, title=proposed.title,
            instruction=proposed.instruction, needs_json=json.dumps(needs[key]), problems_json=json.dumps(problems)))
    session.commit()
    return plan


# spec: describe-a-personalization-in-the-personalization-console :: Review of the plan
def change_item(session: Session, user_name: str, item_id: int, instruction: Optional[str], remove: bool) -> PersonalizationPlan:
    """Change what an unsaved item should do, or remove it.

    Removing an item marks the items that need it. Editing one clears its marks:
    the draft is checked again.
    """
    plan, item = read_item_of_user(session, item_id, user_name)
    if item.state == "saved":
        raise HTTPException(status_code=409, detail=_("The element is already saved."))
    items = _items_of(session, plan.id)
    if remove:
        item.state = "removed"
        for other in items:
            if other.state != "saved" and item.item_key in json.loads(other.needs_json):
                other.problems_json = json.dumps(list(dict.fromkeys(json.loads(other.problems_json) + [item.title])))
                session.add(other)
    elif instruction and instruction.strip():
        item.instruction = instruction.strip()
        item.problems_json = "[]"
        item.draft_content_json = None
        if item.state == "drafted":
            item.state = "proposed"
        removed_keys = {other.item_key for other in items if other.state == "removed"}
        item.needs_json = json.dumps([key for key in json.loads(item.needs_json) if key not in removed_keys])
    plan.was_changed = True
    session.add(item)
    session.add(plan)
    session.commit()
    _close_when_nothing_remains(session, plan)
    return plan


def _close_when_nothing_remains(session: Session, plan: PersonalizationPlan) -> None:
    """Finish a plan whose every item is saved or removed."""
    items = _items_of(session, plan.id)
    if items and all(item.state in ("saved", "removed") for item in items):
        plan.state = "finished"
        session.add(plan)
        session.commit()


def accept_plan(session: Session, plan: PersonalizationPlan) -> None:
    """Accept a reviewed plan, so that its items can be drafted. Nothing is created."""
    plan.state = "accepted"
    session.add(plan)
    session.commit()


# ── Drafting and saving ──────────────────────────────────────────────────────

def _saved_elements_needed(items: list, item: PersonalizationPlanItem) -> tuple:
    by_key = {other.item_key: other for other in items}
    return tuple(SavedPlanElement(by_key[key].element_type_key, by_key[key].saved_element_key, by_key[key].title)
                 for key in json.loads(item.needs_json) if key in by_key and by_key[key].state == "saved")


def _drafting_context(listing_context: PersonalizationListingContext, plan: PersonalizationPlan,
                      saved_elements: tuple = ()) -> PersonalizationDraftingContext:
    return PersonalizationDraftingContext(
        request=listing_context.request, user=listing_context.user, model_name=plan.model_name,
        module_name=plan.module_name, saved_elements=saved_elements)


# spec: describe-a-personalization-in-the-personalization-console :: Drafts in dependency order
def draft_item(session: Session, listing_context: PersonalizationListingContext, user_name: str, item_id: int) -> str:
    """Draft one item of an accepted plan and return the address of the page that loads it.

    An item is drafted only after the items it needs are saved. A draft that
    names something the application does not have is marked and not opened.
    """
    plan, item = read_item_of_user(session, item_id, user_name)
    access = PersonalizationReadAccess(listing_context)
    provider = draftable_providers(access).get(item.element_type_key)
    items = _items_of(session, plan.id)
    needed = json.loads(item.needs_json)
    if (plan.state != "accepted" or item.state not in ("proposed", "drafted") or provider is None
            or json.loads(item.problems_json)):
        raise HTTPException(status_code=409, detail=_("The item cannot be drafted."))
    if any(other.item_key in needed and other.state != "saved" for other in items):
        raise HTTPException(status_code=409, detail=_("The elements this one needs are not saved yet."))
    if item.draft_content_json is None:
        context = _drafting_context(listing_context, plan, _saved_elements_needed(items, item))
        try:
            draft = provider.drafting.draft_personalization(item.instruction, context)
        except HTTPException:
            raise
        except Exception as drafting_error:
            jm_log(3, f"describe what you want: '{item.element_type_key}' could not be drafted:", drafting_error)
            raise HTTPException(status_code=502, detail=_("The draft could not be made.")) from drafting_error
        problems = unknown_names(draft.referenced_fields, readable_model_fields(access))
        if problems:
            item.problems_json = json.dumps(problems)
            session.add(item)
            session.commit()
            raise HTTPException(status_code=422, detail=_("The draft names something the application does not have."))
        item.draft_content_json = json.dumps(draft.content, default=str)
        item.state = "drafted"
        session.add(item)
        session.commit()
    build_url = provider.drafting.build_draft_url or (lambda model: provider.build_creation_url(model, None))
    # A draft that belongs to one existing element, such as a role, names its own page.
    address = json.loads(item.draft_content_json).get("page_url") or build_url(plan.model_name)
    return f"{address}{'&' if '?' in address else '?'}personalizationDraft={item.id}"


def _fingerprint(content: Optional[dict]) -> Optional[str]:
    if content is None:
        return None
    return hashlib.sha256(json.dumps(content, sort_keys=True, default=str).encode("utf-8")).hexdigest()


# spec: describe-a-personalization-in-the-personalization-console :: Approval by saving
def record_saved_element(session: Session, listing_context: PersonalizationListingContext, user_name: str,
                         item_id: int, element_key: str) -> PersonalizationPlan:
    """Mark an item as saved, after its page stored the element, and complete what the page cannot save."""
    plan, item = read_item_of_user(session, item_id, user_name)
    provider = draftable_providers(PersonalizationReadAccess(listing_context)).get(item.element_type_key)
    if provider is None or item.state != "drafted":
        raise HTTPException(status_code=409, detail=_("The item cannot be drafted."))
    if provider.drafting.read_personalization_content(element_key) is None:
        raise HTTPException(status_code=404, detail=_("The saved element was not found."))
    items = _items_of(session, plan.id)
    if provider.drafting.complete_saved_personalization is not None:
        context = _drafting_context(listing_context, plan, _saved_elements_needed(items, item))
        try:
            provider.drafting.complete_saved_personalization(
                element_key, json.loads(item.draft_content_json or "{}"), context)
        except Exception as completion_error:
            jm_log(3, f"describe what you want: '{item.element_type_key}' could not be completed:", completion_error)
    if provider.transfer is not None:
        _mark_revision_as_drafted(provider, element_key)
    item.state = "saved"
    item.saved_element_key = element_key
    item.saved_fingerprint = _fingerprint(provider.drafting.read_personalization_content(element_key))
    item.saved_order = max((other.saved_order or 0 for other in items), default=0) + 1
    session.add(item)
    session.commit()
    _close_when_nothing_remains(session, plan)
    return plan


# spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: Revisions of personalizations
def _mark_revision_as_drafted(provider, element_key: str) -> None:
    """Say in the history that a language model drafted the element just saved."""
    from veloiq_framework.personalization_console.manage_personalization_history import stored_key_of
    from veloiq_framework.personalization_console.record_personalization_revisions import label_latest_revision

    stored_key = stored_key_of(provider, element_key)
    if stored_key is not None:
        label_latest_revision(provider.element_type_key, stored_key, drafted_by_language_model=True)


def keep_plan(session: Session, plan: PersonalizationPlan) -> None:
    """Close a plan, leaving what was saved."""
    plan.state = "kept"
    session.add(plan)
    session.commit()


# spec: describe-a-personalization-in-the-personalization-console :: Discarding a plan
def discard_plan(session: Session, plan: PersonalizationPlan) -> None:
    """Delete a plan from which nothing was saved; a saved element needs Keep or Roll back."""
    if any(item.state == "saved" for item in _items_of(session, plan.id)):
        raise HTTPException(status_code=409, detail=_("Something was already saved from this plan."))
    _delete_plan(session, plan)
    session.commit()


# ── Roll back ────────────────────────────────────────────────────────────────

@dataclass
class RollBackStep:
    """One saved element of a plan, and why it cannot be deleted when it cannot."""
    item: PersonalizationPlanItem
    reason: str = ""


# spec: describe-a-personalization-in-the-personalization-console :: Roll back of an incomplete plan
def plan_roll_back_steps(session: Session, listing_context: PersonalizationListingContext,
                         plan: PersonalizationPlan) -> list[RollBackStep]:
    """Return the saved elements in the order they are deleted: the reverse of the order they were saved."""
    providers = draftable_providers(PersonalizationReadAccess(listing_context))
    saved = sorted((item for item in _items_of(session, plan.id) if item.state == "saved"),
                   key=lambda item: item.saved_order or 0, reverse=True)
    of_the_plan = {(item.element_type_key, item.saved_element_key) for item in saved}
    steps = []
    for item in saved:
        provider = providers.get(item.element_type_key)
        step = RollBackStep(item)
        if provider is None:
            step.reason = _("Its element type is not available.")
        else:
            content = provider.drafting.read_personalization_content(item.saved_element_key)
            users = [name for type_key, element_key, name in
                     provider.drafting.find_users_of_personalization(item.saved_element_key)
                     if (type_key, element_key) not in of_the_plan]
            if content is None:
                step.reason = _("It no longer exists.")
            elif _fingerprint(content) != item.saved_fingerprint:
                step.reason = _("It was changed after it was saved.")
            elif users:
                step.reason = _("It is used by: ") + ", ".join(users)
        steps.append(step)
    return steps


def roll_back_plan(session: Session, listing_context: PersonalizationListingContext,
                   plan: PersonalizationPlan) -> list[dict]:
    """Delete what the plan created, leaving and reporting what cannot be deleted."""
    providers = draftable_providers(PersonalizationReadAccess(listing_context))
    report = []
    for step in plan_roll_back_steps(session, listing_context, plan):
        deleted = False
        if not step.reason:
            try:
                providers[step.item.element_type_key].drafting.delete_personalization(
                    step.item.saved_element_key, _drafting_context(listing_context, plan))
                deleted = True
            except Exception as deletion_error:
                jm_log(3, f"describe what you want: '{step.item.title}' could not be deleted:", deletion_error)
                step.reason = str(getattr(deletion_error, "detail", "")) or _("It could not be deleted.")
        report.append({"title": step.item.title, "deleted": deleted, "reason": step.reason})
    plan.state = "rolled_back"
    session.add(plan)
    session.commit()
    return report
