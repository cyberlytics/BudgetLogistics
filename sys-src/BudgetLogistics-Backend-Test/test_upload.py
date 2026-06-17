import unittest
from unittest.mock import Mock
from unittest.mock import patch
from credentials import get_credentials_iam
from client import run_s3_client
from s3bucket import list_existing_buckets
from s3bucket import uploading_file
from botocore.exceptions import ClientError

class Test_Upload(unittest.TestCase):

    @patch("builtins.input",side_effect = ["aws_id_test","aws_secret_test","","aws_arn_test"])
    @patch("credentials.boto3.client")
    def test_credentials(self,client_mock,parameter_mock):

        sts_mock = Mock()
        client_mock.return_value = sts_mock

        sts_mock.assume_role.return_value = {
            "Credentials" : {
                "AccessKeyId" : "access_key_test",
                "SecretAccessKey" : "secret_key_test",
                "SessionToken" : "session_token_test"
            }
        }

        access_key, secret_key, session_token = get_credentials_iam("test_session")

        assert access_key == "access_key_test"
        assert secret_key == "secret_key_test"
        assert session_token == "session_token_test"


    @patch("client.credentials.get_credentials_iam")
    @patch("client.boto3.client")
    def test_client(self,client_mock,cred_mock):#es wird getestet, dass dem client auch wirklich creds zugeordnet werden
        cred_mock.return_value = ["access","secret","session"]
        run_s3_client()
        client_mock.assert_called_with("s3",
        aws_access_key_id="access",
        aws_secret_access_key="secret",
        aws_session_token="session")


    def test_s3bucket(self):
        s3_mock = Mock()
        s3_mock.list_buckets.return_value = {
            "Buckets" : [
                {"Name" : "access_key_test"},
                {"Name" : "secret_key_test"},
                {"Name" : "session_token_test"}
            ]
        }

        buckets = list_existing_buckets(s3_mock)
        if not isinstance(buckets,dict):
            raise TypeError("no dictionary of buckets returned")

        #weil die funktion sich nicht verbinden kann, aber die Exception erkannt wird, wird False ausgegeben
        client_error_mock = Mock()
        client_error_mock.upload_file.side_effect = ClientError({
                "Error" : {
                    "Code" : "test_zahl",
                    "Message" : "test_nachricht"
                }
            },
            "test"
        )
        assert uploading_file(client_error_mock,"test",".") == False

        client_mock = Mock()
        assert uploading_file(client_mock,"file","name") == True

