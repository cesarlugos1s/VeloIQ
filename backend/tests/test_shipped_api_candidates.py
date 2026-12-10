"""The API candidates shipped with the framework, and recording them in the registry."""
from __future__ import annotations

import json
import re

import pytest
from sqlalchemy import create_engine
from sqlmodel import Session, SQLModel, select

from veloiq_framework.shared_connection_registry import connection_registry_store as store
from veloiq_framework.shared_connection_registry import shipped_api_candidate_catalog as catalog
from veloiq_framework.shared_connection_registry.connection_registry_models import Connection, Operation, UsageSelection
from veloiq_framework.shared_connection_registry.connection_test_call import test_rest_connection as run_connection_test
from veloiq_framework.shared_connection_registry.operation_test_call import run_operation_test


@pytest.fixture
def session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)
    with Session(engine) as open_session:
        yield open_session


# spec: add-operations-from-api-candidates :: Shipped catalog
def test_the_catalog_is_complete_and_its_inputs_are_lists():
    candidates = catalog.list_api_candidates()

    assert len(candidates) == 45 and len({candidate["key"] for candidate in candidates}) == 45
    for candidate in candidates:
        assert all(isinstance(candidate["parameters_schema"][place], list) for place in ("path", "query", "header")), candidate["key"]
        assert candidate["base_url"].startswith("https://")


def test_the_catalog_holds_no_secret():
    text = catalog.CATALOG_FILE.read_text(encoding="utf-8")

    assert not re.search(r"sk_\w{8,}|AKIA\w{10,}|eyJ\w{20,}|[\w.+-]+@[\w-]+\.\w+", text)


def test_candidates_are_kept_by_category_and_search():
    odoo = catalog.list_api_candidates(search="ODOO")

    assert len(odoo) == 7
    assert catalog.list_api_candidates(category=odoo[0]["category"]) == odoo


# spec: add-operations-from-api-candidates :: Add a candidate as an operation
def test_recording_creates_one_connection_per_service_and_keeps_what_exists(session):
    keys = ["odoo_partners", "odoo_products", "frankfurter_latest_rates"]

    first = catalog.record_api_candidates(session, keys)
    again = catalog.record_api_candidates(session, keys)

    assert [operation["name"] for operation in first["recorded"]] == keys and not first["skipped"]
    assert not again["recorded"] and len(again["skipped"]) == 3
    connections = session.exec(select(Connection)).all()
    assert len(connections) == 2
    odoo = next(connection for connection in connections if len(connection.connection_has_operation) == 2)
    settings = odoo.connection_has_rest_connection_settings[0]
    assert (settings.authentication, settings.api_key_header_name) == ("api_key_header", "X-Odoo-Api-Key")
    assert not any(row.is_enabled for row in session.exec(select(UsageSelection).where(UsageSelection.item_kind == "api_operation")).all())
    body = json.loads(session.exec(select(Operation).where(Operation.name == "odoo_partners")).one().parameters_schema)
    assert body["body_content_type"] == "application/json" and body["body"]["properties"]


def test_every_candidate_can_be_recorded(session):
    answer = catalog.record_api_candidates(session, [candidate["key"] for candidate in catalog.list_api_candidates()])

    assert len(answer["recorded"]) == 45, answer["skipped"]


def test_candidates_can_be_recorded_under_a_chosen_connection(session):
    connection = store.create_connection(session, "rates", "rest_api", rest_settings={"base_url": "https://rates.example"})

    catalog.record_api_candidates(session, ["frankfurter_latest_rates", "no_such_candidate"], connection)

    assert [operation.name for operation in connection.connection_has_operation] == ["frankfurter_latest_rates"]


# spec: add-operations-from-api-candidates :: Tenant addresses are filled in first
def test_a_connection_with_a_placeholder_address_is_not_called(session):
    catalog.record_api_candidates(session, ["salesforce_accounts"])
    connection = session.exec(select(Connection)).one()

    for call in (lambda: run_connection_test(connection), lambda: run_operation_test(connection, connection.connection_has_operation[0])):
        with pytest.raises(store.RegistryRuleError, match=r"\{your-instance\}"):
            call()


# spec: import-from-a-listed-vendor-description :: Listed vendors
def test_the_listed_vendors_have_a_name_and_a_secure_address():
    vendors = catalog.list_vendor_descriptions()

    assert len(vendors) == 22 and len({vendor["name"] for vendor in vendors}) == 22
    assert all(vendor["address"].startswith("https://") for vendor in vendors)
