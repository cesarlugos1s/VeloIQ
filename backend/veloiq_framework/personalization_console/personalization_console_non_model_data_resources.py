"""The two read-only resources the console's tables and crosstab read."""
from __future__ import annotations

from veloiq_framework.access.registry import get_modules, module_key_for_model
from veloiq_framework.non_model_data_resources import (
    NonModelDataField,
    NonModelDataResource,
    PythonFunctionsDataSource,
)
from veloiq_framework.personalization_console.build_personalization_scope import translated_module_name
from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
    list_readable_personalization_element_types,
)
from veloiq_framework.personalization_console.personalization_element_provider import (
    PERSONALIZATION_LANE_LABELS,
    PersonalizationListingContext,
)
from veloiq_framework.personalization_console.personalization_element_scopes import (
    model_scope,
    scopes_of_element,
)
from veloiq_framework.personalization_console.resolve_personalization_attachments import (
    class_names_by_table_name,
)
from veloiq_framework.utils.i18n_utils import _

PERSONALIZATION_ELEMENTS_RESOURCE_NAME = "veloiq_personalization_elements"
PERSONALIZATION_COVERAGE_RESOURCE_NAME = "veloiq_personalization_coverage"


def module_label(module_key: str) -> str:
    """Return the translated name of a module, or the stored name of a removed one."""
    module = get_modules().get(module_key)
    return translated_module_name(module.name) if module else module_key


def model_label(table_name: str) -> str:
    """Return the translated class name of the model stored in *table_name*, or the stored name of a removed one."""
    class_name = class_names_by_table_name().get(table_name)
    return _(class_name) if class_name else table_name


def _listing_context(request_context) -> PersonalizationListingContext:
    return PersonalizationListingContext(request_context.user, request_context.request)


def _requested_element_type_keys(request) -> set[str] | None:
    """The types a list asks for through its ``type_scopes`` filter, or ``None`` for every type."""
    if request is None:
        return None
    return {value.split("|", 1)[0] for value in request.query_params.getlist("type_scopes")} or None


# spec: list-personalization-elements-by-access-and-licence :: A list collects only its type
# spec: list-personalization-elements-by-access-and-licence :: Personalization Elements as non-model data
# spec: list-personalization-elements-by-access-and-licence :: Server-side limits
def _load_personalization_element_rows(request_context) -> list[dict]:
    """One row for each element the user may see."""
    context = _listing_context(request_context)
    access = PersonalizationReadAccess(context)
    rows = []
    for element_type in list_readable_personalization_element_types(
            context, access, _requested_element_type_keys(request_context.request)):
        provider = element_type.provider
        for readable in element_type.elements:
            element = readable.element
            rows.append({
                "element_row_key": f"{provider.element_type_key}:{element.element_key}",
                "name": element.name,
                "element_type": _(provider.label),
                "element_type_key": provider.element_type_key,
                "element_key": element.element_key,
                "has_history": access.is_administrator and provider.transfer is not None,
                "lane": _(PERSONALIZATION_LANE_LABELS[provider.lane]),
                "models": [model_label(model_name) for model_name in readable.model_names],
                "modules": [module_label(module_key) for module_key in readable.module_keys],
                # "<type>|<scope>": the one filter a list of the console needs.
                "type_scopes": [f"{provider.element_type_key}|{scope}"
                                for scope in scopes_of_element(element_type, readable)],
                "status": _(element.status) if element.status else "",
                "open_url": element.open_url,
                # Only administrators are given the address that edits.
                "edit_url": element.edit_url if access.is_administrator else "",
            })
    return rows


# spec: list-personalization-elements-by-access-and-licence :: Coverage rows
def _load_personalization_coverage_rows(request_context) -> list[dict]:
    """One row for each pair of readable model and visible element type, zeros included."""
    context = _listing_context(request_context)
    access = PersonalizationReadAccess(context)
    lane_order = list(PERSONALIZATION_LANE_LABELS)
    element_types = sorted(
        (element_type for element_type in list_readable_personalization_element_types(context, access)
         if not element_type.could_not_be_listed),
        key=lambda element_type: lane_order.index(element_type.provider.lane),
    )
    elements_scopes = {
        element_type.provider.element_type_key:
            [scopes_of_element(element_type, element) for element in element_type.elements]
        for element_type in element_types
    }
    model_names = sorted(
        model_name for module in get_modules().values() for model_name in module.models
        if access.can_read_model(model_name)
    )
    rows = []
    for model_name in model_names:
        module_key = module_key_for_model(model_name)
        for element_type in element_types:
            provider = element_type.provider
            rows.append({
                "coverage_row_key": f"{model_name}:{provider.element_type_key}",
                "model": model_name,
                "module": module_label(module_key),
                "module_key": module_key,
                "element_type": _(provider.label),
                "element_type_key": provider.element_type_key,
                "lane": _(PERSONALIZATION_LANE_LABELS[provider.lane]),
                "number": sum(model_scope(model_name) in scopes
                              for scopes in elements_scopes[provider.element_type_key]),
            })
    return rows


def build_personalization_console_non_model_data_resources() -> list[NonModelDataResource]:
    """Return the elements resource and the coverage resource."""
    return [
        NonModelDataResource(
            name=PERSONALIZATION_ELEMENTS_RESOURCE_NAME,
            label="Personalizations",
            pk_fields=["element_row_key"],
            fields=[
                NonModelDataField(key="element_row_key", label="Key", show_in_list=False),
                NonModelDataField(key="name", label="Name"),
                # spec: group-personalization-element-types-by-module-group :: Only what differs in the lists
                NonModelDataField(key="element_type", label="Type", show_in_list=False),
                NonModelDataField(key="element_type_key", label="Type key", show_in_list=False),
                NonModelDataField(key="element_key", label="Element key", show_in_list=False),
                NonModelDataField(key="has_history", label="History", type="boolean", show_in_list=False),
                NonModelDataField(key="lane", label="Lane", show_in_list=False),
                NonModelDataField(key="models", label="Models", multiple=True),
                NonModelDataField(key="modules", label="Modules", multiple=True),
                NonModelDataField(key="type_scopes", label="Scopes", multiple=True, show_in_list=False),
                NonModelDataField(key="status", label="Status"),
                NonModelDataField(key="open_url", label="Page", show_in_list=False),
                NonModelDataField(key="edit_url", label="Edit page", show_in_list=False),
            ],
            data_source=PythonFunctionsDataSource(_load_personalization_element_rows),
            default_sort=("name", "asc"),
            title_fields=["name"],
            can_create=False, can_update=False, can_delete=False,
            show_analyze_section=False,
        ),
        NonModelDataResource(
            name=PERSONALIZATION_COVERAGE_RESOURCE_NAME,
            label="Personalization coverage",
            pk_fields=["coverage_row_key"],
            fields=[
                NonModelDataField(key="coverage_row_key", label="Key", show_in_list=False),
                NonModelDataField(key="model", label="Model"),
                NonModelDataField(key="module", label="Module"),
                NonModelDataField(key="module_key", label="Module key", show_in_list=False),
                NonModelDataField(key="element_type", label="Type"),
                NonModelDataField(key="element_type_key", label="Type key", show_in_list=False),
                NonModelDataField(key="lane", label="Lane"),
                NonModelDataField(key="number", label="Number", type="number", integer=True),
            ],
            data_source=PythonFunctionsDataSource(_load_personalization_coverage_rows),
            list_view_type="crosstab",
            can_create=False, can_update=False, can_delete=False,
        ),
    ]
