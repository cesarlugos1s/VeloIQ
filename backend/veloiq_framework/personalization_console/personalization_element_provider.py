"""The contract between the Personalization Console and the packages that list elements in it.

Labels and statuses are msgids, translated with ``_()`` when they are served,
so each package keeps their translations in its own catalogs.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping, Optional


class PersonalizationLane:
    """The lanes Personalization Element Types are grouped by."""

    BEHAVIOUR = "behaviour"
    USER_INTERFACE = "user_interface"
    ANSWERS_AND_DATA = "answers_and_data"
    ACCESS = "access"


#: Label (msgid) of each lane, in the order the console shows them.
PERSONALIZATION_LANE_LABELS = {
    PersonalizationLane.BEHAVIOUR: "Behaviour",
    PersonalizationLane.USER_INTERFACE: "User Interface",
    PersonalizationLane.ANSWERS_AND_DATA: "Answers and data",
    PersonalizationLane.ACCESS: "Access",
}


@dataclass(frozen=True)
class PersonalizationListingContext:
    """What a provider may need about the request it lists elements for.

    :param user: The signed-in user's request dict, or ``None`` when authentication is off.
    :param request: The HTTP request, when there is one.
    """

    user: Optional[Mapping[str, Any]] = None
    request: Any = None


# spec: register-personalization-element-providers :: Content of a Personalization Element
@dataclass
class PersonalizationElement:
    """One personalization of the application.

    :param element_key: Unique among the elements of its type.
    :param name: Shown as it is (data written by an administrator or developer).
    :param status: Msgid of the element's state, or empty.
    :param model_names: Table names of the models it is attached to.
    :param module_names: Keys (``<source>:<module>``) or folder names of the modules it is attached to.
    :param open_url: Frontend address that opens it, or empty when it has no page.
    :param edit_url: Frontend address that edits it, or empty when it has no page.

    An element with no model and no module belongs to the whole application.
    """

    element_key: str
    name: str
    status: str = ""
    model_names: Iterable[str] = field(default_factory=tuple)
    module_names: Iterable[str] = field(default_factory=tuple)
    open_url: str = ""
    edit_url: str = ""


# spec: register-personalization-element-providers :: Content of a provider
@dataclass(frozen=True)
class PersonalizationElementProvider:
    """One Personalization Element Type and how to list and create its elements.

    :param element_type_key: Unique across every installed package.
    :param label: Msgid of the type's name.
    :param lane: One of :class:`PersonalizationLane`.
    :param list_personalization_elements: ``(context) -> [PersonalizationElement]``.
    :param build_creation_url: ``(model_name, module_name) -> address or None``; both
        are ``None`` for the whole application. Leave out when no page creates the type.
    :param licensed_module: Module that must be licensed, or empty when the type is free.
    :param administrators_only: Whether only administrators see the type.
    :param list_all_in_whole_application: Whether the whole application lists every
        element of the type, with its module, and not only the unattached ones.
    :param record_model_name: Table name of the model whose records are the elements of the type, when there is one.
        Choosing that model or its module lists every element, whatever the element is attached to.
    :param drafting: A :class:`~veloiq_framework.personalization_console.personalization_drafting_contracts.PersonalizationDraftingSupport`
        when Describe what you want can draft the type.
    :param describe_personalization_elements: ``(context, element_keys) -> {element_key: text}`` saying what the elements do,
        called only when a user asks a question, for elements that user may read. The text holds no secret and no record.
    :param module_group: Msgid of the licence module group of the type's module, as its package names it.
    :param transfer: A :class:`~veloiq_framework.personalization_console.personalization_transfer_contracts.PersonalizationTransferSupport`
        when the type can move between environments.
    """

    element_type_key: str
    label: str
    lane: str
    list_personalization_elements: Callable[[PersonalizationListingContext], list]
    build_creation_url: Optional[Callable[[Optional[str], Optional[str]], Optional[str]]] = None
    licensed_module: str = ""
    administrators_only: bool = False
    list_all_in_whole_application: bool = False
    drafting: Any = None
    module_group: str = ""
    # spec: ask-questions-about-personalizations-in-the-personalization-console :: Details of elements
    describe_personalization_elements: Optional[Callable] = None
    transfer: Any = None
    # spec: register-personalization-element-providers :: Elements that are records of a model
    record_model_name: str = ""


@dataclass(frozen=True)
class CodeSetProtectionBadge:
    """A protection a developer set in code on a model (revision history, masked fields, ...).

    :param model_name: Table name of the protected model.
    :param label: Msgid of the protection.
    """

    model_name: str
    label: str
