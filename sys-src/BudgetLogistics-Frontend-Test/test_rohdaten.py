import unittest
from unittest.mock import patch
from unittest.mock import MagicMock

import sys
sys.modules["streamlit"] = MagicMock()

from pages.rohdaten import fetch_raw_ais_records


class Test_Rohdaten(unittest.TestCase):
    @patch("pages.rohdaten.get_real_raw_ais_records")
    def test_fetch_raw_ais_records(self,records_mock):
        fetch_raw_ais_records()

        assert records_mock.call_count == 1

