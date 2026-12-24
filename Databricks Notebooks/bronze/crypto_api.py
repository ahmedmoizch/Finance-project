# Databricks notebook source
import requests
from pyspark.sql.types import StructType, StructField, IntegerType, StringType
import pyspark.sql.functions as F

# COMMAND ----------

api_key = "texmif9xjpe0rbh7nui8"
# Replace with the exact endpoint provided in your dashboard documentation
sym = "BTC+ETH+BNB"
url = f"https://api.freecryptoapi.com/v1/getData?symbol={sym}"


headers = {
    "Authorization": f"Bearer {api_key}"
}

response = requests.get(url, headers=headers)
    
# 1. Check for HTTP errors (400, 401, 404, 500, etc.)
response.raise_for_status() 
    
# 2. Attempt to parse JSON
data = response.json()
print("Crypto Data:", data)


# COMMAND ----------

df = spark.createDataFrame(data["symbols"])

df = (
    df.withColumn("source_api", F.lit("FreeCryptoAPI"))
)

df = df.withColumn('ingested_at', F.current_timestamp())



# COMMAND ----------

df.display()

# COMMAND ----------

df.write.format('delta') \
      .mode('append') \
      .option("mergeSchema", "true") \
      .saveAsTable('finance.bronze.crypto')