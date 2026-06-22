from unittest.mock import Mock
from unittest.mock import MagicMock
from unittest.mock import patch
import unittest
from data.athena import execute_athena_query
from data.athena import get_query_results

class Test_Athena(unittest.TestCase):

    def test_execute_athena_query(self):
        query_ex_mock = Mock()
        query_ex_mock.start_query_execution.return_value = {"QueryExecutionId" : "Test zur Query Execution erfolgreich"}

        response = execute_athena_query(query_ex_mock,"test","test")

        assert query_ex_mock.start_query_execution.call_count == 1
        assert response == "Test zur Query Execution erfolgreich"


    @patch("data.athena.pd.DataFrame")
    def test_get_query_results(self,dataframe_mock):
        response_mock = MagicMock()
        response_mock.get_query_execution.return_value = {"QueryExecution" : {"Status" : {"State" : "SUCCEEDED"}},
                                      "ResultSet" : {"Rows" : [{"Data" : "test"},{"Data" : "test"}]}
                                      }

        get_query_results(response_mock,Mock())

        assert dataframe_mock.call_count == 1#testen ob dataframe returned? und vielleicht fehlschlag?
