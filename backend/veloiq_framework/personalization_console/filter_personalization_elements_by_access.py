"""What of the Personalization Console a user may see: licence, read access and administrator-only types."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from veloiq_framework.access.decision import ACTION_READ, ADMIN_ROLE, build_context, evaluate_access
from veloiq_framework.personalization_console.personalization_element_provider import (
    PersonalizationElement,
    PersonalizationElementProvider,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console.register_personalization_element_providers import (
    collect_personalization_element_providers,
)
from veloiq_framework.personalization_console.resolve_personalization_attachments import (
    resolve_module_key,
    table_names_by_model_name,
)
from veloiq_framework.utils.data_mgmt_utils import jm_log


class PersonalizationReadAccess:
    """The signed-in user's licence and read decisions, built once for a request."""

    def __init__(self, context: PersonalizationListingContext):
        self._access_context = build_context(context.user) if context.user is not None else None
        #: Without a signed-in user (authentication off) everything is allowed.
        self.is_administrator = context.user is None or ADMIN_ROLE in (context.user.get("roles") or [])

    def can_read_model(self, table_name: str) -> bool:
        """True when the user may read the model stored in *table_name*."""
        if self._access_context is None:
            return True
        return bool(evaluate_access(self._access_context, None, table_name, ACTION_READ))

    def can_read_module(self, module_key: str) -> bool:
        """True when the user may read the module *module_key*."""
        if self._access_context is None:
            return True
        return bool(evaluate_access(self._access_context, module_key, None, ACTION_READ))

    def is_licensed(self, module_name: str, source_name: str) -> bool:
        """True when the licensed module of a type is licensed (always for a type without one)."""
        if not module_name or self._access_context is None:
            return True
        from veloiq_framework.licensing_utils import is_module_licensed

        return is_module_licensed(module_name, self._access_context["license"], source_name or None)

    def is_write_allowed(self, module_name: str, source_name: str) -> bool:
        """True when the licence of the type's module allows adding (false in its grace period)."""
        if not module_name or self._access_context is None:
            return True
        from veloiq_framework.licensing_utils import is_module_write_allowed

        return is_module_write_allowed(module_name, self._access_context["license"], source_name or None)


@dataclass
class ReadablePersonalizationElement:
    """An element the user may see, with its attachments resolved."""

    element: PersonalizationElement
    model_names: list[str]
    module_keys: list[str]
    #: It names a model or a module that no longer exists.
    needs_attention: bool = False


@dataclass
class ReadablePersonalizationElementType:
    """One Personalization Element Type and the elements of it the user may see."""

    provider: PersonalizationElementProvider
    can_add: bool = False
    could_not_be_listed: bool = False
    elements: list[ReadablePersonalizationElement] = field(default_factory=list)


def _attached_element(element: PersonalizationElement, known_table_names: set[str]) -> ReadablePersonalizationElement:
    """Return *element* with its module names turned into keys and missing attachments flagged."""
    model_names = list(dict.fromkeys(element.model_names))
    module_keys: list[str] = []
    needs_attention = any(model_name not in known_table_names for model_name in model_names)
    for module_name in dict.fromkeys(element.module_names):
        module_key = resolve_module_key(module_name)
        if module_key is None:
            needs_attention = True
        module_keys.append(module_key or module_name)
    return ReadablePersonalizationElement(element, model_names, module_keys, needs_attention)


# spec: personalization-elements-follow-read-access-and-licence :: Read access
def _may_read_element(access: PersonalizationReadAccess, element: ReadablePersonalizationElement,
                      known_table_names: set[str]) -> bool:
    """True when the user can read every model and module the element is attached to.

    An element that names something removed has no access rule left to check, so
    only administrators see it.
    """
    if element.needs_attention:
        return access.is_administrator
    return (all(access.can_read_model(model_name) for model_name in element.model_names if model_name in known_table_names)
            and all(access.can_read_module(module_key) for module_key in element.module_keys))


# spec: only-administrators-add-personalizations :: Add controls
# spec: only-administrators-add-personalizations :: Access lane
# spec: personalization-elements-follow-read-access-and-licence :: Licence
# spec: register-personalization-element-providers :: Failing provider
def list_readable_personalization_element_types(
        context: PersonalizationListingContext,
        access: Optional[PersonalizationReadAccess] = None,
        element_type_keys: Optional[set[str]] = None) -> list[ReadablePersonalizationElementType]:
    """Return every type the user may see, each with its readable elements.

    A provider that fails is logged and returned as not listable, without
    hiding the other types. With ``element_type_keys``, only the providers of
    those types run.
    """
    access = access or PersonalizationReadAccess(context)
    known_table_names = set(table_names_by_model_name().values())
    element_types = []
    for registered in collect_personalization_element_providers():
        provider = registered.provider
        if element_type_keys is not None and provider.element_type_key not in element_type_keys:
            continue
        if not access.is_licensed(provider.licensed_module, registered.source_name):
            continue
        if provider.administrators_only and not access.is_administrator:
            continue
        element_type = ReadablePersonalizationElementType(
            provider,
            can_add=(provider.build_creation_url is not None and access.is_administrator
                     and access.is_write_allowed(provider.licensed_module, registered.source_name)),
        )
        try:
            listed = [_attached_element(element, known_table_names)
                      for element in provider.list_personalization_elements(context)]
            element_type.elements = [element for element in listed if _may_read_element(access, element, known_table_names)]
        except Exception as listing_error:
            jm_log(3, f"personalization console: '{provider.element_type_key}' could not be listed:", listing_error)
            element_type.could_not_be_listed = True
        element_types.append(element_type)
    return element_types
