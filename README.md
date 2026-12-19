# Do New Yorkers tip less in poorer neighbourhoods? PySpark + spatial SQL on 12.7M taxi trips

A distributed data pipeline on **Databricks** that cleans 12.7 million NYC yellow-taxi trips, assigns each pickup and drop-off to one of the city's 59 Community Districts with a **point-in-polygon spatial join**, and tests whether tipping is related to the district's poverty and unemployment rates.

📓 **Notebook:** [`notebooks/nyc_taxi_tips_spatial.ipynb`](notebooks/nyc_taxi_tips_spatial.ipynb)
🗺️ **Maps:** [pickups inside/outside NYC](docs/maps/pickups_inliers_outliers.html) · [district poverty choropleth](docs/maps/districts_poverty.html)

## Answer

**Not at trip level.** Among credit-card trips, the correlation between tip percentage and district poverty or unemployment is negligible (|r| < 0.033). Aggregated to one row per district, the correlation between median tip and unemployment jumps to **r ≈ −0.33**. That jump is an aggregation effect: reading it as "unemployed people tip less" would be an **ecological fallacy**.

## Pipeline

| Step | What | Scale |
|---|---|---|
| 1. Ingest & clean | Read ~2 GB CSV, drop invalid amounts/distances, trips < 1 km or < 2 min; derive duration, speed, tip %, hour and weekday | 12.7M → **11.49M** trips |
| 2. Geo outliers | Flag pickups outside the NYC bounding box, map samples with Folium | 203,333 outliers |
| 3. District layer | Join Community District polygons with 2015 poverty and unemployment (GeoPandas) | 59 districts |
| 4. Spatial join | Deterministic 10% hash sample, `ST_Point` + `ST_Contains`, broadcast of the polygon table, LEFT joins for pickup and drop-off | **1.13M** trips |
| 5. Analysis | Trip-level and district-level Pearson correlations | – |

## Engineering decisions

- **Reproducible sampling across clusters**: `sample(seed)` depends on partitioning, so trips are bucketed by `xxhash64(pickup, dropoff) % 100` and 10 buckets are kept.
- **Broadcast spatial join**: the 59 polygons go to every executor and the 1.1M-row side is never shuffled.
- **Robust statistics**: mean speed is 63 mph because of corrupt records versus a median of 11 mph, so medians are used for district aggregates.
- **Serverless-aware caching**: `cache()` is attempted and skipped gracefully where Databricks Serverless does not support it.
- Heavy work stays in Spark; only small samples and aggregates are converted to pandas.

## Run it

**Databricks (recommended, Free Edition works):** create a volume `workspace.default.nyc_taxi`, upload the taxi CSV and the three files in `data/`, import the notebook and `src/nyc_maps.py` into the same workspace folder, and run on Serverless (environment v5, Spark 4.1). Databricks provides the `ST_*` functions natively.

**Locally:** `pip install -r requirements.txt`, start a Spark 4.1 session with Apache Sedona 1.9 registered (`SedonaContext.create(spark)`), put the data files in `notebooks/` and run the notebook from there.

## Data

| File | Source | In repo |
|---|---|---|
| `yellow_tripdata_2015-01.csv` (~2 GB) | NYC Taxi & Limousine Commission, January 2015 yellow-taxi trips with coordinates ([NYC Open Data: 2015 Yellow Taxi Trip Data](https://data.cityofnewyork.us/Transportation/2015-Yellow-Taxi-Trip-Data/2yzn-sicd)) | ❌ download |
| `NYC_Community_Districts.geojson` | NYC Department of City Planning, Community Districts | ✅ |
| `nyc_ehdp_neighborhood_poverty.csv`, `nyc_ehdp_unemployment.csv` | [NYC Environment & Health Data Portal](https://a816-dohbesp.nyc.gov/IndicatorPublic/) | ✅ |

See [`data/README.md`](data/README.md).

## Stack

PySpark 4.1 · Databricks Serverless · Spark spatial SQL (Databricks `ST_*` / Apache Sedona) · GeoPandas · Folium · pandas

## Context

Originally developed during the Master's in Big Data, Data Science & AI (Universidad Complutense de Madrid) and restructured as a standalone project. Notebook narrative is in English; some code identifiers are in Spanish.

## Author

**Alejandro Rodríguez Cervera** · [GitHub](https://github.com/AlejandroRodriguezCervera)
