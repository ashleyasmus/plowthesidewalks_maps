"""Spatial calculations using Polars ST; areas are measured in projected meters."""

import json

import polars as pl
import polars_st as st

LOCAL_CRS = 26916
SQUARE_METERS_PER_SQUARE_MILE = 2_589_988.110336


def map_features(areas: pl.DataFrame) -> dict:
    """Project prepared areas to longitude/latitude for either map widget."""
    return areas.with_columns(st.geom().st.to_srid(4326)).st.__geo_interface__


def summarize_zone(geometry: dict, cells: pl.DataFrame) -> pl.DataFrame:
    """Allocate sample counts by the fraction of each cell inside a GeoJSON zone.

    Cells contain projected geometry, people, and area_m2. The GeoJSON geometry
    comes from the drawing widget in longitude/latitude. Source-tract allocation
    will replace the sample-cell input when refreshed census data is introduced.
    """
    zone = pl.select(
        geometry=st.from_geojson(pl.lit(json.dumps(geometry)))
        .st.set_srid(4326)
        .st.to_srid(LOCAL_CRS)
        .st.make_valid()
        .st.unary_union()
    )
    clipped = cells.with_columns(
        st.geom().st.intersection(pl.lit(zone["geometry"][0])).alias("geometry")
    ).with_columns(st.area().alias("overlap_m2"))
    return clipped.select(
        (pl.col("people") * pl.col("overlap_m2") / pl.col("area_m2")).sum().alias("people"),
        pl.col("overlap_m2").sum().alias("area_m2"),
    )
