"""Invented data for the foundation review; not Chicago population estimates.

One million square meters contains 100 people, distributed uniformly. Its western
quarter contains 25 people and its eastern three quarters contain 75 people.
Coordinates are UTM zone 16N meters, placing the example in Chicago.
"""

import polars as pl
import polars_st as st

from plow.spatial import LOCAL_CRS

MAP_CENTER = (41.8245, -87.6563)


def sample_cells() -> pl.DataFrame:
    """Return two adjacent sample areas with known populations and areas."""
    return (
        pl.DataFrame(
            {
                "cell_id": ["west", "east"],
                "name": ["Western quarter", "Eastern three quarters"],
                "people": [25.0, 75.0],
                "geometry": [
                    "POLYGON ((445000 4630000, 445250 4630000, 445250 4631000, "
                    "445000 4631000, 445000 4630000))",
                    "POLYGON ((445250 4630000, 446000 4630000, 446000 4631000, "
                    "445250 4631000, 445250 4630000))",
                ],
            }
        )
        .with_columns(st.from_wkt("geometry").st.set_srid(LOCAL_CRS))
        .with_columns(st.area().alias("area_m2"))
    )
