"""Keep a revision of a personalization each time it is created, changed or deleted.

Saving code calls :func:`record_personalization_change` with the element before and after. Recording never
makes a save fail: a problem is logged.
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Callable, Optional

from sqlalchemy import event, inspect as sqlalchemy_inspect
from sqlalchemy.orm import Session as SQLAlchemySession
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, select

from veloiq_framework.personalization_console.personalization_revision_models import PersonalizationRevision
from veloiq_framework.utils.data_mgmt_utils import jm_log

#: Revisions kept of each element when the setting is empty.
DEFAULT_REVISIONS_KEPT = 50
#: Name of the setting on the System Configuration page.
REVISIONS_KEPT_SETTING = "personalization_revisions_kept"

_REVISION_USER: ContextVar[str] = ContextVar("veloiq_personalization_revision_user", default="")


def set_revision_user(user: Optional[dict]) -> None:
    """Remember who makes the current request, for the revisions it causes."""
    user = user or {}
    _REVISION_USER.set(str(user.get("username") or user.get("sub") or user.get("user_id") or ""))


def revisions_kept() -> int:
    """Return how many revisions of each element are kept."""
    from veloiq_framework.utils.data_mgmt_utils import jm_obtain_config

    try:
        return max(1, int(jm_obtain_config().get("views", REVISIONS_KEPT_SETTING, fallback="") or DEFAULT_REVISIONS_KEPT))
    except (ValueError, TypeError):
        return DEFAULT_REVISIONS_KEPT


def without_empty_values(definition):
    """Return a definition without its empty values: storing an element may add a field that says nothing."""
    if isinstance(definition, dict):
        return {key: without_empty_values(value) for key, value in definition.items() if value is not None}
    if isinstance(definition, list):
        return [without_empty_values(value) for value in definition]
    return definition


def _words_of(definition) -> set[str]:
    """Return every key and text value of a definition."""
    if isinstance(definition, dict):
        return set(map(str, definition)).union(*(_words_of(value) for value in definition.values()), set())
    if isinstance(definition, list):
        return set().union(*(_words_of(value) for value in definition), set())
    return {definition} if isinstance(definition, str) else set()


def fields_of_models(model_names: list) -> dict[str, list[str]]:
    """Return the fields and relations of each of the models that exists."""
    from veloiq_framework.personalization_console.filter_personalization_elements_by_access import (
        PersonalizationReadAccess,
    )
    from veloiq_framework.personalization_console.manage_personalization_plans import readable_model_fields
    from veloiq_framework.personalization_console.personalization_element_provider import PersonalizationListingContext

    models = readable_model_fields(PersonalizationReadAccess(PersonalizationListingContext()))
    by_name = {name.replace("_", "").lower(): fields for name, fields in models.items()}
    return {name: by_name[name.replace("_", "").lower()] for name in model_names
            if name.replace("_", "").lower() in by_name}


def revisions_of(session: Session, element_type_key: str, element_key: str) -> list[PersonalizationRevision]:
    """Return the revisions of one element, the latest first."""
    return list(session.exec(select(PersonalizationRevision).where(
        PersonalizationRevision.element_type_key == element_type_key,
        PersonalizationRevision.element_key == element_key,
    ).order_by(PersonalizationRevision.id.desc())).all())


def _revision(element_type_key: str, element_key: str, operation: str, definition, element_name: str,
              model_names: list) -> PersonalizationRevision:
    words = _words_of(definition)
    fields = [f"{model}.{field}" for model, names in fields_of_models(model_names).items()
              for field in names if field in words]
    return PersonalizationRevision(
        element_type_key=element_type_key, element_key=element_key, element_name=element_name or element_key,
        operation=operation, definition_json=json.dumps(definition, sort_keys=True, default=str),
        model_names_json=json.dumps(list(model_names)), field_names_json=json.dumps(fields),
        user_name=_REVISION_USER.get())


# spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: Revisions of personalizations
def add_revisions(session: Session, element_type_key: str, element_key: str, before, after,
                  element_name: str = "", model_names: tuple = ()) -> None:
    """Add to *session* the revisions of one change; ``before`` or ``after`` is ``None`` when the element is not there.

    The first change of an element kept no history of also keeps what it was.
    """
    if without_empty_values(before) == without_empty_values(after):
        return
    kept = revisions_of(session, element_type_key, element_key)
    added = []
    if not kept and before is not None:
        added.append(_revision(element_type_key, element_key, "existing", before, element_name, list(model_names)))
    operation = "created" if before is None else "deleted" if after is None else "changed"
    added.append(_revision(element_type_key, element_key, operation, before if after is None else after,
                           element_name, list(model_names)))
    for revision in added:
        session.add(revision)
    for revision in kept[max(0, revisions_kept() - len(added)):]:
        session.delete(revision)


def revision_table_exists(bind) -> bool:
    """An application managed by Alembic has no revisions until its migration ran."""
    return sqlalchemy_inspect(bind).has_table(PersonalizationRevision.__tablename__)


def record_personalization_change(element_type_key: str, element_key: str, before, after,
                                  element_name: str = "", model_names: tuple = ()) -> None:
    """Keep the revisions of one change, in a transaction of its own."""
    try:
        from veloiq_framework.db import get_engine

        if not revision_table_exists(get_engine()):
            return
        with Session(get_engine()) as session:
            add_revisions(session, element_type_key, element_key, before, after, element_name, model_names)
            session.commit()
    except Exception as recording_error:
        jm_log(3, f"personalization history: '{element_type_key}' '{element_key}' was not recorded:", recording_error)


def record_personalization_changes(element_type_key: str, before: dict, after: dict) -> None:
    """Keep the revisions of several elements of a type.

    Both arguments are ``{element key: (name, definition, model names)}``, before and after a write.
    """
    for element_key in sorted(set(before) | set(after)):
        name, old, models = before.get(element_key, ("", None, ()))
        new_name, new, new_models = after.get(element_key, (name, None, models))
        if old != new:
            record_personalization_change(element_type_key, element_key, old, new, new_name, new_models)


def label_latest_revision(element_type_key: str, element_key: str, operation: Optional[str] = None,
                          drafted_by_language_model: bool = False) -> None:
    """Say that the latest revision of an element restored it, or was drafted by a language model."""
    try:
        from veloiq_framework.db import get_engine

        if not revision_table_exists(get_engine()):
            return
        with Session(get_engine()) as session:
            kept = revisions_of(session, element_type_key, element_key)
            if kept:
                kept[0].operation = operation or kept[0].operation
                kept[0].is_drafted_by_language_model = kept[0].is_drafted_by_language_model or drafted_by_language_model
                session.add(kept[0])
                session.commit()
    except Exception as recording_error:
        jm_log(3, f"personalization history: '{element_type_key}' '{element_key}' was not labelled:", recording_error)


# ── Helpers for the packages that own personalizations ───────────────────────

def _read_snapshot(element_type_key: str, snapshot: Callable) -> Optional[dict]:
    try:
        return snapshot()
    except Exception as recording_error:
        jm_log(3, f"personalization history: '{element_type_key}' could not be read:", recording_error)
        return None


@contextmanager
def recording_file_personalizations(element_type_key: str, snapshot: Callable):
    """Record what a write of a file of personalizations changes.

    :param snapshot: ``() -> {element key: (name, definition, model names)}`` of what is stored now.
    """
    before = _read_snapshot(element_type_key, snapshot)
    yield
    after = None if before is None else _read_snapshot(element_type_key, snapshot)
    if after is not None:
        record_personalization_changes(element_type_key, before, after)


@dataclass(frozen=True)
class _RecordedRecords:
    element_type_key: str
    keys_of: Callable
    find: Callable
    describe: Callable


_RECORDED_RECORDS: dict = {}
_PENDING = "veloiq_personalization_history"


def register_recorded_records(element_type_key: str, table_names: tuple, keys_of: Callable, find: Callable,
                              describe: Callable) -> None:
    """Record the personalizations stored as records, whichever code saves them.

    :param table_names: The tables whose saves or deletions can change an element. Names, not models: importing a model here
        could configure it before the models it relates to are loaded.
    :param keys_of: ``(record) -> element keys`` the record belongs to; also given the stored record.
    :param find: ``(element key) -> definition`` as stored now, or ``None``.
    :param describe: ``(element key, definition) -> (name, model names)``.
    """
    _RECORDED_RECORDS[element_type_key] = (frozenset(table_names), _RecordedRecords(element_type_key, keys_of, find, describe))
    for name, listener in (("before_flush", _capture_records), ("after_commit", _record_captured_records),
                           ("after_rollback", _forget_captured_records)):
        if not event.contains(SQLAlchemySession, name, listener):
            event.listen(SQLAlchemySession, name, listener)


def _capture_records(session, flush_context, instances) -> None:
    """Keep what each element about to be written is now, as the database still has it."""
    records = [*session.new, *session.dirty, *session.deleted]
    # A database with one shared connection (in memory) has no second view of what is stored, and reading it would end the
    # transaction being flushed.
    if isinstance(session.get_bind().engine.pool, StaticPool):
        return
    for table_names, recorded in _RECORDED_RECORDS.values():
        for record in records:
            if getattr(record, "__tablename__", None) not in table_names:
                continue
            try:
                with session.no_autoflush:
                    keys = set(recorded.keys_of(record))
                identity = sqlalchemy_inspect(record).identity
                if identity is not None:
                    # The record as stored: a renamed element is also found by the name it had.
                    with Session(session.get_bind()) as stored_session:
                        stored = stored_session.get(type(record), identity)
                        if stored is not None:
                            keys.update(recorded.keys_of(stored))
                pending = session.info.setdefault(_PENDING, {})
                for key in keys:
                    if key and (recorded.element_type_key, key) not in pending:
                        pending[(recorded.element_type_key, key)] = recorded.find(key)
            except Exception as recording_error:
                jm_log(3, f"personalization history: '{recorded.element_type_key}' was not captured:", recording_error)


def _record_captured_records(session) -> None:
    for (element_type_key, element_key), before in session.info.pop(_PENDING, {}).items():
        _table_names, recorded = _RECORDED_RECORDS[element_type_key]
        try:
            after = recorded.find(element_key)
            name, model_names = recorded.describe(element_key, after if after is not None else before or {})
            record_personalization_change(element_type_key, element_key, before, after, name, tuple(model_names))
        except Exception as recording_error:
            jm_log(3, f"personalization history: '{element_type_key}' '{element_key}' was not recorded:", recording_error)


def _forget_captured_records(session) -> None:
    session.info.pop(_PENDING, None)

