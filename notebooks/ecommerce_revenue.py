# Databricks notebook source
import csv
from pathlib import Path

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

# COMMAND ----------

# The Git-folder copy of this notebook uses the shared sample CSV by default.
dbutils.widgets.text("input_path", "../data/ecommerce_orders.csv", "Orders CSV path")
input_path = Path(dbutils.widgets.get("input_path")).resolve()
if not input_path.is_file():
    raise FileNotFoundError(
        f"Orders CSV not found at {input_path}. Set the input_path widget to a readable CSV."
    )

with input_path.open(newline="", encoding="utf-8") as csv_file:
    reader = csv.DictReader(csv_file)
    required_columns = {
        "order_id",
        "order_date",
        "customer_id",
        "product",
        "category",
        "quantity",
        "unit_price",
        "status",
    }
    missing_columns = required_columns - set(reader.fieldnames or ())
    if missing_columns:
        raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing_columns))}")
    source_rows = list(reader)

# COMMAND ----------

schema = StructType(
    [
        StructField("order_id", StringType(), False),
        StructField("order_date", StringType(), False),
        StructField("customer_id", StringType(), False),
        StructField("product", StringType(), False),
        StructField("category", StringType(), False),
        StructField("quantity", StringType(), False),
        StructField("unit_price", StringType(), False),
        StructField("status", StringType(), False),
    ]
)

orders = spark.createDataFrame(source_rows, schema=schema)

# COMMAND ----------

typed_orders = (
    orders.withColumn("order_date", F.to_date("order_date", "yyyy-MM-dd"))
    .withColumn("quantity", F.col("quantity").cast(IntegerType()))
    .withColumn("unit_price", F.col("unit_price").cast("decimal(12, 2)"))
)

invalid_rows = typed_orders.filter(
    F.col("order_id").isNull()
    | (F.trim("order_id") == "")
    | F.col("order_date").isNull()
    | F.col("customer_id").isNull()
    | (F.trim("customer_id") == "")
    | F.col("product").isNull()
    | (F.trim("product") == "")
    | F.col("category").isNull()
    | (F.trim("category") == "")
    | F.col("quantity").isNull()
    | (F.col("quantity") <= 0)
    | F.col("unit_price").isNull()
    | (F.col("unit_price") < 0)
    | F.col("status").isNull()
    | (F.trim("status") == "")
)
if invalid_rows.limit(1).count():
    raise ValueError("Input contains rows with missing or invalid required values.")

valid_orders = (
    typed_orders.filter(F.lower(F.trim("status")) != "cancelled")
    .withColumn(
        "revenue",
        (F.col("quantity") * F.col("unit_price")).cast("decimal(12, 2)"),
    )
)

# COMMAND ----------

category_summary = (
    valid_orders.groupBy("category")
    .agg(
        F.countDistinct("order_id").alias("order_count"),
        F.sum("quantity").alias("units_sold"),
        F.sum("revenue").alias("revenue"),
    )
    .orderBy("category")
)

display(category_summary)

# COMMAND ----------

# For a production job, write the summary to an approved Unity Catalog table or cloud path.
