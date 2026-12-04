"""A cancelled TransactWriteItems changes nothing, and its cost does not grow with the
size of the tables it names.

AWS: "TransactWriteItems is a synchronous write operation that groups up to 100 action
requests ... The actions are completed atomically so that either all of them succeed,
or all of them fail." (DynamoDB API Reference, TransactWriteItems)
"""

import copy
import time
from unittest import mock
from uuid import uuid4

import boto3
import pytest
from botocore.exceptions import ClientError

from moto import mock_aws
from moto.dynamodb.models import Table


def _create(client, range_key: bool = False, stream: bool = False) -> str:
    name = f"T{uuid4()}"
    schema = [{"AttributeName": "pk", "KeyType": "HASH"}]
    attrs = [{"AttributeName": "pk", "AttributeType": "S"}]
    if range_key:
        schema.append({"AttributeName": "sk", "KeyType": "RANGE"})
        attrs.append({"AttributeName": "sk", "AttributeType": "S"})
    kwargs = {}
    if stream:
        kwargs["StreamSpecification"] = {
            "StreamEnabled": True,
            "StreamViewType": "NEW_AND_OLD_IMAGES",
        }
    client.create_table(
        TableName=name,
        KeySchema=schema,
        AttributeDefinitions=attrs,
        BillingMode="PAY_PER_REQUEST",
        **kwargs,
    )
    return name


def _items(client, name: str) -> list:
    return sorted(
        client.scan(TableName=name)["Items"],
        key=lambda i: (i["pk"]["S"], i.get("sk", {}).get("S", "")),
    )


def _failing_check(name: str, key: dict) -> dict:
    return {
        "ConditionCheck": {
            "TableName": name,
            "Key": key,
            "ConditionExpression": "attribute_exists(#n)",
            "ExpressionAttributeNames": {"#n": "never"},
        }
    }


@mock_aws
def test_cancelled_transaction_leaves_every_item_unchanged():
    client = boto3.client("dynamodb", region_name="us-east-1")
    name = _create(client)
    for i in range(3):
        client.put_item(TableName=name, Item={"pk": {"S": f"k{i}"}, "v": {"N": str(i)}})
    before = _items(client, name)

    with pytest.raises(ClientError) as exc:
        client.transact_write_items(
            TransactItems=[
                {"Put": {"TableName": name, "Item": {"pk": {"S": "new"}}}},
                {"Delete": {"TableName": name, "Key": {"pk": {"S": "k0"}}}},
                {
                    "Update": {
                        "TableName": name,
                        "Key": {"pk": {"S": "k1"}},
                        "UpdateExpression": "SET v = :v, extra = :v",
                        "ExpressionAttributeValues": {":v": {"N": "99"}},
                    }
                },
                {
                    "Update": {
                        "TableName": name,
                        "Key": {"pk": {"S": "absent"}},
                        "UpdateExpression": "SET v = :v",
                        "ExpressionAttributeValues": {":v": {"N": "1"}},
                    }
                },
                _failing_check(name, {"pk": {"S": "k2"}}),
            ]
        )
    assert exc.value.response["Error"]["Code"] == "TransactionCanceledException"
    assert _items(client, name) == before


@mock_aws
def test_cancelled_transaction_on_a_range_key_table_leaves_it_unchanged():
    client = boto3.client("dynamodb", region_name="us-east-1")
    name = _create(client, range_key=True)
    client.put_item(TableName=name, Item={"pk": {"S": "a"}, "sk": {"S": "1"}})
    client.put_item(TableName=name, Item={"pk": {"S": "a"}, "sk": {"S": "2"}})
    before = _items(client, name)

    with pytest.raises(ClientError):
        client.transact_write_items(
            TransactItems=[
                # A new hash key, a new range key under an existing hash key, and a delete
                {
                    "Put": {
                        "TableName": name,
                        "Item": {"pk": {"S": "b"}, "sk": {"S": "1"}},
                    }
                },
                {
                    "Put": {
                        "TableName": name,
                        "Item": {"pk": {"S": "a"}, "sk": {"S": "3"}},
                    }
                },
                {
                    "Delete": {
                        "TableName": name,
                        "Key": {"pk": {"S": "a"}, "sk": {"S": "1"}},
                    }
                },
                _failing_check(name, {"pk": {"S": "a"}, "sk": {"S": "2"}}),
            ]
        )
    assert _items(client, name) == before
    assert (
        client.query(
            TableName=name,
            KeyConditionExpression="pk = :p",
            ExpressionAttributeValues={":p": {"S": "b"}},
        )["Items"]
        == []
    )


@mock_aws
def test_cancelled_transaction_writes_no_stream_records():
    client = boto3.client("dynamodb", region_name="us-east-1")
    streams = boto3.client("dynamodbstreams", region_name="us-east-1")
    name = _create(client, stream=True)
    client.put_item(TableName=name, Item={"pk": {"S": "k"}})

    with pytest.raises(ClientError):
        client.transact_write_items(
            TransactItems=[
                {"Put": {"TableName": name, "Item": {"pk": {"S": "new"}}}},
                _failing_check(name, {"pk": {"S": "k"}}),
            ]
        )
    client.transact_write_items(
        TransactItems=[{"Put": {"TableName": name, "Item": {"pk": {"S": "ok"}}}}]
    )

    arn = client.describe_table(TableName=name)["Table"]["LatestStreamArn"]
    shard = streams.describe_stream(StreamArn=arn)["StreamDescription"]["Shards"][0]
    iterator = streams.get_shard_iterator(
        StreamArn=arn, ShardId=shard["ShardId"], ShardIteratorType="TRIM_HORIZON"
    )["ShardIterator"]
    records = streams.get_records(ShardIterator=iterator)["Records"]
    keys = [r["dynamodb"]["Keys"]["pk"]["S"] for r in records]
    assert keys == ["k", "ok"]


@mock_aws
def test_transaction_copies_no_table():
    """The backup copies the items a transaction names, never a whole table."""
    client = boto3.client("dynamodb", region_name="us-east-1")
    name = _create(client)
    client.put_item(TableName=name, Item={"pk": {"S": "k"}})

    copied = []
    real_deepcopy = copy.deepcopy

    def spy(obj, *args, **kwargs):
        copied.append(type(obj))
        return real_deepcopy(obj, *args, **kwargs)

    with mock.patch("moto.dynamodb.models.copy.deepcopy", side_effect=spy):
        with pytest.raises(ClientError):
            client.transact_write_items(
                TransactItems=[
                    {"Put": {"TableName": name, "Item": {"pk": {"S": "new"}}}},
                    _failing_check(name, {"pk": {"S": "k"}}),
                ]
            )
    assert Table not in copied


@mock_aws
def test_transaction_cost_does_not_grow_with_table_size():
    client = boto3.client("dynamodb", region_name="us-east-1")
    small, big = _create(client), _create(client)
    client.put_item(TableName=small, Item={"pk": {"S": "seed"}})
    from moto.dynamodb.models import dynamodb_backends

    table = dynamodb_backends["123456789012"]["us-east-1"].tables[big]
    for i in range(20_000):
        table.put_item({"pk": {"S": f"k{i}"}, "payload": {"S": "x" * 200}})

    def timed(name: str) -> float:
        start = time.perf_counter()
        for i in range(20):
            client.transact_write_items(
                TransactItems=[
                    {
                        "Put": {
                            "TableName": name,
                            "Item": {"pk": {"S": f"t{i}"}, "v": {"N": "1"}},
                        }
                    }
                ]
            )
        return time.perf_counter() - start

    small_time, big_time = timed(small), timed(big)
    # Copying a 20,000-item table on every call made this about 100 times slower.
    assert big_time < small_time * 3 + 0.5, (small_time, big_time)
