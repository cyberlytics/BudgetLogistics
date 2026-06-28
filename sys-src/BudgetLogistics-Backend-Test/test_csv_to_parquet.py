import sys
from pathlib import Path
import unittest
from unittest.mock import Mock, patch
import importlib

backend_path = Path(__file__).resolve().parent.parent / "BudgetLogistics-Backend"
sys.path.append(str(backend_path))

# AWS Bibliotheken mit Mocks vortäuschen
sys.modules['awsglue'] = Mock()
sys.modules['awsglue.transforms'] = Mock()
sys.modules['awsglue.utils'] = Mock()
sys.modules['awsglue.context'] = Mock()
sys.modules['awsglue.job'] = Mock()
sys.modules['awsgluedq.transforms'] = Mock()
sys.modules['pyspark'] = Mock()
sys.modules['pyspark.context'] = Mock()

csv_to_parquet = importlib.import_module("csv-to-parquet")

class Test_CsvToParquet(unittest.TestCase):
    @patch.object(csv_to_parquet, "DynamicFrame")
    def test_spark_sql_query(self, mock_dynamic_frame_class):
        # Mocks einrichten
        mock_glue_context = Mock()
        mock_sql_result = Mock()
        mock_frame = Mock()

        mock_glue_context.spark_session.sql.return_value = mock_sql_result

        # sparkSqlQuery aufrufen
        result = csv_to_parquet.sparkSqlQuery(
            glueContext = mock_glue_context,
            query = "SELECT * FROM my_table",
            mapping = {"my_alias": mock_frame},
            transformation_ctx = "test_ctx"
        )

        # Assertions
        # Temp-View registriert?
        mock_frame.toDF.assert_called_once()
        mock_frame.toDF.return_value.createOrReplaceTempView.assert_called_once_with("my_alias")

        # SQL-Query ausgeführt?
        mock_glue_context.spark_session.sql.assert_called_once_with("SELECT * FROM my_table")

        # Ergebnis in DynamicFrame konvertiert?
        mock_dynamic_frame_class.fromDF.assert_called_once_with(mock_sql_result, mock_glue_context, "test_ctx")

        # Stimmt Endergebnis?
        self.assertEqual(result, mock_dynamic_frame_class.fromDF.return_value)