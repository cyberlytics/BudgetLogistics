import unittest
from unittest.mock import patch
from pages.rohdaten import fetch_raw_ais_records


class Test_Rohdaten(unittest.TestCase):
    @patch("pages.rohdaten.get_real_raw_ais_records")
    def test_fetch_raw_ais_records(self,records_mock):
        assert fetch_raw_ais_records() == records_mock

