"""Suggest a connection's server address and authentication from what an OpenAPI description declares.

Nothing here changes a connection: the suggestions are shown to the administrator, who decides.
"""
from __future__ import annotations

from typing import Any
from urllib.parse import urljoin

from veloiq_framework.utils.i18n_utils import _

from .openapi_schema_expansion import follow_local_reference


def _suggested_server_address(description: dict[str, Any], description_address: str | None) -> str | None:
    """The first declared server (variables replaced by their defaults), or the host of a Swagger 2 description."""
    for server in description.get("servers") or []:
        if not isinstance(server, dict) or not server.get("url"):
            continue
        address = str(server["url"])
        for name, variable in (server.get("variables") or {}).items():
            if isinstance(variable, dict) and "default" in variable:
                address = address.replace("{" + str(name) + "}", str(variable["default"]))
        if "://" not in address and description_address:
            address = urljoin(description_address, address)
        return address.rstrip("/") or None
    if description.get("host"):
        schemes = description.get("schemes") or ["https"]
        scheme = "https" if "https" in schemes else str(schemes[0])
        return f"{scheme}://{description['host']}{description.get('basePath') or ''}".rstrip("/")
    return None


def _registry_authentication(scheme: dict[str, Any]) -> dict[str, Any]:
    """The registry's authentication for a declared security scheme; ``authentication`` is None when there is none."""
    kind = str(scheme.get("type") or "")
    if kind == "basic" or (kind == "http" and str(scheme.get("scheme")).lower() == "basic"):
        return {"authentication": "user_name_and_password"}
    if kind == "http" and str(scheme.get("scheme")).lower() == "bearer":
        return {"authentication": "bearer_token"}
    if kind == "apiKey" and scheme.get("in") == "header":
        return {"authentication": "api_key_header", "api_key_header_name": scheme.get("name")}
    if kind == "apiKey" and scheme.get("in") == "query":
        return {"authentication": "api_key_query", "api_key_query_parameter_name": scheme.get("name")}
    if kind == "oauth2":
        flows = scheme.get("flows") or {}
        client_flow = flows.get("clientCredentials") or (scheme if scheme.get("flow") == "application" else None)
        if client_flow:
            return {"authentication": "oauth2_client_credentials", "oauth_token_url": client_flow.get("tokenUrl")}
    return {"authentication": None}


# spec: import-and-record-api-operations :: Suggest the server address and the authentication
def suggest_connection_settings(description: dict[str, Any], description_address: str | None = None) -> tuple[dict[str, Any], list[str]]:
    """:returns: The suggestions, and a warning for each declared authentication the registry does not support."""
    declared = (description.get("components") or {}).get("securitySchemes") or description.get("securityDefinitions") or {}
    authentications, warnings = [], []
    for name, raw_scheme in declared.items():
        scheme = follow_local_reference(raw_scheme, description)
        if not isinstance(scheme, dict):
            continue
        suggestion = {"name": str(name), **_registry_authentication(scheme)}
        authentications.append(suggestion)
        if suggestion["authentication"] is None:
            warnings.append(_("The description declares an authentication the registry does not support: {name}").format(name=name))
    return {"base_url": _suggested_server_address(description, description_address), "authentications": authentications}, warnings
