"""What a package implements so that Describe what you want can draft its personalizations.

A :class:`PersonalizationElementProvider` becomes draftable by giving it a
:class:`PersonalizationDraftingSupport`; an extension offers its language model
through ``VeloIQExtension.personalization_language_model``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Optional


# spec: describe-a-personalization-in-the-personalization-console :: Language model availability
class PersonalizationLanguageModel:
    """The language model connection an installed package registers."""

    def is_available(self) -> bool:
        """True when a language model is configured."""
        raise NotImplementedError

    def answer_structured(self, instructions: str, request_text: str, answer_schema: type) -> Any:
        """Return the model's answer as an instance of the pydantic *answer_schema*."""
        raise NotImplementedError


@dataclass(frozen=True)
class SavedPlanElement:
    """An element of the plan that the administrator already saved."""

    element_type_key: str
    element_key: str
    name: str


@dataclass(frozen=True)
class PersonalizationDraftingContext:
    """What a provider may need to draft, complete or delete an element.

    :param request: The HTTP request of the administrator.
    :param user: The signed-in user's request dict, or ``None`` when authentication is off.
    :param model_name: Table name of the chosen model, or ``None``.
    :param module_name: Folder name of the chosen module, or ``None``.
    :param saved_elements: The elements this draft needs, as they were saved.
    """

    request: Any = None
    user: Optional[Mapping[str, Any]] = None
    model_name: Optional[str] = None
    module_name: Optional[str] = None
    saved_elements: tuple = ()


@dataclass
class DraftedPersonalization:
    """A draft for one configuration page.

    :param content: What the page fills itself with; its shape belongs to the page.
    :param referenced_fields: ``(model, field)`` pairs the draft names, checked
        against the application; an empty field checks the model only.
    """

    content: dict
    referenced_fields: list = field(default_factory=list)


@dataclass(frozen=True)
class PersonalizationDraftingSupport:
    """How one Personalization Element Type is drafted and rolled back.

    :param description: What elements of the type do, told to the language model.
    :param draft_personalization: ``(instruction, context) -> DraftedPersonalization``.
    :param read_personalization_content: ``(element_key) -> dict`` of the stored
        element, or ``None`` when it does not exist. Used to detect later changes.
    :param delete_personalization: ``(element_key, context)``, with the validation
        of the type's page.
    :param find_users_of_personalization: ``(element_key) -> [(element_type_key,
        element_key, name)]`` of what uses the element.
    :param complete_saved_personalization: ``(element_key, content, context)``,
        for what a page cannot save itself (links to elements saved before).
    :param build_draft_url: ``(model_name) -> address`` of the page that loads a
        draft; the creation address of the type when left out.
    """

    description: str
    draft_personalization: Callable
    read_personalization_content: Callable
    delete_personalization: Callable
    find_users_of_personalization: Callable = lambda element_key: []
    complete_saved_personalization: Optional[Callable] = None
    build_draft_url: Optional[Callable] = None
