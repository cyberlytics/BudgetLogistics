from ingest import upload_raw_data
import unittest
from unittest.mock import patch
import pandas as pd

class Test_Ingest(unittest.TestCase):
    @patch("ingest.os.remove")
    @patch("ingest.s3bucket.uploading_file")
    @patch("ingest.s3bucket.list_existing_buckets")
    @patch("ingest.client.run_s3_client")
    @patch("ingest.pd.DataFrame.to_parquet")
    @patch("ingest.pd.read_csv")
    @patch("ingest.os.path.exists")
    def test_successfull_path(self,path_mock,read_csv_mock,parquet_mock,client_mock,list_bucket_mock,upload_mock,remove_mock):
        path_mock.return_value = True
        read_csv_mock.return_value = pd.DataFrame()
        parquet_mock.return_value = "test"
        list_bucket_mock.return_value = {"Buckets" : [{"Name" : "Testzugriff"}]}
        upload_mock.return_value = True

        upload_raw_data("test")

        assert client_mock.call_count >= 1
        assert upload_mock.call_count >= 1
        assert remove_mock.call_count >= 1

    @patch("ingest.os.path.exists")
    def test_read_csv_exception(self,path_mock):
        path_mock.return_value = True

        exception_message = upload_raw_data("test")

        assert exception_message == "read_csv Exception thrown"

    @patch("ingest.pd.read_csv")
    @patch("ingest.os.path.exists")
    def test_parquet_exception(self,path_mock,read_csv_mock):
        path_mock.return_value = True
        read_csv_mock.return_value = "ungueltige parquet Eingabe"

        exception_message = upload_raw_data("test")

        assert exception_message == "to_parquet Exception thrown"

    @patch("ingest.os.remove")
    @patch("ingest.client.run_s3_client")
    @patch("ingest.pd.DataFrame.to_parquet")
    @patch("ingest.pd.read_csv")
    @patch("ingest.os.path.exists")
    def test_aws_communication_exception(self,path_mock,read_csv_mock,parquet_mock,client_mock,remove_mock):
        path_mock.return_value = True
        read_csv_mock.return_value = pd.DataFrame()
        parquet_mock.return_value = "test"
        client_mock.return_value = Exception("Verbindung konnte nie aufgebaut werden, aber temp_parquet_file wird trotzdem mit remove entfernt")

        upload_raw_data("test")

        assert remove_mock.call_count >= 1
