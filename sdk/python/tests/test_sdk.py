"""
Tests for Axon Python SDK client interfaces.
"""

import io
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from axon import AxonClient, Subject


def test_subject_formatting():
    s1 = Subject("user", "alice")
    assert s1.to_string() == "user:alice"

    s2 = Subject("group", "engineering", "member")
    assert s2.to_string() == "group:engineering#member"


def test_client_initialization():
    client = AxonClient("http://127.0.0.1:9080", auth_token="secret_token")
    assert client.endpoint_url == "http://127.0.0.1:9080"
    assert client.auth_token == "secret_token"


def test_readme_graph_query():
    client = AxonClient("http://localhost:9080")
    with patch.object(client, "_post", return_value={"data": {"viewer": {"id": "demo"}}}) as post:
        result = client.query("{ viewer { id name } }")
    post.assert_called_once_with("/graphql", {"query": "{ viewer { id name } }", "variables": {}})
    assert result.errors is None
    assert result.data == {"viewer": {"id": "demo"}}


def test_query_does_not_hide_transport_failure():
    client = AxonClient()
    with patch("axon.client.urllib.request.urlopen", side_effect=URLError("test server unavailable")):
        result = client.query("{ viewer { id } }")
    assert result.data is None
    assert result.errors and "test server unavailable" in result.errors[0]


def test_query_does_not_hide_non_graphql_http_failure():
    client = AxonClient()
    failure = HTTPError(client.endpoint_url, 502, "Bad Gateway", None, io.BytesIO(b"gateway"))
    with patch("axon.client.urllib.request.urlopen", side_effect=failure):
        result = client.query("{ viewer { id } }")
    assert result.data is None
    assert result.errors and "502" in result.errors[0]


def test_query_keeps_http_failure_for_a_generic_json_envelope():
    client = AxonClient()
    for body in (b'{"message":"maintenance"}', b'{}', b'{"data":{"stale":true},"errors":[]}'):
        stream = io.BytesIO(body)
        failure = HTTPError(client.endpoint_url, 503, "Unavailable", None, stream)
        with patch("axon.client.urllib.request.urlopen", side_effect=failure):
            result = client.query("{ viewer { id } }")
        assert result.data is None
        assert result.errors and "503" in result.errors[0]
        assert stream.closed


def test_query_preserves_graphql_partial_data_and_errors():
    client = AxonClient()
    errors = [{"message": "Name is unavailable", "path": ["viewer", "name"]}]
    payload = {"data": {"viewer": {"id": "demo", "name": None}}, "errors": errors}
    with patch.object(client, "_post", return_value=payload):
        result = client.query("{ viewer { id name } }")
    assert result.data == payload["data"]
    assert result.errors == errors


def test_query_reports_non_object_json_responses():
    client = AxonClient()
    for body in (b"null", b"[]", b'"upstream response"', b"42"):
        with patch("axon.client.urllib.request.urlopen", return_value=io.BytesIO(body)):
            result = client.query("{ viewer { id } }")
        assert result.data is None
        assert result.errors == ["Expected a JSON object from Axon"]


def test_query_reports_non_object_http_error_body():
    client = AxonClient()
    for body in (b"[]", b"\xff"):
        stream = io.BytesIO(body)
        failure = HTTPError(client.endpoint_url, 502, "Bad Gateway", None, stream)
        with patch("axon.client.urllib.request.urlopen", side_effect=failure):
            result = client.query("{ viewer { id } }")
        assert result.data is None
        assert result.errors and "502" in result.errors[0]
        assert stream.closed


def test_check_only_accepts_boolean_decision():
    client = AxonClient()
    for value in ("false", "true", 1, None, [], {}):
        with patch.object(client, "_post", return_value={"allowed": value}):
            result = client.check("doc", "one", "view", Subject("user", "alice"))
            assert result.allowed is False
    with patch.object(client, "_post", return_value={"allowed": True, "depth": 2, "trace": ["a"]}):
        assert client.check("doc", "one", "view", Subject("user", "alice")).allowed is True


if __name__ == "__main__":
    test_subject_formatting()
    test_client_initialization()
    test_readme_graph_query()
    test_query_does_not_hide_transport_failure()
    test_query_does_not_hide_non_graphql_http_failure()
    test_query_keeps_http_failure_for_a_generic_json_envelope()
    test_query_preserves_graphql_partial_data_and_errors()
    test_query_reports_non_object_json_responses()
    test_query_reports_non_object_http_error_body()
    test_check_only_accepts_boolean_decision()
    print("Python SDK tests passed.")
