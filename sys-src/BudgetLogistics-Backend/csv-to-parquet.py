import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from awsgluedq.transforms import EvaluateDataQuality
from awsglue import DynamicFrame

def sparkSqlQuery(glueContext, query, mapping, transformation_ctx) -> DynamicFrame:
    for alias, frame in mapping.items():
        frame.toDF().createOrReplaceTempView(alias)
    result = glueContext.spark_session.sql(query)
    return DynamicFrame.fromDF(result, glueContext, transformation_ctx)

# Default ruleset used by all target nodes with data quality enabled
DEFAULT_DATA_QUALITY_RULESET = """
    Rules = [
        ColumnCount > 0
    ]
"""

def run():
    args = getResolvedOptions(sys.argv, ['JOB_NAME'])
    sc = SparkContext()
    glueContext = GlueContext(sc)
    spark = glueContext.spark_session
    job = Job(glueContext)
    job.init(args['JOB_NAME'], args)

    # Script generated for node AWS Glue Data Catalog
    AWSGlueDataCatalog_node1781448320368 = glueContext.create_dynamic_frame.from_catalog(
        database="budgetlogistics_databank", table_name="aisdk_2025_02_27_test_small_csv",
        transformation_ctx="AWSGlueDataCatalog_node1781448320368")

    # Script generated for node Change Schema
    ChangeSchema_node1781448377640 = ApplyMapping.apply(frame=AWSGlueDataCatalog_node1781448320368,
                                                        mappings=[("col0", "string", "timestamp", "string"),
                                                                  ("col1", "string", "type_of_mobile", "string"),
                                                                  ("col2", "long", "mmsi", "long"),
                                                                  ("col3", "double", "latitude", "double"),
                                                                  ("col4", "double", "longitude", "double"),
                                                                  ("col5", "string", "navigational_status", "string"),
                                                                  ("col6", "double", "rot", "double"),
                                                                  ("col7", "double", "sog", "double"),
                                                                  ("col8", "double", "cog", "double"),
                                                                  ("col9", "long", "heading", "long"),
                                                                  ("col10", "string", "imo", "string"),
                                                                  ("col11", "string", "callsign", "string"),
                                                                  ("col12", "string", "name", "string"),
                                                                  ("col13", "string", "ship_type", "string"),
                                                                  ("col14", "string", "cargo_type", "string"),
                                                                  ("col15", "long", "width", "long"),
                                                                  ("col16", "long", "length", "long"),
                                                                  ("col17", "string", "position_fixing_device",
                                                                   "string"), ("col18", "double", "draught", "double"),
                                                                  ("col19", "string", "destination", "string"),
                                                                  ("col20", "string", "eta", "string"),
                                                                  ("col21", "string", "data_source_type", "string"),
                                                                  ("col22", "long", "antenna_to_bow", "long"),
                                                                  ("col23", "long", "antenna_to_stern", "long"),
                                                                  ("col24", "long", "antenna_to_port", "long"),
                                                                  ("col25", "long", "antenna_to_starboard", "long")],
                                                        transformation_ctx="ChangeSchema_node1781448377640")

    # Script generated for node SQL Query
    SqlQuery32 = '''
                 SELECT *,
                        substring(timestamp, 7, 4) as year,
           substring(timestamp, 4, 2) as month,
           substring(timestamp, 1, 2) as day
                 FROM myDataSource \
                 '''
    SQLQuery_node1781449042967 = sparkSqlQuery(glueContext, query=SqlQuery32,
                                               mapping={"myDataSource": ChangeSchema_node1781448377640},
                                               transformation_ctx="SQLQuery_node1781449042967")
# Bugfix: Uneinhetiliche Längen wurden nicht gelesen
SqlQuery32 = '''
SELECT *,
    year(to_date(timestamp, 'dd.MM.yyyy')) as year,
    month(to_date(timestamp, 'dd.MM.yyyy')) as month_n,
    date_format(to_date(timestamp, 'dd.MM.yyyy'), 'MMM') as month
FROM my_data_table
'''
SQLQuery_node1781449042967 = sparkSqlQuery(glueContext, query = SqlQuery32, mapping = {"myDataSource":ChangeSchema_node1781448377640}, transformation_ctx = "SQLQuery_node1781449042967")

    # Script generated for node Amazon S3
    EvaluateDataQuality().process_rows(frame=SQLQuery_node1781449042967, ruleset=DEFAULT_DATA_QUALITY_RULESET,
                                       publishing_options={
                                           "dataQualityEvaluationContext": "EvaluateDataQuality_node1781448229901",
                                           "enableDataQualityResultsPublishing": True},
                                       additional_options={"dataQualityResultsPublishing.strategy": "BEST_EFFORT",
                                                           "observations.scope": "ALL"})
    AmazonS3_node1781448399457 = glueContext.getSink(path="s3://budgetlogistics-data-2025/processed/",
                                                     connection_type="s3", updateBehavior="UPDATE_IN_DATABASE",
                                                     partitionKeys=["year", "month", "day"], enableUpdateCatalog=True,
                                                     transformation_ctx="AmazonS3_node1781448399457")
    AmazonS3_node1781448399457.setCatalogInfo(catalogDatabase="budgetlogistics_databank",
                                              catalogTableName="ais_data_parquet")
    AmazonS3_node1781448399457.setFormat("glueparquet", compression="snappy")
    AmazonS3_node1781448399457.writeFrame(SQLQuery_node1781449042967)
    job.commit()

if __name__ == "__main__":
    run()