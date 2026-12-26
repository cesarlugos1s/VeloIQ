"""Export personalizations into one file and import them into another environment."""
from __future__ import annotations

from typing import Optional

from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
    PersonalizationReadAccess,
    list_readable_personalization_element_types,
)
from veloiq_framework.personalization_console.manage_personalization_plans import readable_model_fields, unknown_names
from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext
from veloiq_framework.personalization_console.personalization_element_scopes import (
    APPLICATION_SCOPE, model_scope, module_models_scope, module_scope, scopes_of_element,
)
from veloiq_framework.personalization_console.register_personalization_element_providers import (
    collect_personalization_element_providers,
)
from veloiq_framework.utils.data_mgmt_utils import jm_log
from veloiq_framework.utils.i18n_utils import _

#: Format of the exported file.
EXPORT_FORMAT = 1


def _writable_providers(access: PersonalizationReadAccess) -> dict:
    """Return ``{element_type_key: provider}`` of the types the user may change."""
    return {
        registered.provider.element_type_key: registered.provider
        for registered in collect_personalization_element_providers()
        if access.is_licensed(registered.provider.licensed_module, registered.source_name)
        and access.is_write_allowed(registered.provider.licensed_module, registered.source_name)}


# spec: move-personalizations-between-environments-in-the-personalization-console :: Export from the Personalization Console
def list_exportable(context: PersonalizationListingContext, model_name: Optional[str],
                    module_name: Optional[str]) -> dict:
    """Return the elements of a model, a module or the whole application, and the types that cannot be exported."""
    scopes = None
    if model_name:
        scopes = {model_scope(model_name)}
    elif module_name:
        scopes = {module_scope(module_name), module_models_scope(module_name)}
    elements, not_exportable = [], []
    for element_type in list_readable_personalization_element_types(context):
        chosen = [readable for readable in element_type.elements
                  if scopes is None or scopes.intersection(scopes_of_element(element_type, readable))
                  or APPLICATION_SCOPE in scopes]
        if not chosen:
            continue
        provider = element_type.provider
        if provider.transfer is None:
            not_exportable.append(_(provider.label))
            continue
        elements.extend({"element_type_key": provider.element_type_key, "type_label": _(provider.label),
                         "element_key": readable.element.element_key, "name": readable.element.name}
                        for readable in chosen)
    return {"elements": elements, "not_exportable": not_exportable}


def build_export_file(context: PersonalizationListingContext, chosen: list[dict]) -> dict:
    """Return the file of the chosen ``{element_type_key, element_key, name}`` elements."""
    access = PersonalizationReadAccess(context)
    providers, models = _writable_providers(access), readable_model_fields(access)
    entries, not_exported = [], []
    for element in chosen:
        provider = providers.get(element.get("element_type_key"))
        try:
            exported = provider.transfer.export_personalization(element["element_key"]) \
                if provider and provider.transfer else None
        except Exception as export_error:
            jm_log(3, f"personalization transfer: '{element}' could not be exported:", export_error)
            exported = None
        if exported is None:
            not_exported.append(element.get("name") or element.get("element_key"))
            continue
        transfer_key, definition, model_names = exported
        entries.append({"element_type_key": provider.element_type_key, "transfer_key": transfer_key,
                        "name": element.get("name") or transfer_key, "definition": definition,
                        # A list that is not a model has nothing the target could be missing.
                        "model_names": [name for name in model_names if not unknown_names([(name, "")], models)]})
    return {"format": EXPORT_FORMAT, "entries": entries, "not_exported": not_exported}


def _without_empty(definition):
    """Return a definition without its empty values: storing an element may add a field that says nothing."""
    if isinstance(definition, dict):
        return {key: _without_empty(value) for key, value in definition.items() if value is not None}
    if isinstance(definition, list):
        return [_without_empty(value) for value in definition]
    return definition


def _judge(entry: dict, providers: dict, models: dict) -> tuple[str, str]:
    """Return ``(status, reason)`` of one entry of a file: add, change, unchanged or refused."""
    provider = providers.get(entry.get("element_type_key"))
    if provider is None or provider.transfer is None:
        return "refused", _("This application cannot import this element type.")
    missing = unknown_names([(name, "") for name in entry.get("model_names") or []], models)
    if missing:
        return "refused", _("This application does not have: {names}").format(names=", ".join(missing))
    stored = provider.transfer.find_personalization(entry["transfer_key"])
    if stored is None:
        return "add", ""
    return ("unchanged" if _without_empty(stored) == _without_empty(entry["definition"]) else "change"), ""


# spec: move-personalizations-between-environments-in-the-personalization-console :: Preview before import
def preview_import(context: PersonalizationListingContext, export_file: dict) -> list[dict]:
    """Return what importing the file would do, element by element. Nothing is changed."""
    if export_file.get("format") != EXPORT_FORMAT or not isinstance(export_file.get("entries"), list):
        raise ValueError(_("This is not a file exported from the Personalization Console."))
    access = PersonalizationReadAccess(context)
    providers, models = _writable_providers(access), readable_model_fields(access)
    rows = []
    for index, entry in enumerate(export_file["entries"]):
        try:
            status, reason = _judge(entry, providers, models)
        except Exception as preview_error:
            jm_log(3, f"personalization transfer: entry {index} could not be checked:", preview_error)
            status, reason = "refused", _("The element could not be read.")
        provider = providers.get(entry.get("element_type_key"))
        rows.append({"index": index, "name": entry.get("name", ""), "status": status, "reason": reason,
                     "type_label": _(provider.label) if provider else entry.get("element_type_key", "")})
    return rows


# spec: move-personalizations-between-environments-in-the-personalization-console :: Import through the element types
def import_elements(context: PersonalizationListingContext, export_file: dict, selected: list[int]) -> list[dict]:
    """Store the selected entries, each on its own, and return the result of every one."""
    providers = _writable_providers(PersonalizationReadAccess(context))
    pending = [row for row in preview_import(context, export_file)
               if row["index"] in selected and row["status"] in ("add", "change")]
    results = {row["index"]: _import_one(context, providers, export_file["entries"][row["index"]], row)
               for row in pending}
    # An element may need another one of the same file, stored after it: try the failed ones once more.
    for row in pending:
        if not results[row["index"]]["imported"]:
            results[row["index"]] = _import_one(context, providers, export_file["entries"][row["index"]], row)
    return list(results.values())


def _import_one(context: PersonalizationListingContext, providers: dict, entry: dict, row: dict) -> dict:
    """Store one entry and return its result."""
    try:
        providers[entry["element_type_key"]].transfer.import_personalization(
            entry["transfer_key"], entry["definition"], context)
        return {**row, "imported": True, "reason": ""}
    except Exception as import_error:
        jm_log(3, f"personalization transfer: '{entry.get('name')}' could not be imported:", import_error)
        reason = str(getattr(import_error, "detail", "")) or _("The element could not be stored.")
        return {**row, "imported": False, "reason": reason}
