"""Read the operations of an OpenAPI description (3.x or Swagger 2) in two steps.

Listing the operations touches no schema, so it stays small for any description. Describing reads the parameters, request body and output
of the operations the administrator chose.
"""
from __future__ import annotations

import json
from typing import Any, Iterator

from veloiq_framework.utils.i18n_utils import _

from .openapi_connection_suggestions import suggest_connection_settings
from .openapi_description_reading import OpenApiDescriptionError, fetch_openapi_description, load_openapi_description
from .openapi_schema_expansion import MAXIMUM_STORED_SCHEMA_CHARACTERS, expand_schema_within_budget, follow_local_reference

__all__ = ["OpenApiDescriptionError", "describe_operations_of_description", "fetch_openapi_description", "list_operations_of_description",
           "preview_openapi_content"]

HTTP_METHODS = ("get", "post", "put", "patch", "delete")
JSON_CONTENT_TYPE = "application/json"
URL_ENCODED_CONTENT_TYPE = "application/x-www-form-urlencoded"
MULTIPART_CONTENT_TYPE = "multipart/form-data"
MAXIMUM_WARNINGS = 50
#: Longest parameter description kept when the parameters alone would not fit the stored schema.
SHORTENED_DESCRIPTION_CHARACTERS = 200


def _bounded_warnings(warnings: list[str]) -> list[str]:
    unique = list(dict.fromkeys(warnings))
    if len(unique) <= MAXIMUM_WARNINGS:
        return unique
    return [*unique[:MAXIMUM_WARNINGS], _("{count} more warnings are not shown.").format(count=len(unique) - MAXIMUM_WARNINGS)]


def _iterate_operations(description: dict[str, Any], warnings: list[str]) -> Iterator[tuple[str, str, dict, dict]]:
    """Yield (path, method, path item, operation), noting the paths that are described in another file."""
    for path, raw_path_item in (description.get("paths") or {}).items():
        path_item = follow_local_reference(raw_path_item, description)
        if not isinstance(path_item, dict):
            continue
        if isinstance(path_item.get("$ref"), str):
            warnings.append(_("The path {path} was not read: it is described in another file.").format(path=path))
        for method in HTTP_METHODS:
            operation = path_item.get(method)
            if isinstance(operation, dict):
                yield str(path), method, path_item, operation


def _listed_operation(path: str, method: str, operation: dict) -> dict[str, Any]:
    """The fields of an operation that need no schema."""
    description = str(operation.get("description") or operation.get("summary") or "")
    return {
        "name": str(operation.get("operationId") or f"{method.upper()} {path}"),
        "method": method.upper(),
        "path": path,
        "summary": str(operation.get("summary") or description),
        "description": description,
        "tags": [str(tag) for tag in operation.get("tags") or []],
        "source": "openapi_import",
    }


# spec: import-and-record-api-operations :: Say what was left out
# spec: openapi-import-stays-within-bounded-memory :: Bounded preview
def preview_openapi_content(content: str, description_address: str | None = None) -> dict[str, Any]:
    """List every operation without its schemas, with warnings and suggestions for the connection.

    :raises OpenApiDescriptionError: When the content is not an OpenAPI description or is too large.
    """
    description = load_openapi_description(content)
    warnings: list[str] = []
    operations: list[dict[str, Any]] = []
    for path, method, _path_item, operation in _iterate_operations(description, warnings):
        try:
            operations.append(_listed_operation(path, method, operation))
        except Exception as unreadable:  # one broken operation must not hide the others
            warnings.append(_("{method} {path} was left out: {reason}").format(method=method.upper(), path=path, reason=unreadable))
    if not operations:
        warnings.append(_("The description declares no paths.") if not description.get("paths") else _("No operation of the description could be read."))
    suggestions, suggestion_warnings = suggest_connection_settings(description, description_address)
    return {"operations": operations, "warnings": _bounded_warnings(warnings + suggestion_warnings), "suggestions": suggestions}


# spec: import-and-record-api-operations :: Operation import
def list_operations_of_description(content: str) -> list[dict[str, Any]]:
    """List every operation of an OpenAPI description, without its schemas.

    :raises OpenApiDescriptionError: When the content is not an OpenAPI description.
    """
    return preview_openapi_content(content)["operations"]


def _preferred_content_type(content_types: list[str]) -> str | None:
    """The content type recorded when several are declared: JSON first, then form-encoded, then multipart."""
    if not content_types:
        return None
    by_media_type = {str(content_type).split(";")[0].strip().lower(): content_type for content_type in content_types}
    for wanted in (JSON_CONTENT_TYPE, "*/*"):
        if wanted in by_media_type:
            return by_media_type[wanted]
    for media_type, content_type in by_media_type.items():
        if media_type.endswith("+json"):
            return content_type
    for wanted in (URL_ENCODED_CONTENT_TYPE, MULTIPART_CONTENT_TYPE):
        if wanted in by_media_type:
            return by_media_type[wanted]
    return content_types[0]


# spec: import-and-record-api-operations :: Allowed values and full descriptions are kept
def _described_parameter(parameter: dict, root: dict) -> dict[str, Any]:
    schema = follow_local_reference(parameter.get("schema") or {}, root)
    parameter_type = schema.get("type") or parameter.get("type") or "string"
    if isinstance(parameter_type, list):  # OpenAPI 3.1 can name several types, one of them "null"
        parameter_type = next((name for name in parameter_type if name != "null"), "string")
    described = {
        "name": parameter.get("name", ""),
        "type": parameter_type,
        "required": bool(parameter.get("required", False)),
        "description": parameter.get("description", ""),
        "default": schema.get("default", parameter.get("default", "")),
    }
    items = follow_local_reference(schema.get("items") or parameter.get("items") or {}, root)
    allowed_values = schema.get("enum") or parameter.get("enum") or (items.get("enum") if isinstance(items, dict) else None)
    if allowed_values:
        described["allowed_values"] = allowed_values
    return described


# spec: import-and-record-api-operations :: Every request body is recorded
def _request_body(operation: dict, swagger_parameters: list[dict], root: dict) -> tuple[Any, str | None]:
    """The unexpanded schema of the request body and its content type, however the description declares it."""
    request_body = follow_local_reference(operation.get("requestBody") or {}, root)
    content = request_body.get("content") or {}
    if content:
        content_type = _preferred_content_type(list(content))
        schema = (content.get(content_type) or {}).get("schema") or {}
        return schema, JSON_CONTENT_TYPE if content_type == "*/*" else content_type
    if request_body.get("$ref"):  # the body is described in another file
        return request_body, JSON_CONTENT_TYPE
    consumes = [str(content_type) for content_type in operation.get("consumes") or root.get("consumes") or []]
    body_parameter = next((parameter for parameter in swagger_parameters if parameter.get("in") == "body"), None)
    if body_parameter is not None:
        content_type = _preferred_content_type(consumes)
        return body_parameter.get("schema") or {}, JSON_CONTENT_TYPE if content_type in (None, "*/*") else content_type
    form_parameters = [parameter for parameter in swagger_parameters if parameter.get("in") == "formData"]
    if not form_parameters:
        return None, None
    properties = {
        str(parameter.get("name", "")): {key: parameter[key] for key in ("type", "format", "description", "enum", "items", "default") if key in parameter}
        for parameter in form_parameters
    }
    schema = {"type": "object", "properties": properties}
    required = [str(parameter.get("name", "")) for parameter in form_parameters if parameter.get("required")]
    if required:
        schema["required"] = required
    has_file = any(parameter.get("type") == "file" for parameter in form_parameters)
    is_multipart_only = MULTIPART_CONTENT_TYPE in consumes and URL_ENCODED_CONTENT_TYPE not in consumes
    return schema, MULTIPART_CONTENT_TYPE if has_file or is_multipart_only else URL_ENCODED_CONTENT_TYPE


def _text_length(value: Any) -> int:
    return len(json.dumps(value, ensure_ascii=False, default=str))


def _shorten_parameters(collected: dict[str, Any]) -> bool:
    """Make the parameter lists fit half of the stored schema, leaving the other half for the body; True when something was cut."""
    half = MAXIMUM_STORED_SCHEMA_CHARACTERS // 2
    if _text_length(collected) <= half:
        return False
    parameters = [parameter for location in ("path", "query", "header") for parameter in collected[location]]
    for parameter in parameters:
        parameter["description"] = str(parameter.get("description", ""))[:SHORTENED_DESCRIPTION_CHARACTERS]
    if _text_length(collected) > half:
        for parameter in parameters:
            parameter.pop("allowed_values", None)
            parameter["description"] = ""
            parameter["default"] = ""
    while _text_length(collected) > half:
        longest = max(("header", "query", "path"), key=lambda location: len(collected[location]))
        collected[longest].pop()
    return True


def _parameters_schema(path_item: dict, operation: dict, root: dict) -> tuple[str | None, bool, set[str]]:
    """Collect path, query and header parameters and the request body into one JSON text.

    :returns: The text, whether something was cut short, and the references to other files that were not read.
    """
    declared: dict[tuple[str, str], dict] = {}
    external_references: set[str] = set()
    for raw_parameter in [*(path_item.get("parameters") or []), *(operation.get("parameters") or [])]:
        parameter = follow_local_reference(raw_parameter, root)
        if not isinstance(parameter, dict):
            continue
        if isinstance(parameter.get("$ref"), str):
            external_references.add(parameter["$ref"])
            continue
        declared[(str(parameter.get("in")), str(parameter.get("name")))] = parameter  # the operation's own replaces the path's
    collected: dict[str, Any] = {"path": [], "query": [], "header": []}
    for (location, _name), parameter in declared.items():
        if location in collected:
            collected[location].append(_described_parameter(parameter, root))
    is_cut_short = _shorten_parameters(collected)
    body_schema, content_type = _request_body(operation, list(declared.values()), root)
    collected = {key: value for key, value in collected.items() if value}
    if content_type is not None:
        keys_and_punctuation = _text_length({"body": "", "body_content_type": content_type})
        remaining = MAXIMUM_STORED_SCHEMA_CHARACTERS - _text_length(collected) - keys_and_punctuation
        collected["body"], is_body_cut_short, unread = expand_schema_within_budget(body_schema, root, remaining)
        collected["body_content_type"] = content_type
        is_cut_short = is_cut_short or is_body_cut_short
        external_references |= unread
    text = json.dumps(collected, ensure_ascii=False, default=str) if collected else None
    return text, is_cut_short, external_references


def _response_schema(operation: dict, root: dict) -> tuple[str | None, bool, set[str]]:
    """The schema of the first successful response (2xx), as JSON text, like ``_parameters_schema``."""
    responses = operation.get("responses") or {}
    for status in sorted(responses, key=str):
        if not str(status).startswith("2"):
            continue
        response = follow_local_reference(responses[status] or {}, root)
        if isinstance(response.get("$ref"), str):
            return None, False, {response["$ref"]}
        content = response.get("content") or {}
        content_type = _preferred_content_type(list(content))
        schema = ((content.get(content_type) or {}).get("schema") if content_type else None) or response.get("schema")
        if not schema:
            return None, False, set()
        expanded, is_cut_short, external_references = expand_schema_within_budget(schema, root)
        return json.dumps(expanded, ensure_ascii=False, default=str), is_cut_short, external_references
    return None, False, set()


def describe_operations_of_description(content: str, chosen: list[dict[str, Any]]) -> dict[str, Any]:
    """Read the chosen operations (each named by ``method`` and ``path``) with their parameter and output schemas.

    :returns: ``operations``, ready to record, in the order chosen, and ``warnings``.
    :raises OpenApiDescriptionError: When the content is not an OpenAPI description or is too large.
    """
    description = load_openapi_description(content)
    warnings: list[str] = []
    found = {(method.upper(), path): (path_item, operation) for path, method, path_item, operation in _iterate_operations(description, [])}
    operations: list[dict[str, Any]] = []
    for wanted in chosen:
        method, path = str(wanted.get("method") or "").upper(), str(wanted.get("path") or "")
        label = {"method": method, "path": path}
        if (method, path) not in found:
            warnings.append(_("{method} {path} is not in the description.").format(**label))
            continue
        path_item, operation = found[(method, path)]
        try:
            described = _listed_operation(path, method.lower(), operation)
            parameters_text, are_parameters_cut, unread_by_parameters = _parameters_schema(path_item, operation, description)
            response_text, is_response_cut, unread_by_response = _response_schema(operation, description)
        except Exception as unreadable:  # one broken operation must not hide the others
            warnings.append(_("{method} {path} was left out: {reason}").format(reason=unreadable, **label))
            continue
        operations.append({**described, "parameters_schema": parameters_text, "response_schema": response_text})
        if are_parameters_cut or is_response_cut:
            warnings.append(_("{method} {path}: a schema was too large and was cut short.").format(**label))
        for reference in sorted(unread_by_parameters | unread_by_response):
            warnings.append(_("{method} {path}: {reference} was not read, because it is in another file.").format(reference=reference, **label))
    return {"operations": operations, "warnings": _bounded_warnings(warnings)}
