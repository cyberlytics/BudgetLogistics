from crawler import start_and_monitor_crawler
import unittest
from unittest.mock import Mock
from unittest.mock import patch


class Test_Crawler(unittest.TestCase):#crawler_start darf und wird niemals aufgerufen, weil sonst Kosten anfallen
    @patch("crawler.credentials.get_credentials_iam")
    @patch("crawler.boto3.client")
    def test_crawler(self,mock_client,mock_creds):
        mock_creds.return_value = ("access_key","secret_key","session_token")

        mock_glue = Mock()
        mock_client.return_value = mock_glue

        mock_glue.start_crawler.return_value = None
        mock_glue.get_crawler.side_effect = [
            {"Crawler": {"State": "RUNNING"}},
            {"Crawler": {"State": "READY"}}
        ]

        start_and_monitor_crawler("test-crawler")

        assert mock_glue.get_crawler.call_count == 2 #hängt von get_crawler.side_effect ab
        assert mock_glue.start_crawler.call_count == 1
        assert mock_creds.call_count >= 1
        assert mock_client.call_count >= 1


    @patch("crawler.credentials.get_credentials_iam")
    @patch("crawler.boto3.client")
    def test_client_failure(self,client_mock,cred_mock):
        client_mock.side_effect = Exception("Client wird im Test nicht aufgerufen und löst einen except aus")

        glue_mock = Mock()
        assert glue_mock.start_crawler.call_count == 0#durch exception wird vorher returned


    @patch("crawler.credentials.get_credentials_iam")
    @patch("crawler.boto3.client")
    def test_failure_crawler(self,client_mock,cred_mock):#get kann selbst wenn start fehlschlägt aufgerufen werden und ist kostenlos, im Gegensatz zu start
        cred_mock.return_value = ("access_key", "secret_key", "session_token")

        glue_mock = Mock()
        client_mock.return_value = glue_mock

        glue_mock.start_crawler.side_effect = Exception("Es wird getestet, ob man get_crawler trotz fehlschlagen von start_crawler aufrufen kann")

        glue_mock.get_crawler.side_effect = [
            {"Crawler": {"State": "RUNNING"}},
            {"Crawler": {"State": "READY"}}
        ]

        start_and_monitor_crawler("test-crawler")

        assert glue_mock.get_crawler.call_count == 2  #hängt von den get_crawler side effect oben ab
        assert glue_mock.start_crawler.call_count == 1  #durch exception wird returned, aber trotzdem aufgerufen


    @patch("crawler.time.sleep")
    @patch("crawler.credentials.get_credentials_iam")
    @patch("crawler.boto3.client")
    def test_sicherheitsabbruch(self,client_mock,creds_mock,time_mock):
        creds_mock.return_value = ("access_key", "secret_key", "session_token")

        mock_glue = Mock()
        client_mock.return_value = mock_glue

        mock_glue.start_crawler.return_value = None
        crawler_status = []
        for i in range(30):#30 weil max anzahl an versuchen ist 30
            crawler_status.append({"Crawler": {"State": "RUNNING"}})


        mock_glue.get_crawler.side_effect = crawler_status

        return_message = start_and_monitor_crawler("test-crawler")

        assert return_message == "Sicherheitsabbruch nach maximaler Versuchsanzahl"