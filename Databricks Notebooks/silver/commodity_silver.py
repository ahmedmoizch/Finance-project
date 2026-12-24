# Databricks notebook source
import pyspark.sql.functions as F
import pyspark.sql.types as T
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

# COMMAND ----------

df = spark.readStream.table('finance.bronze.commodity')

# COMMAND ----------

df = df.withColumnRenamed("Metals", 'Symbol')

# COMMAND ----------

df = df.withColumn('%Chg', F.regexp_replace(F.col('%Chg'), "%", ""))
df = df.withColumn('Weekly', F.regexp_replace(F.col('Weekly'), "%", ""))
df = df.withColumn('Monthly', F.regexp_replace(F.col('Monthly'), "%", ""))

df = df.withColumn('YoY', F.regexp_replace(F.col('YoY'), "%", ""))
df = df.withColumn('YTD', F.regexp_replace(F.col('YTD'), "%", ""))

# COMMAND ----------

df = df.drop('Date')

# COMMAND ----------

df = df \
    .withColumn('Symbol', F.trim(F.col('Symbol')).cast(StringType())) \
    .withColumn('Price', F.trim(F.col('Price')).cast(DoubleType())) \
    .withColumn('Chg', F.trim(F.col('Chg')).cast(DoubleType())) \
    .withColumn('%Chg', F.trim(F.col('%Chg')).cast(DoubleType())) \
    .withColumn('Weekly', F.trim(F.col('Weekly')).cast(DoubleType())) \
    .withColumn('Monthly',F.trim(F.col('Monthly')).cast(DoubleType())) \
    .withColumn('YTD', F.trim(F.col('YTD')).cast(DoubleType())) \
    .withColumn('YoY', F.trim(F.col('YoY')).cast(DoubleType())) \
    .withColumn('last_updated_timestamp', F.col('last_updated_timestamp').cast(TimestampType()))

# COMMAND ----------

df = df.withColumn('Chg', F.expr(" Case when `%Chg` < 0 then -1 * `Chg` else `Chg` end"))

# COMMAND ----------

df.writeStream.format('delta') \
        .outputMode('append') \
        .option('checkpointLocation', '/Volumes/finance/silver/commodity') \
        .trigger(availableNow=True) \
        .toTable('finance.silver.commodity')