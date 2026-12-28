"""Answer a question about a model, a module or the whole application from the Personalization Console inventory, with one language model call.

Nothing is stored: no chat, sentence or plan is created.
"""
from __future__ import annotations

import json
from collections import Counter
from typing import Optional

from fastapi import HTTPException
from pydantic import BaseModel, Field

from veloiq_framework.access.registry import get_modules
from veloiq_framework.personalization_console.build_personalization_scope import translated_module_name
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import PersonalizationReadAccess
from veloiq_framework.personalization_console.list_personalization_inventory import list_personalization_inventory
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.personalization_console.resolve_personalization_attachments import resolve_module_key
from veloiq_framework.utils.data_mgmt_utils import jm_log, jm_obtain_config
from veloiq_framework.utils.i18n_utils import _

_INSTRUCTIONS = (
    "Answer the user's question about what a business application does. "
    "Use only the inventory below, which lists its no-code personalizations: the type, name and status of each and, for "
    "some, details of what it does. When the inventory does not answer the question, say so. For an element without "
    "details only its type, name and status are known: do not guess from its name what it checks or changes. "
    "Answer briefly, in the language of the question, in Markdown without tables, images, links or HTML.\n\n"
)


class PersonalizationAnswer(BaseModel):
    """The language model's answer."""

    answer: str = Field(description="The answer to the question, in Markdown.")


# spec: ask-questions-about-personalizations-in-the-personalization-console :: Size of the inventory
def _leave_out_details_over_the_size_limit(elements: list) -> list:
    """Remove details, the largest Personalization Element Type first, until the elements fit the configured size.

    :param elements: The inventory's elements, changed in place.
    :returns: The labels of the types whose details were removed.
    """
    limit = jm_obtain_config().getint("personalization_console", "question_inventory_max_characters")
    size = len(json.dumps(elements, ensure_ascii=False))
    details_sizes = Counter()
    for element in elements:
        if "details" in element:
            details_sizes[element["type"]] += len(json.dumps({"details": element["details"]}, ensure_ascii=False))
    trimmed_types = []
    for type_label, details_size in details_sizes.most_common():
        if size <= limit:
            break
        for element in elements:
            if element["type"] == type_label:
                element.pop("details", None)
        size -= details_size
        trimmed_types.append(type_label)
    return trimmed_types


# spec: ask-questions-about-personalizations-in-the-personalization-console :: Answer from the inventory
# spec: ask-questions-about-personalizations-in-the-personalization-console :: Nothing is created by asking
def answer_question_about_personalizations(context: PersonalizationListingContext, question: str,
                                           model_name: Optional[str] = None, module_name: Optional[str] = None) -> str:
    """Return the answer to a question about the whole application, or a model or a module the user may read.

    :param model_name: Table name of the chosen model.
    :param module_name: Key or folder name of the chosen module; ignored with a model.
    :raises HTTPException: 404 without a language model or for what the user may not read, 502 when the language model call fails.
    """
    from veloiq_framework.personalization_console.manage_personalization_plans import find_personalization_language_model

    language_model = find_personalization_language_model()
    if language_model is None:
        raise HTTPException(status_code=404, detail=_("No language model is available."))
    access = PersonalizationReadAccess(context)
    readable, subject = True, "the whole application"
    if model_name:
        readable = access.can_read_model(model_name)
        subject = f"model {model_name}"
    elif module_name:
        module_key = resolve_module_key(module_name)
        readable = module_key is not None and access.can_read_module(module_key)
        subject = f"module {translated_module_name(get_modules()[module_key].name)}" if readable else ""
    # What the user may not read is refused before anything is sent to the language model.
    if not readable:
        raise HTTPException(status_code=404, detail=_("Not found."))
    inventory = list_personalization_inventory(context, model_name=model_name, module_name=module_name, with_details=True)
    types_over_the_size_limit = _leave_out_details_over_the_size_limit(inventory["elements"])
    instructions = (f"{_INSTRUCTIONS}Chosen {subject}.\nElements: {json.dumps(inventory['elements'], ensure_ascii=False)}\n"
                    f"Types that could not be listed, so the inventory is incomplete for them: "
                    f"{json.dumps(inventory['types_not_listed'], ensure_ascii=False)}\n"
                    f"Types whose details are missing because of a failure: "
                    f"{json.dumps(inventory['types_without_details'], ensure_ascii=False)}\n"
                    f"Types whose details were left out because the inventory is too large; when the question needs them, "
                    f"suggest choosing a model or a module: {json.dumps(types_over_the_size_limit, ensure_ascii=False)}")
    return _ask_the_language_model(language_model, instructions, question)


# spec: ask-questions-about-personalizations-in-the-personalization-console :: Language model cannot be reached
def _ask_the_language_model(language_model, instructions: str, question: str) -> str:
    """Ask once; a failure is logged and reported to the user as a question that could not be answered."""
    try:
        return language_model.answer_structured(instructions, question, PersonalizationAnswer).answer
    except Exception as answering_error:
        jm_log(3, "personalization console: the question could not be answered:", answering_error)
        raise HTTPException(status_code=502, detail=_(
            "The question could not be answered. The language model may need internet access.")) from answering_error
