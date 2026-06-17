from pages.carrier import render_kpi_section
from pages.carrier import render_sidebar
from pages.carrier import render_comparison_chart
from pages.carrier import render_detail_section
from pages import carrier
import unittest
from unittest.mock import Mock
from unittest.mock import patch


class Test_Carrier(unittest.TestCase):
    @patch("pages.carrier.st.multiselect")
    @patch("pages.carrier.st.header")
    def test_render_sidebar(self,header_mock,select_mock):#header und multiselect sind wichtige elemente
        render_sidebar()
        assert header_mock.call_count >= 1
        assert select_mock.call_count >= 1

    @patch("pages.carrier.mean_delay")
    @patch("pages.carrier.mean_on_time")
    @patch("pages.carrier.total_trips")
    def test_render_kpi_section(self,delay_mock,on_time_mock,trips_mock):
        delay_mock.return_value = 0
        on_time_mock.return_value = 0
        trips_mock.return_value = 0
        render_kpi_section(carrier.carrier_summary())
        assert delay_mock.call_count >= 1
        assert on_time_mock.call_count >= 1
        assert trips_mock.call_count >= 1


    @patch("pages.carrier.st")
    @patch("pages.carrier.px")
    def test_render_comparison_chart(self,plotly_mock,streamlit_mock):
        df_mock = Mock()
        render_comparison_chart(df_mock)
        assert df_mock.sort_values.call_count == 1

    @patch("pages.carrier.render_route_breakdown")
    @patch("pages.carrier.render_delay_distribution")
    @patch("pages.carrier.render_timeseries")
    @patch("pages.carrier.st.selectbox")
    def test_render_detail_section(self,select_mock,timeseries_mock,delay_mock,route_break_mock):
        render_detail_section(Mock())

        assert timeseries_mock.call_count == 1
        assert delay_mock.call_count == 1
        assert route_break_mock.call_count == 1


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