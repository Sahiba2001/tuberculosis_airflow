from pyspark.sql import SparkSession
from pyspark.sql.functions import col, dense_rank
from pyspark.sql.window import Window

SILVER_IN = "/home/sahiba/airflow-medical/data/silver/rep_tb_parquet"
GOLD_OUT = "/home/sahiba/airflow-medical/data/gold"

spark = SparkSession.builder.appName("TB Golden Simple").getOrCreate()
df = spark.read.parquet(SILVER_IN)

# Keep only required columns
df = df.select(
    "setting", "date", "source",
    "indicator_abbr", "indicator_name",
    "dimension", "subgroup",
    "estimate", "se", "ci_lb", "ci_ub", "population",
    "iso3", "indicator_scale", "whoreg6", "wbincome2025"
)

# -------------------------
# Dimensions (simple)
# -------------------------
dim_setting = df.select("setting", "iso3", "whoreg6", "wbincome2025").distinct()
dim_indicator = df.select("indicator_abbr", "indicator_name", "indicator_scale").distinct()
dim_breakdown = df.select("dimension", "subgroup").distinct()

# Add IDs (dense_rank)
dim_setting = dim_setting.withColumn("setting_id", dense_rank().over(Window.orderBy("setting", "iso3")))
dim_indicator = dim_indicator.withColumn("indicator_id", dense_rank().over(Window.orderBy("indicator_abbr", "indicator_name")))
dim_breakdown = dim_breakdown.withColumn("breakdown_id", dense_rank().over(Window.orderBy("dimension", "subgroup")))

# -------------------------
# Fact (only required measures + date + source)
# -------------------------
fact = (
    df.join(dim_setting, ["setting", "iso3", "whoreg6", "wbincome2025"], "left")
      .join(dim_indicator, ["indicator_abbr", "indicator_name", "indicator_scale"], "left")
      .join(dim_breakdown, ["dimension", "subgroup"], "left")
      .select(
          "setting_id", "indicator_id", "breakdown_id",
          "date", "source",
          col("estimate").cast("double"),
          col("se").cast("double"),
          col("ci_lb").cast("double"),
          col("ci_ub").cast("double"),
          col("population").cast("double"),
      )
)

# Write outputs
dim_setting.write.mode("overwrite").parquet(f"{GOLD_OUT}/dim_setting")
dim_indicator.write.mode("overwrite").parquet(f"{GOLD_OUT}/dim_indicator")
dim_breakdown.write.mode("overwrite").parquet(f"{GOLD_OUT}/dim_breakdown")
fact.write.mode("overwrite").parquet(f"{GOLD_OUT}/fact_tb_metrics")

spark.stop()
