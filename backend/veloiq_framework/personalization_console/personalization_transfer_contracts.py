"""What a package implements so that its personalizations can move between environments.

A :class:`PersonalizationElementProvider` becomes movable by giving it a
:class:`PersonalizationTransferSupport`. Elements are matched by a key that is
the same in every environment, never by a database id, and a definition holds no
secret.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class PersonalizationTransferSupport:
    """How one Personalization Element Type is exported and imported.

    :param export_personalization: ``(element_key) -> (transfer_key, definition,
        model_names)``, or ``None`` when the element cannot be exported.
    :param find_personalization: ``(transfer_key) -> definition`` of the element
        stored here, or ``None``.
    :param import_personalization: ``(transfer_key, definition, context)``; creates
        the element or overwrites it, with the validation of the type's page.
    """

    export_personalization: Callable
    find_personalization: Callable
    import_personalization: Callable
