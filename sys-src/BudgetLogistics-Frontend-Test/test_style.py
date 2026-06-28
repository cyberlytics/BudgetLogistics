from unittest.mock import Mock
from unittest.mock import MagicMock
from unittest.mock import patch
import unittest

import sys
sys.modules["streamlit"] = MagicMock()

from style import apply_global_css
from style import kpi_card
from style import page_footer
from style import plotly_layout


class Test_Style(unittest.TestCase):
    @patch("style.st.markdown")
    def test_apply_global_css(self,markdown_mock):
        apply_global_css()

        assert markdown_mock.call_count == 1

    @patch("style.st.markdown")
    def test_kpi_card(self,markdown_mock):
        kpi_card("","")

        assert markdown_mock.call_count == 1

    @patch("style.st.markdown")
    def test_page_footer(self, markdown_mock):
        page_footer()

        assert markdown_mock.call_count == 1

    def test_plotly_layout(self):
        fig_mock = Mock()
        returned_value = plotly_layout(fig_mock)
        assert returned_value == fig_mock