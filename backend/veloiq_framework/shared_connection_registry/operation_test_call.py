"""Run an operation of the registry for real, with the connection's authentication and sample values for its parameters.

A GET is sent at once. A POST, PUT, PATCH or DELETE changes data on the other system, so it is sent only when the caller confirms,
and the result says that data may have been created, replaced, updated or removed.
"""
from __future__ import annotations

import base64
import json
from typing import Any
from urllib.parse import quote, urlencode

from veloiq_framework.utils.i18n_utils import _

from .connection_registry_models import Connection, Operation
from .connection_registry_store import RegistryRuleError
from .http_calls_to_other_systems import send_http_request
from .openapi_operation_import import JSON_CONTENT_TYPE, URL_ENCODED_CONTENT_TYPE
from .rest_authentication_resolution import resolve_rest_authentication

MUTATING_METHODS = ("POST", "PUT", "PATCH", "DELETE")


def mutation_note(method: str) -> str | None:
    """What a write call may have done, shown after it was sent."""
    notes = {
        "POST": _("A POST request was sent: data may have been created."),
        "PUT": _("A PUT request was sent: data may have been replaced."),
        "PATCH": _("A PATCH request was sent: data may have been updated."),
        "DELETE": _("A DELETE request was sent: data may have been removed."),
    }
    return notes.get(method)


def _oauth_access_token(authentication, settings) -> str:
    """Get an access token with the client credentials of the resolved authentication."""
    form = {"grant_type": "client_credentials", "client_id": authentication.oauth_client_id, "client_secret": authentication.oauth_client_secret}
    if authentication.oauth_scope:
        form["scope"] = authentication.oauth_scope
    answer = send_http_request("POST", authentication.oauth_token_url, form=form, timeout_seconds=settings.timeout_seconds, verify_tls=settings.is_tls_verified)
    token = (answer.parsed_json() or {}).get("access_token") if answer.http_status == 200 else None
    if not token:
        raise RegistryRuleError(_("The token address did not give an access token."))
    return token


# spec: authenticate-a-rest-connection :: Basic and API-key authentication
def build_authentication(connection: Connection) -> tuple[dict[str, str], dict[str, str]]:
    """The headers and the query values that authenticate a call with the connection's authentication.

    :raises RegistryRuleError: When a setting or a secret the authentication needs is missing.
    """
    settings = connection.connection_has_rest_connection_settings[0]
    authentication = resolve_rest_authentication(connection)
    if authentication.kind == "none":
        return {}, {}
    if authentication.kind == "bearer_token":
        return {"Authorization": f"Bearer {authentication.token}"}, {}
    if authentication.kind == "oauth2_client_credentials":
        return {"Authorization": f"Bearer {_oauth_access_token(authentication, settings)}"}, {}
    if authentication.kind == "login_token":
        from .rest_login_token import obtain_login_token
        return {"Authorization": f"Bearer {obtain_login_token(connection)}"}, {}
    if authentication.kind == "user_name_and_password":
        encoded = base64.b64encode(f"{authentication.user_name}:{authentication.password}".encode()).decode()
        return {"Authorization": f"Basic {encoded}"}, {}
    if authentication.kind == "api_key_header":
        return {authentication.api_key_header_name: authentication.api_key}, {}
    return {}, {authentication.api_key_query_parameter_name: authentication.api_key}


def build_authentication_headers(connection: Connection) -> dict[str, str]:
    """Only the headers of ``build_authentication`` (for a caller that has no query to add the API key to)."""
    return build_authentication(connection)[0]


# spec: test-an-operation-from-the-registry :: Send the body in its declared format
def sendable_content_type(content_type: str | None) -> str:
    """The content type a recorded body is sent in; JSON when none is recorded.

    :raises RegistryRuleError: When the recorded content type is one the registry cannot send.
    """
    content_type = str(content_type or JSON_CONTENT_TYPE)
    media_type = content_type.split(";")[0].strip().lower()
    if media_type in (JSON_CONTENT_TYPE, URL_ENCODED_CONTENT_TYPE) or media_type.endswith("+json"):
        return content_type
    raise RegistryRuleError(_("The call was not sent: the content type {content_type} is not supported.").format(content_type=content_type))


def _sample_values(operation: Operation, sample_values: dict[str, Any]) -> tuple[dict[str, str], dict[str, str], Any, str]:
    """Path values, query values, body and content type: the sample values given, else the defaults of the operation's parameters."""
    schema = json.loads(operation.parameters_schema) if operation.parameters_schema else {}
    given_path, given_query = sample_values.get("path") or {}, sample_values.get("query") or {}
    path_values = {p["name"]: str(given_path.get(p["name"], p.get("default", ""))) for p in schema.get("path", []) if p.get("name")}
    query_values = {p["name"]: str(given_query.get(p["name"], p.get("default", ""))) for p in schema.get("query", []) if p.get("name")}
    return path_values, {name: value for name, value in query_values.items() if value != ""}, sample_values.get("body"), sendable_content_type(schema.get("body_content_type"))


def _form_fields(value: Any, name: str) -> list[tuple[str, str]]:
    """The fields of a form-encoded value: nested objects as ``name[key]``, a list of plain values as a repeated name."""
    if value is None:
        return []
    if isinstance(value, dict):
        return [field for key, nested in value.items() for field in _form_fields(nested, f"{name}[{key}]" if name else str(key))]
    if isinstance(value, list):
        return [field for index, nested in enumerate(value)
                for field in _form_fields(nested, f"{name}[{index}]" if isinstance(nested, (dict, list)) else name)]
    if isinstance(value, bool):
        return [(name, "true" if value else "false")]
    return [(name, str(value))]


def request_content_for(body: Any, content_type: str) -> dict[str, Any]:
    """The headers, JSON body and form fields that send ``body`` in ``content_type``.

    :raises RegistryRuleError: When a form-encoded body is not an object.
    """
    if body is None:
        return {"headers": {}, "body": None, "form": None}
    if content_type.split(";")[0].strip().lower() != URL_ENCODED_CONTENT_TYPE:
        return {"headers": {"Content-Type": content_type}, "body": body, "form": None}
    if not isinstance(body, dict):
        raise RegistryRuleError(_("The call was not sent: a form-encoded body must be an object with named values."))
    return {"headers": {}, "body": None, "form": _form_fields(body, "")}


# spec: test-an-operation-from-the-registry :: Operation test
# spec: test-an-operation-from-the-registry :: Confirmation for write operations
def run_operation_test(connection: Connection, operation: Operation, sample_values: dict[str, Any] | None = None,
                       confirm_mutation: bool = False, extra_query: dict[str, Any] | None = None, absolute_url: str | None = None) -> dict[str, Any]:
    """Send the operation and describe what came back (status, headers, body, duration), or why it was not sent.

    :param extra_query: Query values added to the call (the paging parameters of a read).
    :param absolute_url: A full address to send to instead of the operation's own (the next page that an answer pointed to).
    :raises RegistryRuleError: When the connection is not a REST connection or cannot authenticate.
    """
    if not connection.connection_has_rest_connection_settings:
        raise RegistryRuleError(_("Only a REST connection can be tested."))
    settings = connection.connection_has_rest_connection_settings[0]
    from .shipped_api_candidate_catalog import refuse_unfilled_settings
    refuse_unfilled_settings(settings, absolute_url)
    path_values, query_values, body, content_type = _sample_values(operation, sample_values or {})
    request_content = request_content_for(body, content_type)
    path = operation.path
    for name, value in path_values.items():
        path = path.replace("{" + name + "}", quote(value, safe=""))
    url = absolute_url or f"{settings.base_url.rstrip('/')}/{path.lstrip('/')}"
    authentication_headers, authentication_query = build_authentication(connection)
    all_query = {**(query_values if not absolute_url else {}), **{name: str(value) for name, value in (extra_query or {}).items()}}
    if all_query:
        url += ("&" if "?" in url else "?") + urlencode(all_query)
    if operation.method in MUTATING_METHODS and not confirm_mutation:
        return {"status": "warning", "http_status": None, "headers": {}, "body": "", "body_parsed": None, "duration_ms": 0, "url": url,
                "warning": _("This is a {method} request, which can change data. Confirm to send it to: {url}").format(method=operation.method, url=url)}
    sent_url = url + (("&" if "?" in url else "?") + urlencode(authentication_query) if authentication_query else "")    # a key in the query is sent, not shown
    result = send_http_request(operation.method, sent_url, headers={**request_content["headers"], **authentication_headers}, body=request_content["body"],
                               form=request_content["form"], timeout_seconds=settings.timeout_seconds, verify_tls=settings.is_tls_verified)
    if result.http_status == 401 and settings.authentication == "login_token":
        # The token was refused (it has probably expired): log in again and send the call once more.
        from .rest_login_token import obtain_login_token
        authentication_headers = {"Authorization": f"Bearer {obtain_login_token(connection, force_new_login=True)}"}
        result = send_http_request(operation.method, sent_url, headers={**request_content["headers"], **authentication_headers}, body=request_content["body"],
                                   form=request_content["form"], timeout_seconds=settings.timeout_seconds, verify_tls=settings.is_tls_verified)
    if result.failure is not None:
        return {"status": "error", "http_status": None, "headers": {}, "body": "", "body_parsed": None, "duration_ms": result.duration_ms,
                "warning": None, "error": f"{result.failure} ({url})", "url": url}
    return {"status": "success" if result.http_status < 400 else "error", "http_status": result.http_status, "headers": result.headers,
            "body": result.text, "body_parsed": result.parsed_json(), "duration_ms": result.duration_ms,
            "warning": mutation_note(operation.method), "url": url}


# spec: connect-to-rest-and-openapi-apis :: REST operations
def call_operation(connection: Connection, operation: Operation, sample_values: dict[str, Any] | None = None,
                   extra_query: dict[str, Any] | None = None, absolute_url: str | None = None) -> dict[str, Any]:
    """Send an operation as part of running something (not as a test), with the connection's authentication.

    The answer has the shape of ``run_operation_test``. A write method is sent without asking: the caller decides whether it may.
    """
    return run_operation_test(connection, operation, sample_values, confirm_mutation=True, extra_query=extra_query, absolute_url=absolute_url)
