"""What the Explore view shows of one scope: its groups, their counts and add addresses."""
from __future__ import annotations

from typing import Optional

from veloiq_framework.access.registry import get_modules
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
    ReadablePersonalizationElementType,
    list_readable_personalization_element_types,
)
from veloiq_framework.personalization_console.personalization_element_provider import (
    PERSONALIZATION_LANE_LABELS,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console.personalization_element_scopes import (
    APPLICATION_SCOPE,
    NEEDS_ATTENTION_SCOPE,
    model_scope,
    module_models_scope,
    module_scope,
    scopes_of_element,
)
from veloiq_framework.personalization_console.register_personalization_element_providers import (
    collect_code_set_protection_badges,
)
from veloiq_framework.personalization_console.resolve_personalization_attachments import canonical_module_key
from veloiq_framework.utils.i18n_utils import _


def translated_module_name(module_name: str) -> str:
    """Return a module folder's name as the application menu shows it, translated."""
    return _(module_name.replace("_", " ").title())

def _a_language_model_is_available() -> bool:
    # Imported here: the plans module imports this one.
    from veloiq_framework.personalization_console.manage_personalization_plans import find_personalization_language_model

    return find_personalization_language_model() is not None


#: Group of a type whose package declares none (a package older than the grouping).
UNDECLARED_MODULE_GROUP = "Other"


# spec: explore-personalizations-by-model-module-and-application :: One entry per module name
def readable_modules_and_models(access: PersonalizationReadAccess) -> list[dict]:
    """Return the modules and models the user may read, for the left panel, one entry per module name."""
    entries: dict[str, dict] = {}
    for module_key, module in sorted(get_modules().items(), key=lambda item: item[1].name.lower()):
        model_names = {model_name for model_name in module.models if access.can_read_model(model_name)}
        if not model_names and not access.can_read_module(module_key):
            continue
        key = canonical_module_key(module_key)
        entry = entries.setdefault(key, {"key": key, "name": module.name,
                                         "label": translated_module_name(module.name), "models": set()})
        entry["models"] |= model_names
    return [{**entry, "models": sorted(entry["models"])} for entry in entries.values()]


def scope_keys(model_name: Optional[str], module_key: Optional[str]) -> list[str]:
    """Return the scopes a model, a module or (with neither) the whole application covers."""
    if model_name:
        return [model_scope(model_name)]
    if module_key:
        return [module_scope(module_key), module_models_scope(module_key)]
    return [APPLICATION_SCOPE]


def _count_elements(element_type: ReadablePersonalizationElementType, wanted_scope: str) -> int:
    return sum(wanted_scope in scopes_of_element(element_type, element) for element in element_type.elements)


# spec: explore-personalizations-by-model-module-and-application :: Groups by module group and type
# spec: add-personalizations-from-the-console :: Preselected model or module
def build_personalization_scope(context: PersonalizationListingContext, model_name: Optional[str] = None,
                                module_key: Optional[str] = None) -> dict:
    """Return the modules, the groups of the chosen scope and the code-set badges.

    :param model_name: Table name of the chosen model.
    :param module_key: Key of the chosen module; ignored with a model.
    """
    access = PersonalizationReadAccess(context)
    module_name = get_modules()[module_key].name if module_key in get_modules() else None
    groups = []
    needs_attention_groups = []
    for element_type in list_readable_personalization_element_types(context, access):
        provider = element_type.provider
        add_url = None
        if element_type.can_add:
            add_url = provider.build_creation_url(model_name, None if model_name else module_name)
        group = {
            "element_type_key": provider.element_type_key,
            "label": _(provider.label),
            "lane": provider.lane,
            "lane_label": _(PERSONALIZATION_LANE_LABELS[provider.lane]),
            "module_group": provider.module_group or UNDECLARED_MODULE_GROUP,
            "module_group_label": _(provider.module_group or UNDECLARED_MODULE_GROUP),
            "add_url": add_url,
            "could_not_be_listed": element_type.could_not_be_listed,
            "lists": [
                {"scope": wanted_scope, "count": _count_elements(element_type, wanted_scope)}
                for wanted_scope in scope_keys(model_name, module_key)
            ],
        }
        groups.append(group)
        if not model_name and not module_key:
            removed_count = _count_elements(element_type, NEEDS_ATTENTION_SCOPE)
            if removed_count:
                needs_attention_groups.append(
                    {**group, "add_url": None, "lists": [{"scope": NEEDS_ATTENTION_SCOPE, "count": removed_count}]})
    # Types of one module group stay together, the groups in the order their first type is registered.
    group_order = list(dict.fromkeys(group["module_group"] for group in groups))
    groups.sort(key=lambda group: group_order.index(group["module_group"]))
    return {
        "is_administrator": access.is_administrator,
        "can_ask_questions": _a_language_model_is_available(),
        "modules": readable_modules_and_models(access),
        "groups": groups,
        "needs_attention_groups": needs_attention_groups,
        "badges": [
            {"model": badge.model_name, "label": _(badge.label)}
            for badge in collect_code_set_protection_badges() if access.can_read_model(badge.model_name)
        ],
    }
