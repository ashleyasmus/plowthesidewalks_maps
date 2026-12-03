"""Plotly presentation for the foundation review."""

import plotly.express as px
import polars as pl

from plow.sample import MAP_CENTER
from plow.spatial import map_features


def sample_map(cells: pl.DataFrame):
    """Show the same Polars sample data in Plotly's MapLibre renderer."""
    fig = px.choropleth_map(
        cells.drop("geometry"),
        geojson=map_features(cells),
        locations="cell_id",
        featureidkey="properties.cell_id",
        color="people",
        hover_name="name",
        color_continuous_scale=["#cbb8ea", "#270075"],
        labels={"people": "Sample people"},
        map_style="open-street-map",
        center={"lat": MAP_CENTER[0], "lon": MAP_CENTER[1]},
        zoom=12,
        opacity=0.75,
    )
    fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 0}, uirevision="sample")
    return fig
