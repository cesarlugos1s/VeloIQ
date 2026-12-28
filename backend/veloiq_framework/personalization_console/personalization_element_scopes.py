"""Which scopes of the console (a model, a module, the whole application) an element is listed in."""
from __future__ import annotations

from veloiq_framework.access.registry import module_key_for_model
from veloiq_framework.personalization_console.resolve_personalization_attachments import canonical_module_key
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    ReadablePersonalizationElement,
    ReadablePersonalizationElementType,
)

#: Scope of what belongs to the whole application.
APPLICATION_SCOPE = "application"
#: Scope of what names a model or a module that no longer exists.
NEEDS_ATTENTION_SCOPE = "needs_attention"


def model_scope(table_name: str) -> str:
    """Scope of the elements attached to a model."""
    return f"model:{table_name}"


def module_scope(module_key: str) -> str:
    """Scope of the elements attached to a module itself."""
    return f"module:{module_key}"


def module_models_scope(module_key: str) -> str:
    """Scope of the elements attached to a module's models and not to the module itself."""
    return f"module_models:{module_key}"


# spec: explore-personalizations-by-model-module-and-application :: Module scope
# spec: explore-personalizations-by-model-module-and-application :: Whole application scope
# spec: register-personalization-element-providers :: Elements of removed models or modules
# spec: register-personalization-element-providers :: Elements that are records of a model
def scopes_of_element(element_type: ReadablePersonalizationElementType,
                      element: ReadablePersonalizationElement) -> list[str]:
    """Return every scope the element is listed in.

    An element of several models of one module appears once in that module. An element that is a
    record of a model is also listed in that model and its module.
    """
    record_model_name = element_type.provider.record_model_name
    listed_model_names = list(dict.fromkeys([*element.model_names, *([record_model_name] if record_model_name else [])]))
    scopes = [model_scope(model_name) for model_name in listed_model_names]
    scopes.extend(module_scope(module_key) for module_key in element.module_keys)
    listed_module_keys = [canonical_module_key(module_key_for_model(model_name)) for model_name in listed_model_names]
    for module_key in dict.fromkeys(key for key in listed_module_keys if key):
        if module_key not in element.module_keys:
            scopes.append(module_models_scope(module_key))
    if element.needs_attention:
        scopes.append(NEEDS_ATTENTION_SCOPE)
    unattached = not element.module_keys and not any(
        module_key_for_model(model_name) for model_name in element.model_names)
    if element_type.provider.list_all_in_whole_application or (unattached and not element.needs_attention):
        scopes.append(APPLICATION_SCOPE)
    return scopes
