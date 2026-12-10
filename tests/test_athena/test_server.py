"""The server answers both wire protocols that botocore has used for Athena."""

import json
import unittest

import pytest

import moto.server as server
from moto import mock_aws, settings


@pytest.fixture(scope="function", autouse=True)
def skip_in_server_mode():
    if settings.TEST_SERVER_MODE:
        raise unittest.SkipTest("No point in testing this in ServerMode")


@mock_aws
def test_rest_json_requests_from_botocore_1_44_17_and_later():
    test_client = server.create_backend_app("athena").test_client()

    res = test_client.post(
        "/workgroups",
        data=json.dumps({"Name": "wg", "Description": "rest-json"}),
        headers={"Content-Type": "application/json"},
    )
    assert res.status_code == 200

    res = test_client.get("/workgroups/wg")
    assert res.status_code == 200
    assert json.loads(res.data)["WorkGroup"]["Description"] == "rest-json"


@mock_aws
def test_json_requests_from_botocore_before_1_44_17():
    test_client = server.create_backend_app("athena").test_client()

    res = test_client.post(
        "/",
        data=json.dumps({"Name": "wg", "Description": "json"}),
        headers={
            "Content-Type": "application/x-amz-json-1.1",
            "X-Amz-Target": "AmazonAthena.CreateWorkGroup",
        },
    )
    assert res.status_code == 200

    res = test_client.post(
        "/",
        data=json.dumps({"WorkGroup": "wg"}),
        headers={
            "Content-Type": "application/x-amz-json-1.1",
            "X-Amz-Target": "AmazonAthena.GetWorkGroup",
        },
    )
    assert res.status_code == 200
    assert json.loads(res.data)["WorkGroup"]["Description"] == "json"
