"""Fetch and load an OpenAPI description (3.x or Swagger 2) as vendors publish it, within a size limit."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

import yaml

from veloiq_framework.utils.i18n_utils import _

OPENAPI_FETCH_TIMEOUT_SECONDS = 20
MAXIMUM_DESCRIPTION_BYTES = 100 * 1024 * 1024

_YAML_TIMESTAMP_TAG = "tag:yaml.org,2002:timestamp"
_YAML_DEFAULT_VALUE_TAG = "tag:yaml.org,2002:value"


class OpenApiDescriptionError(Exception):
    """The description could not be read; the message says why and is meant for the administrator."""


# spec: import-and-record-api-operations :: Read what vendors publish
class _DescriptionYamlLoader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    """A safe YAML loader for descriptions: dates stay text, and a lone ``=`` is text instead of an unknown type."""


_DescriptionYamlLoader.yaml_implicit_resolvers = {
    first_character: [(tag, pattern) for tag, pattern in resolvers if tag not in (_YAML_TIMESTAMP_TAG, _YAML_DEFAULT_VALUE_TAG)]
    for first_character, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


# spec: openapi-import-stays-within-bounded-memory :: Bounded preview
def _refuse_if_too_large(size_in_bytes: int) -> None:
    if size_in_bytes > MAXIMUM_DESCRIPTION_BYTES:
        raise OpenApiDescriptionError(_("The description is larger than {limit} MB, which is the largest that can be read.").format(
            limit=MAXIMUM_DESCRIPTION_BYTES // (1024 * 1024)))


def fetch_openapi_description(address: str) -> str:
    """Download a description from an address, reading no more than the size limit.

    :raises OpenApiDescriptionError: When the address cannot be reached (the feature needs access to it) or the file is too large.
    """
    try:
        with urllib.request.urlopen(address, timeout=OPENAPI_FETCH_TIMEOUT_SECONDS) as response:  # noqa: S310 (address given by an administrator)
            downloaded = response.read(MAXIMUM_DESCRIPTION_BYTES + 1)
        _refuse_if_too_large(len(downloaded))
        return downloaded.decode("utf-8-sig")
    except (urllib.error.URLError, TimeoutError, ValueError, UnicodeDecodeError) as unreachable:
        raise OpenApiDescriptionError(_(
            "The address {address} cannot be reached. Reading it needs access to that address; supply the description as a file instead."
        ).format(address=address)) from unreachable


def load_openapi_description(content: str) -> dict[str, Any]:
    """Load the JSON or YAML text of a description.

    :raises OpenApiDescriptionError: When the text is too large, is neither JSON nor YAML, or is not an OpenAPI description.
    """
    _refuse_if_too_large(len(content))
    content = content.lstrip("﻿")
    try:
        loaded = json.loads(content)
    except (ValueError, RecursionError):
        try:
            loaded = yaml.load(content, Loader=_DescriptionYamlLoader)  # noqa: S506 (a subclass of the safe loader)
        except (yaml.YAMLError, ValueError, RecursionError) as invalid_yaml:
            raise OpenApiDescriptionError(_("The content is neither JSON nor YAML.")) from invalid_yaml
    if not isinstance(loaded, dict) or not ("openapi" in loaded or "swagger" in loaded) or not isinstance(loaded.get("paths", {}), dict):
        raise OpenApiDescriptionError(_("The content is not an OpenAPI description."))
    return loaded
