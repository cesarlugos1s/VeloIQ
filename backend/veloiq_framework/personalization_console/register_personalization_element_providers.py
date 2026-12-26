"""Collect the Personalization Element Providers of VeloIQ and of the enabled extensions."""
from __future__ import annotations

from dataclasses import dataclass

from veloiq_framework.personalization_console.personalization_element_provider import (
    CodeSetProtectionBadge,
    PersonalizationElementProvider,
)
from veloiq_framework.utils.data_mgmt_utils import jm_log


@dataclass(frozen=True)
class RegisteredPersonalizationElementProvider:
    """A provider and the package it came from (empty for VeloIQ itself)."""

    provider: PersonalizationElementProvider
    source_name: str = ""


# spec: register-personalization-element-providers :: Provider declaration in the extension manifest
def collect_personalization_element_providers() -> list[RegisteredPersonalizationElementProvider]:
    """Return VeloIQ's providers followed by each enabled extension's.

    A provider whose ``element_type_key`` is already taken is logged and skipped.
    """
    from veloiq_framework.access.registry import get_extensions
    from veloiq_framework.personalization_console.veloiq_personalization_element_providers import (
        VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS,
    )

    declared = [("", provider) for provider in VELOIQ_PERSONALIZATION_ELEMENT_PROVIDERS]
    for extension in get_extensions():
        declared.extend((extension.name, provider) for provider in extension.personalization_element_providers)

    providers_by_type_key: dict[str, RegisteredPersonalizationElementProvider] = {}
    for source_name, provider in declared:
        if provider.element_type_key in providers_by_type_key:
            jm_log(3, f"personalization console: the element type '{provider.element_type_key}' of "
                      f"'{source_name}' is already registered; it is skipped.")
            continue
        providers_by_type_key[provider.element_type_key] = RegisteredPersonalizationElementProvider(provider, source_name)
    return list(providers_by_type_key.values())


# spec: register-personalization-element-providers :: Code-set protection badges
def collect_code_set_protection_badges() -> list[CodeSetProtectionBadge]:
    """Return the code-set protections every enabled extension declares."""
    from veloiq_framework.access.registry import get_extensions

    return [badge for extension in get_extensions() for badge in extension.code_set_protection_badges]
