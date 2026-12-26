"""Personalization Console: one place to see and grow the no-code personalizations of an application.

Each installed package registers its Personalization Element Types through
``VeloIQExtension.personalization_element_providers``; see
:mod:`~veloiq_framework.personalization_console.personalization_element_provider`.
"""
from veloiq_framework.personalization_console.personalization_element_provider import (
    CodeSetProtectionBadge,
    PersonalizationElement,
    PersonalizationElementProvider,
    PersonalizationLane,
    PersonalizationListingContext,
)

__all__ = [
    "CodeSetProtectionBadge",
    "PersonalizationElement",
    "PersonalizationElementProvider",
    "PersonalizationLane",
    "PersonalizationListingContext",
]
