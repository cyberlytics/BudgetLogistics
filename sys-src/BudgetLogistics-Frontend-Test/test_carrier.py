from pages.carrier import render_kpis#!
from pages.carrier import render_sidebar
from pages.carrier import render_comparison
from pages.carrier import render_detail
from pages import carrier
import unittest
from unittest.mock import Mock
from unittest.mock import MagicMock
from unittest.mock import patch


class Test_Carrier(unittest.TestCase):
    @patch("pages.carrier.st.multiselect")
    @patch("pages.carrier.st.header")
    def test_render_sidebar(self,header_mock,select_mock):#header und multiselect sind wichtige elemente
        render_sidebar()
        assert header_mock.call_count >= 1
        assert select_mock.call_count >= 1


    @patch("pages.carrier.render_kpis.delay_tone")
    @patch("pages.carrier.st")
    @patch("pages.carrier.kpi_card")
    def test_render_kpis(self,kpi_mock,st_mock,delay_mock):
        df_mock = MagicMock()
        #df_mock.mean.return_value = 0

        st_mock.return_value = (Mock(),Mock(),Mock())

        render_kpis(df_mock)

        assert kpi_mock.call_count == 3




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


    @patch("streamlit.multiselect")
    @patch("streamlit.dataframe")
    def test_carrier_summary(self,dataframe_mock,multiselect_mock):
        assert not(carrier.carrier_summary().empty)


    @patch("pages.carrier.render_detail_section")
    @patch("pages.carrier.render_comparison_chart")
    @patch("pages.carrier.render_kpi_section")
    @patch("pages.carrier.render_sidebar")
    def test_main(self,sidebar_mock,kpi_mock,comp_chart_mock,detail_mock):
        carrier.main()
        assert sidebar_mock.call_count >= 1
        assert kpi_mock.call_count >= 1
        assert comp_chart_mock.call_count >= 1
        assert detail_mock.call_count >= 1