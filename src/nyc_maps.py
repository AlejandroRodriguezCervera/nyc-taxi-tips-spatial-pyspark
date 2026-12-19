"""Folium helpers for the NYC taxi notebook.

visualiza_viajes        -> pickup sample map (inliers in blue, outliers in red) with the NYC bounding box.
aniade_capas_distritos  -> choropleth layer of Community Districts coloured by poverty rate.
"""
import json

import folium
import pandas as pd

NYC_CENTER = (40.734695, -73.990372)


def _bounding_box(boundaries: dict) -> list:
    return [
        (boundaries["min_latitude"], boundaries["min_longitude"]),
        (boundaries["min_latitude"], boundaries["max_longitude"]),
        (boundaries["max_latitude"], boundaries["max_longitude"]),
        (boundaries["max_latitude"], boundaries["min_longitude"]),
        (boundaries["min_latitude"], boundaries["min_longitude"]),
    ]


def _add_markers(fmap: folium.Map, trips: pd.DataFrame, color: str) -> None:
    for lat, lon in trips[["pickup_latitude", "pickup_longitude"]].itertuples(index=False):
        # Coordinates around (0, 0) are GPS errors: they stay in the sample but are not drawn.
        if abs(lat) >= 1:
            folium.Marker((lat, lon), icon=folium.Icon(color=color, icon="map-marker")).add_to(fmap)


def visualiza_viajes(outliers_pd: pd.DataFrame, inliers_pd: pd.DataFrame, boundaries: dict) -> folium.Map:
    """Map a sample of pickups: outliers (outside `boundaries`) in red, inliers in blue."""
    fmap = folium.Map(location=NYC_CENTER, zoom_start=12, tiles="OpenStreetMap")
    folium.PolyLine(_bounding_box(boundaries), color="yellow", weight=4, opacity=0.8).add_to(fmap)
    _add_markers(fmap, outliers_pd, "red")
    _add_markers(fmap, inliers_pd, "blue")
    return fmap


def aniade_capas_distritos(input_map: folium.Map, gdf, value_col: str = "tasa_pobreza") -> None:
    """Add a GeoJSON layer of districts coloured by `value_col`, with every property in the tooltip."""
    geojson = json.loads(gdf.to_json())
    fields = list(geojson["features"][0]["properties"].keys())
    colormap = folium.LinearColormap(
        colors=["green", "yellow", "red"],
        vmin=float(gdf[value_col].min()), vmax=float(gdf[value_col].max()),
    )

    def style(feature):
        value = feature["properties"].get(value_col)
        color = colormap(float(value)) if value is not None else "#cccccc"
        return {"fillColor": color, "color": "black", "weight": 1, "fillOpacity": 0.7}

    folium.GeoJson(
        geojson, name="NYC Community Districts", style_function=style,
        tooltip=folium.GeoJsonTooltip(fields=fields, labels=True),
    ).add_to(input_map)
    folium.LayerControl().add_to(input_map)
