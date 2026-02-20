import pandas as pd
from pyspark.sql import SparkSession

BRONZE_XLSX = "/home/sahiba/airflow-medical/data/bronze/rep_tb.xlsx"
SILVER_OUT = "/home/sahiba/airflow-medical/data/silver/rep_tb_parquet"

spark = SparkSession.builder.appName("TB Silver").getOrCreate()

# Read Excel with pandas
pdf = pd.read_excel(BRONZE_XLSX)

# Convert to Spark DataFrame
df = spark.createDataFrame(pdf)

# Simple cleaning
df = df.fillna(0)

# Write Parquet
df.write.mode("overwrite").parquet(SILVER_OUT)

spark.stop()
