"""Importing operations from OpenAPI descriptions as vendors publish them, and sending their bodies in the declared format."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from veloiq_framework.shared_connection_registry import openapi_description_reading, operation_test_call
from veloiq_framework.shared_connection_registry.connection_registry_store import RegistryRuleError
from veloiq_framework.shared_connection_registry.openapi_operation_import import (
    OpenApiDescriptionError, describe_operations_of_description, preview_openapi_content,
)
from veloiq_framework.shared_connection_registry.openapi_schema_expansion import MAXIMUM_STORED_SCHEMA_CHARACTERS


def openapi_description(paths: dict, **more) -> str:
    return json.dumps({"openapi": "3.0.3", "info": {"title": "t", "version": "1"}, "paths": paths, **more})


def described(content: str, method: str, path: str) -> tuple[dict, list[str]]:
    """The parameter schema of one described operation, and the warnings."""
    answer = describe_operations_of_description(content, [{"method": method, "path": path}])
    return json.loads(answer["operations"][0]["parameters_schema"]), answer["warnings"]


def test_a_swagger_2_body_and_form_parameters_are_recorded_with_their_content_type():
    swagger = json.dumps({"swagger": "2.0", "host": "api.example.com", "basePath": "/v2", "paths": {
        "/orders": {"post": {"parameters": [{"in": "body", "name": "order", "schema": {"$ref": "#/definitions/Order"}}]}},
        "/calls": {"post": {"consumes": ["application/x-www-form-urlencoded"],
                            "parameters": [{"in": "formData", "name": "to", "type": "string", "required": True}]}},
        "/files": {"post": {"parameters": [{"in": "formData", "name": "upload", "type": "file"}]}},
    }, "definitions": {"Order": {"type": "object", "properties": {"id": {"type": "integer"}}}}})
    order, _warnings = described(swagger, "POST", "/orders")
    assert order["body"]["properties"]["id"]["type"] == "integer" and order["body_content_type"] == "application/json"
    call, _warnings = described(swagger, "POST", "/calls")
    assert call["body"]["required"] == ["to"] and call["body_content_type"] == "application/x-www-form-urlencoded"
    assert described(swagger, "POST", "/files")[0]["body_content_type"] == "multipart/form-data"
    assert preview_openapi_content(swagger)["suggestions"]["base_url"] == "https://api.example.com/v2"


@pytest.mark.parametrize("content_types, recorded", [
    (["application/x-www-form-urlencoded"], "application/x-www-form-urlencoded"),
    (["application/merge-patch+json"], "application/merge-patch+json"),
    (["multipart/form-data", "application/json"], "application/json"),
    (["*/*"], "application/json"),
])
def test_an_openapi_3_body_of_any_content_type_is_recorded(content_types, recorded):
    content = {content_type: {"schema": {"type": "object"}} for content_type in content_types}
    parameters, _warnings = described(openapi_description({"/a": {"patch": {"requestBody": {"content": content}}}}), "PATCH", "/a")
    assert parameters["body"] == {"type": "object"} and parameters["body_content_type"] == recorded


def test_allowed_values_the_full_description_and_the_operations_own_parameter_are_kept():
    content = openapi_description({"/orders": {
        "parameters": [{"in": "query", "name": "state", "schema": {"type": "string"}}],
        "get": {"summary": "List", "description": "List the orders of the account.",
                "parameters": [{"in": "query", "name": "state", "schema": {"$ref": "#/components/schemas/State"}}]}}},
        components={"schemas": {"State": {"type": "string", "enum": ["open", "closed"]}}})
    answer = describe_operations_of_description(content, [{"method": "get", "path": "/orders"}])
    assert answer["operations"][0]["description"] == "List the orders of the account."
    parameters = json.loads(answer["operations"][0]["parameters_schema"])["query"]
    assert [(parameter["name"], parameter["allowed_values"]) for parameter in parameters] == [("state", ["open", "closed"])]


def test_yaml_with_a_date_and_a_lone_equals_sign_is_read():
    content = ("openapi: 3.0.0\npaths:\n  /a:\n    get:\n      parameters:\n        - in: query\n          name: since\n"
               "          schema: {type: string, default: 2024-01-31, enum: [=, 2024-01-31]}\n")
    parameter = described(content, "GET", "/a")[0]["query"][0]
    assert parameter["default"] == "2024-01-31" and parameter["allowed_values"] == ["=", "2024-01-31"]


def test_what_is_left_out_is_said():
    content = openapi_description({"/elsewhere": {"$ref": "other.yaml#/paths/a"},
                                   "/a": {"post": {"requestBody": {"content": {"application/json": {"schema": {"$ref": "types.yaml#/A"}}}}},
                                          "get": {"parameters": 5}}},
                                  components={"securitySchemes": {"consent": {"type": "oauth2", "flows": {"authorizationCode": {}}},
                                                                  "key": {"type": "apiKey", "in": "header", "name": "X-Key"}}},
                                  servers=[{"url": "/{version}", "variables": {"version": {"default": "v1"}}}])
    preview = preview_openapi_content(content, "https://api.example.com/docs/openapi.json")
    assert any("/elsewhere" in warning for warning in preview["warnings"]) and any("consent" in warning for warning in preview["warnings"])
    assert preview["suggestions"]["base_url"] == "https://api.example.com/v1"
    assert {"name": "key", "authentication": "api_key_header", "api_key_header_name": "X-Key"} in preview["suggestions"]["authentications"]
    answer = describe_operations_of_description(content, [{"method": "GET", "path": "/a"}, {"method": "POST", "path": "/a"}])
    assert [operation["method"] for operation in answer["operations"]] == ["POST"]              # the broken one does not hide the other
    assert any("GET /a" in warning for warning in answer["warnings"]) and any("types.yaml" in warning for warning in answer["warnings"])
    assert preview_openapi_content(openapi_description({}))["warnings"] == ["The description declares no paths."]


def test_schemas_that_refer_to_each_other_widely_stay_within_the_limit_and_name_what_was_not_expanded():
    schemas = {f"S{level}": {"type": "object", "properties": {f"p{index}": {"$ref": f"#/components/schemas/S{level + 1}"} for index in range(25)}}
               for level in range(7)}
    schemas["S7"] = {"type": "object", "properties": {"name": {"type": "string"}}}
    reference = {"application/json": {"schema": {"$ref": "#/components/schemas/S0"}}}
    content = openapi_description({"/a": {"post": {"requestBody": {"content": reference}, "responses": {"200": {"content": reference}}}}},
                                  components={"schemas": schemas})
    answer = describe_operations_of_description(content, [{"method": "POST", "path": "/a"}])
    operation = answer["operations"][0]
    assert len(operation["parameters_schema"]) <= MAXIMUM_STORED_SCHEMA_CHARACTERS and len(operation["response_schema"]) <= MAXIMUM_STORED_SCHEMA_CHARACTERS
    assert len(json.loads(operation["response_schema"])["properties"]) == 25 and "x-not-expanded" in operation["response_schema"]
    assert any("cut short" in warning for warning in answer["warnings"])


def test_very_long_parameter_lists_also_stay_within_the_limit():
    parameters = [{"in": "query", "name": f"q{index}", "description": "x" * 2000, "schema": {"type": "string"}} for index in range(1500)]
    content = openapi_description({"/a": {"get": {"parameters": parameters}}})
    text = describe_operations_of_description(content, [{"method": "GET", "path": "/a"}])["operations"][0]["parameters_schema"]
    assert len(text) <= MAXIMUM_STORED_SCHEMA_CHARACTERS


def test_a_description_over_the_size_limit_is_refused(monkeypatch):
    monkeypatch.setattr(openapi_description_reading, "MAXIMUM_DESCRIPTION_BYTES", 10)
    with pytest.raises(OpenApiDescriptionError, match="larger than"):
        preview_openapi_content(openapi_description({}))


@pytest.fixture
def sent(monkeypatch):
    """The calls the registry would send, without sending them."""
    calls: list[dict] = []

    def record_call(method, url, **options):
        calls.append(options)
        return SimpleNamespace(failure=None, http_status=200, headers={}, text="", duration_ms=1, parsed_json=lambda: None)

    monkeypatch.setattr(operation_test_call, "send_http_request", record_call)
    monkeypatch.setattr(operation_test_call, "build_authentication", lambda connection: ({}, {}))
    return calls


def send(content_type: str | None, body):
    settings = SimpleNamespace(base_url="https://api.example.com", timeout_seconds=5, is_tls_verified=True, authentication="none")
    parameters = {"body": {}, **({"body_content_type": content_type} if content_type else {})}
    operation = SimpleNamespace(method="POST", path="/a", parameters_schema=json.dumps(parameters))
    return operation_test_call.call_operation(SimpleNamespace(connection_has_rest_connection_settings=[settings]), operation, {"body": body})


def test_a_form_encoded_body_is_sent_as_a_form(sent):
    send("application/x-www-form-urlencoded", {"to": "x", "tags": ["a", "b"], "meta": {"ok": True}, "none": None})
    assert sent[0]["body"] is None and sent[0]["form"] == [("to", "x"), ("tags", "a"), ("tags", "b"), ("meta[ok]", "true")]


@pytest.mark.parametrize("content_type, header", [(None, "application/json"), ("application/merge-patch+json", "application/merge-patch+json")])
def test_json_bodies_are_sent_as_json_also_when_no_content_type_is_recorded(sent, content_type, header):
    send(content_type, {"a": 1})
    assert sent[0]["body"] == {"a": 1} and sent[0]["form"] is None and sent[0]["headers"]["Content-Type"] == header


def test_a_content_type_that_cannot_be_sent_is_not_sent(sent):
    with pytest.raises(RegistryRuleError, match="multipart/form-data"):
        send("multipart/form-data", {"a": 1})
    assert sent == []


def test_other_products_can_prepare_a_body_for_its_content_type():
    content_type = operation_test_call.sendable_content_type("application/x-www-form-urlencoded")
    assert operation_test_call.request_content_for({"a": 1}, content_type) == {"headers": {}, "body": None, "form": [("a", "1")]}
    assert operation_test_call.sendable_content_type(None) == "application/json"
    with pytest.raises(RegistryRuleError):
        operation_test_call.sendable_content_type("text/xml")
