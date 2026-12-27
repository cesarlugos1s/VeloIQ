"""The inventory of the Personalization Console as plain data: the type, name and status of each element."""
from __future__ import annotations

from typing import Optional

from veloiq_framework.personalization_console.build_personalization_scope import scope_keys
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
    list_readable_personalization_element_types,
)
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.personalization_console.personalization_element_scopes import APPLICATION_SCOPE, scopes_of_element
from veloiq_framework.personalization_console.resolve_personalization_attachments import resolve_module_key
from veloiq_framework.utils.data_mgmt_utils import jm_log
from veloiq_framework.utils.i18n_utils import _


# spec: ask-questions-about-personalizations-in-the-personalization-console :: Access of the asking user
def list_personalization_inventory(context: PersonalizationListingContext, model_name: Optional[str] = None,
                                   module_name: Optional[str] = None, with_details: bool = False) -> dict:
    """Return the Personalization Elements of a model, a module or the whole application that the user may read.

    :param model_name: Table name of a model.
    :param module_name: Key or folder name of a module; ignored with a model. An unknown module has no element.
    :param with_details: Also ask each type what its listed elements do.
    :returns: ``elements`` (type, name, status and any details of each), ``types_not_listed`` and
        ``types_without_details``, so that an answer is not taken as complete when it is not.
    """
    module_key = None
    if module_name and not model_name:
        module_key = resolve_module_key(module_name)
        if module_key is None:
            return {"elements": [], "types_not_listed": [], "types_without_details": []}
    # The whole application is every element, not only those the console lists as belonging to no model.
    wanted_scopes = set(scope_keys(model_name, module_key)) - {APPLICATION_SCOPE}
    elements = []
    types_not_listed = []
    types_without_details = []
    for element_type in list_readable_personalization_element_types(context, PersonalizationReadAccess(context)):
        type_label = _(element_type.provider.label)
        if element_type.could_not_be_listed:
            types_not_listed.append(type_label)
        listed = [readable for readable in element_type.elements
                  if not wanted_scopes or wanted_scopes.intersection(scopes_of_element(element_type, readable))]
        details = {}
        if with_details and listed:
            details = _details_of_elements(element_type.provider, context, [readable.element.element_key for readable in listed])
            if details is None:
                details = {}
                types_without_details.append(type_label)
        for readable in listed:
            status = readable.element.status
            described = {"type": type_label, "name": readable.element.name, "status": _(status) if status else ""}
            if details.get(readable.element.element_key):
                described["details"] = details[readable.element.element_key]
            elements.append(described)
    return {"elements": elements, "types_not_listed": types_not_listed, "types_without_details": types_without_details}


# spec: ask-questions-about-personalizations-in-the-personalization-console :: Details of elements
def _details_of_elements(provider, context: PersonalizationListingContext, element_keys: list[str]) -> Optional[dict]:
    """Return what the elements of one type do, ``{}`` for a type that does not say, or ``None`` when asking it failed."""
    if provider.describe_personalization_elements is None:
        return {}
    try:
        return provider.describe_personalization_elements(context, element_keys)
    except Exception as describing_error:
        jm_log(3, f"personalization console: '{provider.element_type_key}' could not describe its elements:", describing_error)
        return None
