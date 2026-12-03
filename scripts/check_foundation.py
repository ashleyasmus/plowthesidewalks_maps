"""Run a small, offline compatibility check: uv run python -m scripts.check_foundation."""

import json
from importlib.metadata import version
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

import polars as pl
import polars_st as st

from plow.sample import sample_cells
from plow.spatial import LOCAL_CRS, map_features, summarize_zone
from plow.story import sample_map
from plow.tables import sample_scorecard


def main() -> None:
    cells = sample_cells()
    assert cells["area_m2"].to_list() == [250_000, 750_000]
    features = map_features(cells)
    assert len(features["features"]) == 2
    assert json.loads(json.dumps(features))["type"] == "FeatureCollection"

    # A map-coordinate round trip should retain both known allocations.
    for feature, expected_people in zip(features["features"], [25, 75], strict=True):
        summary = summarize_zone(feature["geometry"], cells).row(0, named=True)
        assert isclose(summary["people"], expected_people, abs_tol=1e-6)
        assert isclose(summary["area_m2"], expected_people * 10_000, abs_tol=0.01)

    # Overlapping zones describe their union, so drawing twice cannot double-count.
    repeated = {
        "type": "GeometryCollection",
        "geometries": [features["features"][0]["geometry"]] * 2,
    }
    assert isclose(summarize_zone(repeated, cells)["people"][0], 25, abs_tol=1e-6)

    points = pl.DataFrame(
        {
            "point_id": [1, 2, 3],
            "geometry": [
                "POINT (445100 4630500)",
                "POINT (445500 4630500)",
                "POINT (444000 4630500)",
            ],
        }
    ).with_columns(st.from_wkt("geometry").st.set_srid(LOCAL_CRS))
    assigned = points.st.sjoin(cells.select("cell_id", "geometry"), predicate="within")
    assert assigned.select("point_id", "cell_id").sort("point_id").rows() == [
        (1, "west"),
        (2, "east"),
    ]

    # EWKB retains its CRS through ordinary compressed Polars Parquet files.
    with TemporaryDirectory() as directory:
        path = Path(directory) / "sample.parquet"
        cells.write_parquet(path, compression="zstd")
        restored = pl.read_parquet(path)
        assert restored.equals(cells)
        assert restored.select(st.geom().st.srid()).to_series().to_list() == [LOCAL_CRS] * 2

    figure = sample_map(cells)
    assert figure.data[0].type == "choroplethmap"
    assert list(figure.data[0].z) == [25, 75]
    html = sample_scorecard(cells).as_raw_html()
    assert "Western quarter" in html and "Eastern three quarters" in html
    assert "Square miles" in html and "0.097" in html and "0.290" in html

    print("PASS: projection, area allocation, intersections, overlapping zones, point assignment,")
    print("      GeoJSON, compressed Parquet, Plotly/Polars, and Great Tables/Polars.")
    for package in [
        "shiny",
        "shinywidgets",
        "polars",
        "polars-st",
        "ipyleaflet",
        "plotly",
        "great-tables",
    ]:
        print(f"{package}: {version(package)}")


if __name__ == "__main__":
    main()
