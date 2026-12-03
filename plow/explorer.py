"""A small drawing workspace to verify ipyleaflet and Shiny together."""

import polars as pl
from ipyleaflet import GeoJSON, GeomanDrawControl, Map, basemaps
from shiny import reactive, render, ui
from shinywidgets import reactive_read, render_widget

from plow.sample import MAP_CENTER
from plow.spatial import SQUARE_METERS_PER_SQUARE_MILE, map_features, summarize_zone


def sample_explorer(input, output, session, cells: pl.DataFrame) -> None:
    """Register a session's map and a summary of its current drawings."""
    features = map_features(cells)
    draw_style = {"color": "#270075", "fillColor": "#fff080", "fillOpacity": 0.4}
    drawing = GeomanDrawControl(
        polygon={"pathOptions": draw_style, "allowSelfIntersection": False},
        rectangle={"pathOptions": draw_style},
        polyline={},
        circlemarker={},
        drag=False,
        cut=False,
        rotate=False,
    )
    drawing_map_widget = Map(
        center=MAP_CENTER,
        zoom=13,
        basemap=basemaps.OpenStreetMap.Mapnik,
        scroll_wheel_zoom=False,
    )
    drawing_map_widget.add(
        GeoJSON(
            data=features,
            style={"color": "#270075", "weight": 2, "fillOpacity": 0.3, "pmIgnore": True},
        )
    )
    drawing_map_widget.add(drawing)

    @render_widget
    def drawing_map():
        return drawing_map_widget

    @render.ui
    def zone_summary():
        shapes = reactive_read(drawing, "data")
        if not shapes:
            text = "Draw a zone or use a sample area to see its estimated population and area."
        else:
            geometry = {"type": "GeometryCollection", "geometries": [s["geometry"] for s in shapes]}
            summary = summarize_zone(geometry, cells).row(0, named=True)
            text = (
                f"Within the sample areas: {summary['people']:.1f} estimated people "
                f"across {summary['area_m2'] / SQUARE_METERS_PER_SQUARE_MILE:.3f} square miles."
            )
        return ui.tags.p(text, role="status", aria_live="polite", class_="zone-status")

    @reactive.effect
    @reactive.event(input.clear_zone)
    def clear_zone():
        drawing.data = []

    @reactive.effect
    @reactive.event(input.use_area)
    def use_area():
        feature = next(
            f for f in features["features"] if f["properties"]["cell_id"] == input.sample_area()
        )
        drawing.data = [
            {
                "type": "Feature",
                "geometry": feature["geometry"],
                "properties": {"type": "polygon", "style": draw_style},
            }
        ]
