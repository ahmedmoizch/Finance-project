# Databricks notebook source
# MAGIC %pip install lxml
# MAGIC %pip install html5lib

# COMMAND ----------

# MAGIC %restart_python

# COMMAND ----------

import requests
import io
from bs4 import BeautifulSoup
import pandas as pd
import pyspark.sql.functions as F

# COMMAND ----------

url = "https://tradingeconomics.com/commodities"


headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Referer': 'https://www.google.com/',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

# IMPORTING AND STORING DATA IN CSV FILE
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")
#print(soup)

#for cell in soup.find_all("td", class_="datatable-item-first"):
#    div_element = cell.find("div")
#    if div_element:
#        div_element.decompose()

html_data = io.StringIO(str(soup))
df = pd.read_html(html_data)
df_energy = df[0]
df_metals = df[1]

# COMMAND ----------

# Cancatinate two tables
df_energy = spark.createDataFrame(df_energy)
df_metals = spark.createDataFrame(df_metals)

df = df_energy.withColumnRenamed('Energy', 'Metals')
df_vertical = df.unionByName(df_metals, allowMissingColumns=True)
# display(df_vertical)

# COMMAND ----------

df = df_vertical.withColumn('last_updated_timestamp', F.current_timestamp())

# COMMAND ----------

df.write.format('delta') \
      .mode('append') \
      .option("mergeSchema", "true") \
      .saveAsTable('finance.bronze.commodity')

# COMMAND ----------

# display(df)