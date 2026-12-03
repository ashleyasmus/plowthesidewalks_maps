"""Small, readable scorecards built directly from Polars data."""

import polars as pl
from great_tables import GT

from plow.spatial import SQUARE_METERS_PER_SQUARE_MILE


def sample_scorecard(cells: pl.DataFrame) -> GT:
    """Display the sample numbers alongside the maps as a text alternative."""
    return (
        GT(
            cells.select(
                "name", "people", (pl.col("area_m2") / SQUARE_METERS_PER_SQUARE_MILE).alias("area")
            )
        )
        .tab_header(title="Sample areas", subtitle="Illustrative values, not census estimates")
        .cols_label(name="Area", people="People", area="Square miles")
        .fmt_number(columns="people", decimals=0)
        .fmt_number(columns="area", decimals=3)
    )
