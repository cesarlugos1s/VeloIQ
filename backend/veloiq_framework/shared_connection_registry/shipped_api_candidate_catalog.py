"""The API candidates shipped with the framework: ready-made operations of common services, which any product can record in the registry.

The catalog is a file of the package, so it is readable without internet access, changes only with a release and holds no secret.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable, Optional
from urllib.parse import urlparse

from sqlmodel import Session, select

from veloiq_framework.utils.i18n_utils import _

from . import connection_registry_store as registry_store
from .connection_registry_models import Connection

CATALOG_FILE = Path(__file__).with_name("shipped_api_candidates.json")
CANDIDATE_SOURCE = "api_candidate"
# A part of a server address that the administrator still has to fill in, such as the tenant in {your-tenant}.example.com.
ADDRESS_PLACEHOLDER = re.compile(r"\{[^{}/]*\}")


VENDOR_DESCRIPTIONS_FILE = Path(__file__).with_name("shipped_vendor_descriptions.json")


# spec: import-from-a-listed-vendor-description :: Listed vendors
def list_vendor_descriptions() -> list[dict[str, str]]:
    """Return the vendors shipped with the framework and the address where each publishes its API description."""
    return json.loads(VENDOR_DESCRIPTIONS_FILE.read_text(encoding="utf-8"))["vendors"]


@lru_cache(maxsize=1)
def _read_catalog() -> tuple[dict[str, Any], ...]:
    return tuple(json.loads(CATALOG_FILE.read_text(encoding="utf-8"))["candidates"])


# spec: add-operations-from-api-candidates :: Shipped catalog
def list_api_candidates(category: Optional[str] = None, search: Optional[str] = None) -> list[dict[str, Any]]:
    """Return copies of the candidates, kept by *category* and by *search* in their key, summary and description."""
    wanted = (search or "").strip().casefold()
    return [
        json.loads(json.dumps(candidate)) for candidate in _read_catalog()
        if (not category or candidate["category"] == category)
        and (not wanted or any(wanted in str(candidate.get(field, "")).casefold() for field in ("key", "summary", "description")))
    ]


def read_api_candidate(key: str) -> Optional[dict[str, Any]]:
    """Return the candidate with *key*, or ``None``."""
    return next((candidate for candidate in list_api_candidates() if candidate["key"] == key), None)


# spec: add-operations-from-api-candidates :: Tenant addresses are filled in first
def unfilled_address_placeholders(base_url: str) -> list[str]:
    """Return the placeholders still in the server part of *base_url*."""
    return ADDRESS_PLACEHOLDER.findall(urlparse(base_url or "").netloc)


def refuse_unfilled_settings(settings: Any, address: Optional[str] = None) -> None:
    """Raise :class:`RegistryRuleError` when a REST connection still holds a placeholder, naming what to fill in.

    :param settings: The connection's REST settings: its address, the token address and client identifier of OAuth, and the user name.
    :param address: A full address that is called instead of the connection's own.
    """
    placeholders = unfilled_address_placeholders(address or settings.base_url)
    if settings.authentication == "oauth2_client_credentials":
        placeholders += unfilled_address_placeholders(settings.oauth_token_url) + ADDRESS_PLACEHOLDER.findall(settings.oauth_client_id or "")
    if settings.authentication == "user_name_and_password":
        placeholders += ADDRESS_PLACEHOLDER.findall(settings.user_name or "")
    if placeholders:
        raise registry_store.RegistryRuleError(
            _("Fill in {placeholders} in the settings of the connection before using it.").format(placeholders=", ".join(placeholders)))


def _connection_for(session: Session, candidate: dict[str, Any]) -> Connection:
    """Return the connection named for *candidate*, creating it with the candidate's address and authentication."""
    existing = session.exec(select(Connection).where(Connection.name == candidate["connection_name"])).first()
    if existing is not None:
        return existing
    settings = {"base_url": candidate["base_url"], "authentication": candidate["authentication"]}
    for name in ("api_key_header_name", "oauth_token_url", "oauth_client_id", "user_name"):
        if candidate.get(name):
            settings[name] = candidate[name]
    return registry_store.create_connection(session, candidate["connection_name"], "rest_api", rest_settings=settings)


def _response_schema_of(candidate: dict[str, Any]) -> str:
    schema: dict[str, Any] = {"type": candidate["response_type"]}
    properties = {field: {} for field in candidate["output_fields"] if isinstance(field, str)}
    if properties:
        schema.update({"items": {"type": "object", "properties": properties}} if schema["type"] == "array" else {"properties": properties})
    return json.dumps(schema)


# spec: add-operations-from-api-candidates :: Add a candidate as an operation
def record_api_candidates(session: Session, keys: Iterable[str], connection: Optional[Connection] = None) -> dict[str, list]:
    """Record the candidates named by *keys* as operations and return ``recorded`` operations and ``skipped`` reasons.

    :param connection: Record them all here. Without it, each goes to the connection named for it, which is created when missing.
    """
    recorded, skipped = [], []
    for key in keys:
        candidate = read_api_candidate(key)
        if candidate is None:
            skipped.append({"name": key, "reason": _("There is no API candidate with that key.")})
            continue
        try:
            target = connection or _connection_for(session, candidate)
            operation = registry_store.add_operation(session, target, {
                "name": candidate["key"], "method": candidate["method"], "path": candidate["path"], "source": CANDIDATE_SOURCE,
                "description": candidate["description"], "parameters_schema": json.dumps(candidate["parameters_schema"]),
                "response_schema": _response_schema_of(candidate),
            })
            recorded.append(registry_store.operation_to_dict(operation))
        except registry_store.RegistryRuleError as refusal:
            skipped.append({"name": key, "reason": str(refusal)})
    return {"recorded": recorded, "skipped": skipped}
