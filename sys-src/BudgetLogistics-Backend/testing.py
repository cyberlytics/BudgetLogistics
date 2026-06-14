from unittest.mock import Mock
from credentials import get_credentials_iam
from client import run_s3_client
from s3bucket import list_existing_buckets
from s3bucket import uploading_file
from botocore.client import BaseClient

def test_credentials():
    parameter_mock = Mock()
    access_key,secret_key,session_token = get_credentials_iam(parameter_mock)

    if not isinstance(access_key,str):
        raise("returned access_key must be String")
    if not isinstance(secret_key,str):
        raise("returned secret_key must be String")
    if not isinstance(session_token,str):
        raise("returned session_token must be String")


def test_client():
    test_client = run_s3_client()
    if not isinstance(test_client,BaseClient):
        raise("no Client was returned")


def test_s3bucket():
    s3_mock = Mock()

    buckets = list_existing_buckets(s3_mock)
    if not isinstance(buckets,dict):
        raise("no dictionary of buckets returned")

    #weil die funktion sich nicht verbinden kann wird False ausgegeben
    assert(uploading_file("wrong parameter, should be client","test","."),False)

    client_mock = Mock()
    assert(uploading_file(client_mock,"file","name"),True)


