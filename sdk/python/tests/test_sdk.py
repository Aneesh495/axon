"""
Tests for Axon Python SDK client interfaces.
"""

from unittest.mock import patch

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


if __name__ == "__main__":
    test_subject_formatting()
    test_client_initialization()
    test_readme_graph_query()
    print("Python SDK tests passed.")
