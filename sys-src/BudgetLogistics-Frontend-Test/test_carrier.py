import unittest
from unittest.mock import Mock
from unittest.mock import MagicMock
from unittest.mock import patch

import sys
sys.modules["streamlit"] = MagicMock()

from pages.carrier import render_sidebar
from pages.carrier import render_comparison
from pages.carrier import render_detail

class Test_Carrier(unittest.TestCase):
    @patch("pages.carrier.st.multiselect")
    def test_render_sidebar(self,select_mock):#multiselect ist wichtiges Element
        render_sidebar(["test","test","test","test","test"])
        assert select_mock.call_count >= 1


    @patch("pages.carrier.st")
    @patch("pages.carrier.px")
    def test_render_comparison(self,plotly_mock,streamlit_mock):
        df_mock = Mock()
        render_comparison(df_mock)
        assert df_mock.sort_values.call_count == 1

    @patch("pages.carrier.render_routes")
    @patch("pages.carrier.render_distribution")
    @patch("pages.carrier.st.tabs")
    @patch("pages.carrier.st.selectbox")
    def test_render_detail(self,select_mock,tabs_mock,dist_mock,routes_mock):
        tabs_mock.return_value = (MagicMock(),MagicMock())

        render_detail(Mock())

        assert dist_mock.call_count == 1
        assert routes_mock.call_count == 1
        assert select_mock.call_count == 1

