import unittest
import pandas as pd
from data.mock_data import carrier_summary
from data.mock_data import carrier_timeseries
from data.mock_data import carrier_delay_distribution
from data.mock_data import carrier_routes
from data.mock_data import ship_positions
from data.mock_data import raw_ais_records

class Test_Mockdata(unittest.TestCase):

    def test_carrier_summary(self):
        assert type(carrier_summary()) == pd.DataFrame

    def test_carrier_timeseries(self):
        assert type(carrier_timeseries()) == pd.DataFrame

    def test_carrier_delay_distribution(self):
        assert type(carrier_delay_distribution()) == pd.DataFrame

    def test_carrier_routes(self):
        assert type(carrier_routes()) == pd.DataFrame

    def test_ship_positions(self):
        assert type(ship_positions()) == pd.DataFrame

    def test_raw_ais_records(self):
        assert type(raw_ais_records()) == pd.DataFrame
