# Databricks notebook source
import pyspark.sql.functions as F
from pyspark.sql.types import *

# COMMAND ----------

df = spark.readStream.table('finance.bronze.crypto')

# COMMAND ----------

df = (
    df.withColumn("symbol", F.col("symbol").cast(StringType()))
    .withColumn("source_api", F.col("source_api").cast(StringType()))
    .withColumn("source_exchange", F.col("source_exchange").cast(StringType()))
    .withColumn("last", F.col("last").cast(DoubleType()))
    .withColumn("last_btc", F.col("last_btc").cast(DoubleType()))
    .withColumn("lowest", F.col("lowest").cast(DoubleType()))
    .withColumn("highest", F.col("highest").cast(DoubleType()))
    .withColumn("daily_change_percentage", F.col("daily_change_percentage").cast(DoubleType()))
    .withColumn("date", F.to_timestamp(F.col("date"), "yyyy-MM-dd HH:mm:ss"))
    .withColumn("ingested_at", F.col("ingested_at").cast(TimestampType()))
)

# COMMAND ----------

df = df.withColumn('currency', F.lit('USDT'))

# COMMAND ----------

df.writeStream.format('delta') \
        .outputMode('append') \
        .option('checkpointLocation', '/Volumes/finance/silver/crypto') \
        .trigger(availableNow=True) \
        .toTable('finance.silver.crypto')