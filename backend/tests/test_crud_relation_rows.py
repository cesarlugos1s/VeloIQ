"""The generic create route stores rows of tables whose primary key has several columns."""
from typing import Optional

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Column, Integer
from sqlalchemy.pool import StaticPool
from sqlmodel import Field, Session, SQLModel, create_engine, select

from veloiq_framework.crud import create_crud_router
from veloiq_framework.db import get_session


class CrudTestOptionalKeyLink(SQLModel, table=True):
    """Relation table whose key fields are declared optional."""
    __tablename__ = "crud_test_optional_key_link"
    left_id: Optional[int] = Field(default=None, primary_key=True)
    right_id: Optional[int] = Field(default=None, primary_key=True)


class CrudTestRequiredKeyLink(SQLModel, table=True):
    """Relation table whose key fields are declared required."""
    __tablename__ = "crud_test_required_key_link"
    eid_from: int = Field(sa_column=Column("eid_from", Integer, primary_key=True))
    eid_to: int = Field(sa_column=Column("eid_to", Integer, primary_key=True))


class CrudTestRecord(SQLModel, table=True):
    """Ordinary record, whose single key column the database generates."""
    __tablename__ = "crud_test_record"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = ""


_MODELS = (CrudTestOptionalKeyLink, CrudTestRequiredKeyLink, CrudTestRecord)


@pytest.fixture()
def client_and_engine():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(engine, tables=[model.__table__ for model in _MODELS])
    app = FastAPI()
    for model in _MODELS:
        app.include_router(create_crud_router(model))

    def session():
        with Session(engine) as one_session:
            yield one_session

    app.dependency_overrides[get_session] = session
    return TestClient(app), engine


@pytest.mark.parametrize("model, values", [
    (CrudTestOptionalKeyLink, {"left_id": 7, "right_id": 3}),
    (CrudTestRequiredKeyLink, {"eid_from": 7, "eid_to": 3}),
])
def test_create_keeps_every_column_of_a_composite_key(client_and_engine, model, values):
    client, engine = client_and_engine
    response = client.post(f"/{model.__tablename__}", json=values)
    assert response.status_code == 201, response.text
    with Session(engine) as session:
        stored = session.exec(select(model)).one()
    assert {key: getattr(stored, key) for key in values} == values


def test_create_ignores_a_sent_value_for_a_single_column_key(client_and_engine):
    client, _engine = client_and_engine
    response = client.post("/crud_test_record", json={"id": 999, "name": "first"})
    assert response.status_code == 201, response.text
    assert response.json()["id"] == 1


@pytest.mark.parametrize("model, values", [
    (CrudTestOptionalKeyLink, {"right_id": 3, "left_id": 7}),
    (CrudTestRequiredKeyLink, {"eid_to": 3, "eid_from": 7}),
])
def test_delete_names_each_column_of_a_composite_key_in_any_order(client_and_engine, model, values):
    client, engine = client_and_engine
    assert client.post(f"/{model.__tablename__}", json=values).status_code == 201
    incomplete = dict(list(values.items())[:1])
    assert client.delete(f"/{model.__tablename__}", params=incomplete).status_code == 422
    response = client.delete(f"/{model.__tablename__}", params=values)
    assert response.status_code == 204, response.text
    with Session(engine) as session:
        assert session.exec(select(model)).all() == []
    assert client.delete(f"/{model.__tablename__}", params=values).status_code == 404


def test_a_single_column_key_table_has_no_delete_by_parameters(client_and_engine):
    client, _engine = client_and_engine
    assert client.delete("/crud_test_record", params={"id": 1}).status_code == 405
