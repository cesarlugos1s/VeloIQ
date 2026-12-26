"""History of personalizations: recording, the number kept, restoring and the save paths of VeloIQ."""
import json

import pytest
from fastapi import HTTPException
from sqlmodel import Session, SQLModel, create_engine, select

import veloiq_framework.db
from veloiq_framework.personalization_console import manage_personalization_history as history
from veloiq_framework.personalization_console import record_personalization_revisions as recording
from veloiq_framework.personalization_console import record_veloiq_personalization_revisions as veloiq_recording
from veloiq_framework.personalization_console.personalization_element_provider import (
    PersonalizationElementProvider, PersonalizationListingContext,
)
from veloiq_framework.personalization_console.personalization_revision_models import PersonalizationRevision
from veloiq_framework.personalization_console.personalization_transfer_contracts import (
    PersonalizationTransferSupport,
)


@pytest.fixture
def engine(tmp_path, monkeypatch):
    from veloiq_framework.help.models import HelpDocument

    database = create_engine(f"sqlite:///{tmp_path}/history.db")
    SQLModel.metadata.create_all(database, tables=[PersonalizationRevision.__table__, HelpDocument.__table__])
    monkeypatch.setattr(veloiq_framework.db, "get_engine", lambda: database)
    monkeypatch.setattr(recording, "fields_of_models", lambda names: {name: ["title"] for name in names})
    return database


def _revisions(engine):
    with Session(engine) as session:
        return [(revision.operation, json.loads(revision.definition_json))
                for revision in session.exec(select(PersonalizationRevision).order_by(PersonalizationRevision.id))]


def test_the_first_change_keeps_what_was_there_and_only_the_latest_are_kept(engine, monkeypatch):
    monkeypatch.setattr(recording, "revisions_kept", lambda: 3)
    recording.record_personalization_change("notes", "a", {"text": "old"}, {"text": "new"})
    assert _revisions(engine) == [("existing", {"text": "old"}), ("changed", {"text": "new"})]
    recording.record_personalization_change("notes", "a", {"text": "new"}, {"text": "new", "added": None})
    recording.record_personalization_change("notes", "a", {"text": "new"}, {"text": "newer"})
    recording.record_personalization_change("notes", "a", {"text": "newer"}, None)
    assert [operation for operation, _definition in _revisions(engine)] == ["changed", "changed", "deleted"]
    assert _revisions(engine)[-1][1] == {"text": "newer"}


def test_restore_stores_the_revision_records_it_and_refuses_a_removed_field(engine, monkeypatch):
    stored = {}
    provider = PersonalizationElementProvider(
        "notes", "Notes", "behaviour", lambda context: [], transfer=PersonalizationTransferSupport(
            lambda key: None, stored.get, lambda key, definition, context: stored.__setitem__(key, definition)))
    monkeypatch.setattr(history, "providers_with_history", lambda access: {"notes": provider})
    recording.record_personalization_change("notes", "a", None, {"title": "one"}, "A", ("Task",))
    recording.record_personalization_change("notes", "a", {"title": "one"}, None, "A", ("Task",))
    context = PersonalizationListingContext()
    with Session(engine) as session:
        first = history.read_history(session, context, "notes", "a", False)["revisions"][-1]["id"]
        history.restore_revision(session, context, first)
        assert stored == {"a": {"title": "one"}}
        assert history.read_history(session, context, "notes", "a", False)["revisions"][0]["operation"] == "restored"
        monkeypatch.setattr(recording, "fields_of_models", lambda names: {name: [] for name in names})
        with pytest.raises(HTTPException) as refusal:
            history.restore_revision(session, context, first)
    assert refusal.value.status_code == 422 and "Task.title" in refusal.value.detail


def test_saving_a_help_page_and_the_view_preferences_keeps_revisions(engine):
    from veloiq_framework.help.models import HelpDocument

    veloiq_recording.register_help_page_recording()
    with Session(engine) as session:
        document = HelpDocument(page_key="task:list", title="Tasks", body="one")
        session.add(document)
        session.commit()
        document.body = "two"
        session.add(document)
        session.commit()
        session.delete(document)
        session.commit()
    assert [(operation, definition["body"]) for operation, definition in _revisions(engine)] == [
        ("created", "one"), ("changed", "two"), ("deleted", "two")]

    views = {"user:all": {"task": {"views": {"Mine": {"Analyze": {}}}}}}
    veloiq_recording.record_view_preference_changes({}, views)
    assert _revisions(engine)[-1] == ("created", {"Analyze": {}})

    legacy = {"user:all": {"job": {"Analyze": {"summaryFn": "sum"}}}}
    converted = {"user:all": {"job": {"views": {"default view": {"Analyze": {"summaryFn": "sum"}}}}}}
    count = len(_revisions(engine))
    veloiq_recording.record_view_preference_changes(legacy, converted)
    assert len(_revisions(engine)) == count


def test_records_and_files_of_a_package_are_recorded_whoever_writes_them(engine):
    from veloiq_framework.help.models import HelpDocument

    def find(key):
        with Session(engine) as session:
            document = session.exec(select(HelpDocument).where(HelpDocument.page_key == key)).first()
            return None if document is None else {"body": document.body}

    recording.register_recorded_records("notes", (HelpDocument.__tablename__,), lambda record: [record.page_key], find,
                                        lambda key, definition: (key, []))
    try:
        with Session(engine) as session:
            document = HelpDocument(page_key="a", title="t", body="one")
            session.add(document)
            session.commit()
            document.page_key, document.body = "b", "two"
            session.add(document)
            session.commit()
        stored = {"x": ("X", {"v": 1}, [])}
        with recording.recording_file_personalizations("files", lambda: dict(stored)):
            stored["x"] = ("X", {"v": 2}, [])
    finally:
        recording._RECORDED_RECORDS.pop("notes")
    with Session(engine) as session:
        kept = [(r.element_type_key, r.element_key, r.operation) for r in session.exec(
            select(PersonalizationRevision).order_by(PersonalizationRevision.id))
            if r.element_type_key in ("notes", "files")]
    assert sorted(kept) == sorted([("notes", "a", "created"), ("notes", "a", "deleted"),
                                   ("notes", "b", "created"), ("files", "x", "existing"), ("files", "x", "changed")])
