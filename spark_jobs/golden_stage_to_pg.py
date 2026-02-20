from pyspark.sql import SparkSession
import os

def run_golden_stage():

    base_path = "/home/sahiba/airflow-medical"

    spark = (
        SparkSession.builder
        .appName("TB_Golden_Stage_To_PG")
        .master("local[*]")
        # If you download jdbc jar, uncomment next line:
        # .config("spark.jars", f"{base_path}/postgresql-42.7.3.jar")
        .getOrCreate()
    )

    df = spark.read.parquet(os.path.join(base_path, "data/silver/rep_tb_parquet"))

    # keep only required columns
    df = df.select(
        "setting","date","source","indicator_abbr","indicator_name",
        "dimension","subgroup","estimate","se","ci_lb","ci_ub",
        "population","iso3","indicator_scale","whoreg6","wbincome2025"
    )

    # staging tables (no ids here, MERGE will handle final)
    stg_dim_setting = df.select("setting","iso3","whoreg6","wbincome2025").dropDuplicates()
    stg_dim_indicator = df.select("indicator_abbr","indicator_name","indicator_scale").dropDuplicates()
    stg_dim_breakdown = df.select("dimension","subgroup").dropDuplicates()

    stg_fact_tb = df.select(
        "setting","iso3","whoreg6","wbincome2025",
        "indicator_abbr","indicator_name","indicator_scale",
        "dimension","subgroup",
        "date","source",
        "estimate","se","ci_lb","ci_ub","population"
    )

    url = "jdbc:postgresql://localhost:5432/medical_dw"
    properties = {
        "user": "airflow_user",
        "password": "airflow123",
        "driver": "org.postgresql.Driver"
    }

    # overwrite staging each run
    stg_dim_setting.write.jdbc(url=url, table="stg_dim_setting", mode="overwrite", properties=properties)
    stg_dim_indicator.write.jdbc(url=url, table="stg_dim_indicator", mode="overwrite", properties=properties)
    stg_dim_breakdown.write.jdbc(url=url, table="stg_dim_breakdown", mode="overwrite", properties=properties)
    stg_fact_tb.write.jdbc(url=url, table="stg_fact_tb_metrics", mode="overwrite", properties=properties)

    spark.stop()

if __name__ == "__main__":
    run_golden_stage()
