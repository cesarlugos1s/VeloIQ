"""Who may use the history, and recording on a database with one shared connection."""
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

import veloiq_framework.auth.models  # noqa: F401
import veloiq_framework.db
from veloiq_framework.db import get_session
from veloiq_framework.help.models import HelpDocument
from veloiq_framework.personalization_console import record_personalization_revisions as recording
from veloiq_framework.personalization_console.personalization_history_api_router import router


def test_only_administrators_read_or_restore_history(tmp_path, monkeypatch):
    database = create_engine(f"sqlite:///{tmp_path}/access.db")
    SQLModel.metadata.create_all(database)
    monkeypatch.setattr(veloiq_framework.db, "get_engine", lambda: database)
    application = FastAPI()

    @application.middleware("http")
    async def sign_in(request, call_next):
        request.state.user = {"username": "clerk", "roles": ["Clerk"]}
        return await call_next(request)

    application.include_router(router, prefix="/api")
    application.dependency_overrides[get_session] = lambda: None
    client = TestClient(application)
    base = "/api/veloiq/personalization-history"
    assert client.get(base).status_code == 403
    assert client.get(f"{base}/revisions", params={"element_type_key": "a", "element_key": "b"}).status_code == 403
    assert client.post(f"{base}/revisions/1/restore").status_code == 403


def test_recording_does_not_end_the_transaction_of_a_database_with_one_connection():
    database = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(database, tables=[HelpDocument.__table__])
    recording.register_recorded_records(
        "shared_connection_check", (HelpDocument.__tablename__,), lambda record: [record.page_key],
        lambda key: None, lambda key, definition: (key, []))
    try:
        with Session(database) as session:
            document = HelpDocument(page_key="a", title="t", body="one")
            session.add(document)
            session.flush()
            document.body = "two"
            session.add(document)
            session.commit()
        with Session(database) as session:
            assert session.exec(select(HelpDocument)).one().body == "two"
    finally:
        recording._RECORDED_RECORDS.pop("shared_connection_check")
