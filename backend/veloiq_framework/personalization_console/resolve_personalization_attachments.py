"""Turn the names personalizations are stored under into the application's models and modules."""
from __future__ import annotations

from typing import Optional


def table_names_by_model_name() -> dict[str, str]:
    """Return ``{table name or lowercase class name: table name}`` for every table model."""
    from sqlmodel import SQLModel

    from veloiq_framework.load_app_and_extension_modules import _iter_sqlmodel_subclasses

    names: dict[str, str] = {}
    table_models = [
        model_class for model_class in _iter_sqlmodel_subclasses(SQLModel)
        if getattr(model_class, "__table__", None) is not None
    ]
    for model_class in table_models:
        names.setdefault(model_class.__name__.lower(), str(model_class.__tablename__))
    # A table name wins over another model's class name.
    for model_class in table_models:
        names[str(model_class.__tablename__).lower()] = str(model_class.__tablename__)
    return names


def class_names_by_table_name() -> dict[str, str]:
    """Return ``{table name: class name}`` for every table model."""
    from sqlmodel import SQLModel

    from veloiq_framework.load_app_and_extension_modules import _iter_sqlmodel_subclasses

    return {
        str(model_class.__tablename__): model_class.__name__
        for model_class in _iter_sqlmodel_subclasses(SQLModel)
        if getattr(model_class, "__table__", None) is not None
    }


def resolve_model_table_name(model_name: str) -> Optional[str]:
    """Return the table name of the model called *model_name*, or ``None`` when there is none."""
    return table_names_by_model_name().get((model_name or "").lower())


# spec: explore-personalizations-by-model-module-and-application :: One entry per module name
def canonical_module_key(module_key: str) -> str:
    """Return the one key that stands for every module sharing the folder name of *module_key*.

    Several packages may ship a module folder of the same name. The console
    shows them as one, under the key with the most models. An unknown key is
    returned as it is.
    """
    from veloiq_framework.access.registry import get_modules

    modules = get_modules()
    if module_key not in modules:
        return module_key
    wanted = modules[module_key].name.lower()
    return max((key for key, info in modules.items() if info.name.lower() == wanted),
               key=lambda key: len(modules[key].models))


def resolve_module_key(module_name: str) -> Optional[str]:
    """Return the access-registry key of *module_name* (a key or a folder name), or ``None``."""
    from veloiq_framework.access.registry import get_modules

    modules = get_modules()
    if module_name in modules:
        return canonical_module_key(module_name)
    wanted = (module_name or "").lower()
    named = next((key for key, info in modules.items() if info.name.lower() == wanted), None)
    return canonical_module_key(named) if named else None


def resolve_resource_attachment(resource_name: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return ``(model_names, module_names)`` for what is stored under a page's resource name.

    A model or named query resource attaches to its model, a non-model data
    resource to its module (or the whole application). Any other name is kept
    as a model name, so it is reported as removed.
    """
    from veloiq_framework.non_model_data_resources.non_model_data_resource_definitions import (
        get_non_model_data_resources,
    )
    from veloiq_framework.queries import get_named_query

    table_name = resolve_model_table_name(resource_name)
    if table_name:
        return (table_name,), ()
    named_query = get_named_query(resource_name)
    if named_query is not None:
        return (str(named_query.primary_model.__tablename__),), ()
    for data_resource in get_non_model_data_resources():
        if data_resource.name == resource_name:
            return (), ((data_resource.module,) if data_resource.module else ())
    return (resource_name,), ()
