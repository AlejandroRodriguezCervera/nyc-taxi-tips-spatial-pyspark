# Data

## Not included: taxi trips (~2 GB)

`yellow_tripdata_2015-01.csv`: NYC TLC yellow-taxi trips for January 2015, **with pickup/drop-off coordinates** (newer TLC Parquet files only contain zone IDs). Sources:

- NYC Open Data, *2015 Yellow Taxi Trip Data*: https://data.cityofnewyork.us/Transportation/2015-Yellow-Taxi-Trip-Data/2yzn-sicd (filter `tpep_pickup_datetime` to January 2015 and export as CSV).
- Field definitions: https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf

The notebook expects the original TLC column names (`tpep_pickup_datetime`, `pickup_longitude`, …).

## Included

- `NYC_Community_Districts.geojson`: Community District polygons (`BoroCD`), NYC Department of City Planning, via NYC Open Data.
- `nyc_ehdp_neighborhood_poverty.csv`, `nyc_ehdp_unemployment.csv`: neighbourhood poverty and unemployment rates by geography and period, NYC Environment & Health Data Portal (NYC Department of Health and Mental Hygiene). The notebook keeps rows with `GeoType == "CD"` and `TimePeriod` starting with 2015.
