"""Keep a generated Alembic migration from dropping the tables of the VeloIQ framework and its extension packages.

An application whose ``alembic/env.py`` does not import a model of theirs looks to Alembic as if the table had been removed from the models, and
the migration it writes drops the table with its rows.
"""
from __future__ import annotations

import ast
from pathlib import Path

PROTECTED_TABLE_PREFIX = "veloiq_"
ENVIRONMENT_FILE_OF_NEW_PROJECTS = "veloiq_framework/alembic_scaffold/env.py"


def _dropped_table_name(node: ast.AST) -> str | None:
    """Return the table of an ``op.drop_table("...")`` statement."""
    call = node.value if isinstance(node, ast.Expr) else None
    if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "drop_table"
            and call.args and isinstance(call.args[0], ast.Constant)):
        return str(call.args[0].value)
    return None


def _concerns_table(node: ast.AST, table_names: set[str]) -> bool:
    """Whether a statement of a migration creates, alters or drops one of the tables."""
    return any(isinstance(child, ast.Constant) and child.value in table_names for child in ast.walk(node))


# spec: keep-framework-tables-in-generated-migrations :: No drop of framework tables
def remove_framework_table_drops(migration_path: Path) -> list[str]:
    """Take the drops of framework tables, and their reversal, out of a migration; return the names of the tables kept."""
    source = migration_path.read_text(encoding="utf-8")
    functions = {node.name: node for node in ast.parse(source).body
                 if isinstance(node, ast.FunctionDef) and node.name in ("upgrade", "downgrade")}
    if "upgrade" not in functions:
        return []
    table_names = {name for node in functions["upgrade"].body
                   if (name := _dropped_table_name(node)) and name.startswith(PROTECTED_TABLE_PREFIX)}
    if not table_names:
        return []
    lines = source.split("\n")
    # From the last function and statement to the first, so earlier line numbers stay valid.
    for function in sorted(functions.values(), key=lambda node: node.lineno, reverse=True):
        kept = [node for node in function.body if not _concerns_table(node, table_names)]
        for node in reversed(function.body):
            if node not in kept:
                replacement = [" " * node.col_offset + "pass"] if not kept and node is function.body[0] else []
                lines[node.lineno - 1:node.end_lineno] = replacement
    migration_path.write_text("\n".join(lines), encoding="utf-8")
    return sorted(table_names)
