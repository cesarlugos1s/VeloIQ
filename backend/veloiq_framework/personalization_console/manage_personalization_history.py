"""Read the history of personalizations and restore a revision."""
from __future__ import annotations

import json
from typing import Optional

from fastapi import HTTPException
from sqlmodel import Session, select

from veloiq_framework.personalization_console import record_personalization_revisions as recording
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
)
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.personalization_console.personalization_revision_models import PersonalizationRevision
from veloiq_framework.personalization_console.register_personalization_element_providers import (
    collect_personalization_element_providers,
)
from veloiq_framework.utils.data_mgmt_utils import jm_log
from veloiq_framework.utils.i18n_utils import _


# spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: Part of the free console
def providers_with_history(access: PersonalizationReadAccess) -> dict:
    """Return ``{element_type_key: provider}`` of the licensed types whose elements can be restored."""
    return {
        registered.provider.element_type_key: registered.provider
        for registered in collect_personalization_element_providers()
        if registered.provider.transfer is not None
        and access.is_licensed(registered.provider.licensed_module, registered.source_name)
        and access.is_write_allowed(registered.provider.licensed_module, registered.source_name)}


def _provider(context: PersonalizationListingContext, element_type_key: str):
    provider = providers_with_history(PersonalizationReadAccess(context)).get(element_type_key)
    if provider is None:
        raise HTTPException(status_code=404, detail=_("This element type keeps no history."))
    return provider


def stored_key_of(provider, element_key: str) -> Optional[str]:
    """Return the key the history uses for an element the console lists."""
    try:
        exported = provider.transfer.export_personalization(element_key)
    except Exception as export_error:
        jm_log(3, f"personalization history: '{element_key}' could not be read:", export_error)
        return None
    return None if exported is None else exported[0]


# spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: History in the Personalization Console
def list_elements_with_history(session: Session, context: PersonalizationListingContext,
                               model_name: Optional[str], module_name: Optional[str]) -> list[dict]:
    """Return the elements of a scope that have revisions, deleted ones included, the latest changed first."""
    from veloiq_framework.access.registry import module_key_for_model
    from veloiq_framework.personalization_console.resolve_personalization_attachments import (
        canonical_module_key, resolve_resource_attachment,
    )

    providers = providers_with_history(PersonalizationReadAccess(context))
    elements: dict = {}
    for revision in session.exec(select(PersonalizationRevision).order_by(PersonalizationRevision.id.desc())).all():
        key = (revision.element_type_key, revision.element_key)
        if key in elements or revision.element_type_key not in providers:
            continue
        tables = [table for name in json.loads(revision.model_names_json)
                  for table in resolve_resource_attachment(name)[0]]
        if model_name and model_name not in tables:
            continue
        if module_name and module_name not in [canonical_module_key(module_key_for_model(table) or "") for table in tables]:
            continue
        elements[key] = {
            "element_type_key": revision.element_type_key, "element_key": revision.element_key,
            "type_label": _(providers[revision.element_type_key].label), "name": revision.element_name,
            "deleted": revision.operation == "deleted", "changed_at": revision.created_at.isoformat(),
        }
    return list(elements.values())


def read_history(session: Session, context: PersonalizationListingContext, element_type_key: str,
                 element_key: str, is_listed_key: bool) -> dict:
    """Return the revisions of one element and what it is now.

    ``is_listed_key`` says that *element_key* is the console's key of a listed element.
    """
    provider = _provider(context, element_type_key)
    if is_listed_key:
        element_key = stored_key_of(provider, element_key) or element_key
    return {
        "element_key": element_key,
        "current": provider.transfer.find_personalization(element_key),
        "revisions": [{
            "id": revision.id, "operation": revision.operation, "user_name": revision.user_name,
            "created_at": revision.created_at.isoformat(), "drafted": revision.is_drafted_by_language_model,
            "definition": json.loads(revision.definition_json),
        } for revision in recording.revisions_of(session, element_type_key, element_key)],
    }


# spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: Restore a revision
def restore_revision(session: Session, context: PersonalizationListingContext, revision_id: int) -> None:
    """Store a revision again, with the validation of the element's page, and record it as a new revision."""
    revision = session.get(PersonalizationRevision, revision_id)
    if revision is None:
        raise HTTPException(status_code=404, detail=_("The revision was not found."))
    provider = _provider(context, revision.element_type_key)
    element_type_key, element_key = revision.element_type_key, revision.element_key
    element_name, model_names = revision.element_name, json.loads(revision.model_names_json)
    definition = json.loads(revision.definition_json)
    existing_fields = recording.fields_of_models(model_names)
    removed = [name for name in json.loads(revision.field_names_json)
               if name.split(".", 1)[1] not in existing_fields.get(name.split(".", 1)[0], [])]
    if removed:
        raise HTTPException(status_code=422, detail=_("This application does not have: {names}").format(
            names=", ".join(removed)))
    session.rollback()  # Release the read before the element's own functions write.
    before = provider.transfer.find_personalization(element_key)
    restore = provider.transfer.restore_personalization or provider.transfer.import_personalization
    restore(element_key, definition, context)
    after = provider.transfer.find_personalization(element_key)
    latest = recording.revisions_of(session, element_type_key, element_key)
    # A save path that records itself already kept this state; the others are recorded here.
    if not latest or recording.without_empty_values(json.loads(latest[0].definition_json)) != \
            recording.without_empty_values(after) or latest[0].operation == "deleted":
        recording.record_personalization_change(element_type_key, element_key, before, after, element_name, model_names)
    session.rollback()
    recording.label_latest_revision(element_type_key, element_key, operation="restored")
