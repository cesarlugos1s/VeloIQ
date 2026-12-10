"""Replace the local ``$ref`` entries of a schema with what they point to, within a size budget.

Vendor schemas refer to each other so widely that expanding everything exhausts memory. The expansion is tried from the deepest level
down until the result fits, so the outer structure of a schema is always kept whole. What is not expanded is replaced with the name of the
referred schema, in the ``x-not-expanded`` key.
"""
from __future__ import annotations

import json
from typing import Any

MAXIMUM_STORED_SCHEMA_CHARACTERS = 100_000
NOT_EXPANDED_KEY = "x-not-expanded"
#: (references followed inside each other, nested levels kept), tried in order until the result fits the budget.
_EXPANSION_LEVELS = ((6, 60), (5, 60), (4, 60), (3, 60), (2, 60), (1, 60), (0, 60), (0, 12), (0, 8), (0, 6), (0, 4), (0, 2), (0, 1))


class _BudgetExceeded(Exception):
    """The expansion grew past its budget; a shallower one is tried."""


def follow_local_reference(node: Any, root: dict[str, Any]) -> Any:
    """Return what a node refers to inside the same description, or the node itself when it refers to nothing local."""
    seen: set[str] = set()
    while isinstance(node, dict) and isinstance(node.get("$ref"), str) and node["$ref"].startswith("#/") and node["$ref"] not in seen:
        reference = node["$ref"]
        seen.add(reference)
        target: Any = root
        for part in reference[2:].split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            if isinstance(target, dict):
                target = target.get(part, {})
            elif isinstance(target, list) and part.isdigit() and int(part) < len(target):
                target = target[int(part)]
            else:
                target = {}
        node = target
    return node


class _Expansion:
    """One attempt at expanding a schema with fixed limits."""

    def __init__(self, root: dict[str, Any], maximum_references: int, maximum_nesting: int, budget: int):
        self.root, self.maximum_references, self.maximum_nesting, self.remaining = root, maximum_references, maximum_nesting, budget
        self.is_cut_short = False
        self.external_references: set[str] = set()

    def _spend(self, characters: int) -> None:
        self.remaining -= characters
        if self.remaining < 0:
            raise _BudgetExceeded

    def _placeholder(self, reference: str, target: Any) -> dict[str, Any]:
        target_type = target.get("type") if isinstance(target, dict) else None
        placeholder = {"type": target_type if isinstance(target_type, str) else "object", NOT_EXPANDED_KEY: reference.rsplit("/", 1)[-1]}
        self._spend(len(json.dumps(placeholder)))
        return placeholder

    def expand(self, node: Any, open_references: tuple[str, ...] = (), nesting: int = 0) -> Any:
        if isinstance(node, dict):
            reference = node.get("$ref")
            if isinstance(reference, str):
                if not reference.startswith("#/"):
                    self.external_references.add(reference)
                    return self._placeholder(reference, None)
                target = follow_local_reference(node, self.root)
                if reference in open_references:  # a schema that contains itself
                    return self._placeholder(reference, target)
                if len(open_references) >= self.maximum_references or nesting > self.maximum_nesting:
                    self.is_cut_short = True
                    return self._placeholder(reference, target)
                return self.expand(target, (*open_references, reference), nesting)
            if nesting > self.maximum_nesting:
                self.is_cut_short = True
                return {}
            expanded = {}
            for key, value in node.items():
                self._spend(len(str(key)) + 4)
                expanded[key] = self.expand(value, open_references, nesting + 1)
            return expanded
        if isinstance(node, list):
            if nesting > self.maximum_nesting:
                self.is_cut_short = True
                return []
            return [self.expand(item, open_references, nesting + 1) for item in node]
        self._spend(len(node) + 2 if isinstance(node, str) else 1)
        return node


# spec: openapi-import-stays-within-bounded-memory :: Bounded schemas
def expand_schema_within_budget(schema: Any, root: dict[str, Any], budget: int = MAXIMUM_STORED_SCHEMA_CHARACTERS) -> tuple[Any, bool, set[str]]:
    """Expand a schema so that its JSON text stays within ``budget`` characters.

    :returns: The expanded schema, whether anything was cut short, and the references to other files that were not read.
    """
    for level, (maximum_references, maximum_nesting) in enumerate(_EXPANSION_LEVELS):
        attempt = _Expansion(root, maximum_references, maximum_nesting, budget)
        try:
            expanded = attempt.expand(schema)
        except _BudgetExceeded:
            continue
        if len(json.dumps(expanded, ensure_ascii=False, default=str)) <= budget:
            return expanded, attempt.is_cut_short or level > 0, attempt.external_references
    reference = schema.get("$ref") if isinstance(schema, dict) else None
    name = reference.rsplit("/", 1)[-1] if isinstance(reference, str) else ""
    return {"type": "object", NOT_EXPANDED_KEY: name}, True, set()
