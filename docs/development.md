# Development guide

This guide covers the files and commands needed to work on the app. See
[PLAN.md](../PLAN.md) for remaining work and review notes.

## Run the Python app

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run
these commands from the project folder:

```powershell
uv sync --locked
uv run shiny run --reload app.py
```

Open the local address printed by Shiny. The project uses Python 3.12. In
Positron, choose `.venv` as the Python environment. The sample app needs no keys.

## Sample data

`sample_cells()` in `plow/sample.py` creates two invented areas. Together, they
cover 1,000,000 square meters and contain 100 people, spread evenly by area.
The western quarter contains 25 people; the eastern part contains 75.

Draw a polygon or rectangle, move its corners, or use the sample selector. The
summary counts only the part inside the sample areas. Overlapping drawings are
combined so people are counted once. The Plotly tab shows the same two areas.
The Great Tables output lists their values as text.

The interface shows square miles. Calculations use EPSG:26916, a local coordinate
system with distances in meters. One square mile is 2,589,988.110336 square meters.

## Files to edit

| File | Purpose |
| --- | --- |
| `app.py` | Assemble the page, load shared sample data, and start Shiny |
| `plow/explorer.py` | Draw and select areas with ipyleaflet and Geoman |
| `plow/story.py` | Build Plotly figures |
| `plow/spatial.py` | Convert map coordinates and calculate area and population |
| `plow/tables.py` | Build Great Tables scorecards |
| `plow/sample.py` | Create the invented sample data |
| `www/css/tokens.css` | Set shared colors and spacing |
| `www/css/base.css` | Style text, page width, and keyboard focus |
| `www/css/explorer.css` | Style the map, controls, and phone layout |
| `scripts/check_foundation.py` | Check the packages together on known examples |

`cells` is a Polars `DataFrame`. Each row has `cell_id`, `name`, `people`,
`geometry`, and `area_m2`. Polars ST stores `geometry` as binary data that includes
its coordinate-system code.

`map_features(cells)` returns a GeoJSON `FeatureCollection` for either map.
`summarize_zone(geometry, cells)` returns a one-row Polars table with `people`
and `area_m2`. These sample functions will be adapted as real data is added.

## Run the checks

```powershell
uv run python -m scripts.check_foundation
uv run ruff check app.py plow scripts
uv run ruff format --check app.py plow scripts
```

The first command checks coordinate conversion, known areas and population
counts, point assignment, GeoJSON, compressed Parquet, and Polars input to
Plotly and Great Tables. It needs no network access.

Browser and screen-reader checks are separate. A passing calculation check does
not establish that a map is readable or a control works with a keyboard.

## Change dependencies

`pyproject.toml` lists the packages we use. `uv.lock` records the exact versions
installed together. Polars stays on version 1.x while we use Polars ST 0.11.
There is no direct pandas or GeoPandas dependency.

After changing `pyproject.toml`, run `uv sync`. Then regenerate the file used by
Posit Connect Cloud:

```powershell
uv export --locked --no-dev --no-hashes --no-emit-project --output-file requirements.txt
```

`requirements.txt` is generated. Change dependencies in `pyproject.toml`, rather
than editing both lists by hand.

## Check Linux package support

```powershell
uv sync --locked --no-dev --python-platform x86_64-unknown-linux-gnu --dry-run
```

This checks whether the packages are available for Linux. It does not change
the Windows environment or prove that the app runs on Linux.

## Data access

Future refresh scripts will read `CENSUS_API_KEY` and optionally
`SOCRATA_APP_TOKEN` from environment variables. `.env.example` lists the names
without real values. Local `.env` files are ignored by Git and are not loaded
automatically by the app.

The published app will read prepared data files. Its visitors will need no keys.

## Run the original R app

The original app remains in `app/`, with preparation scripts in `R/`. Its files
are still in `data/`, `app/data/`, and `data-raw/`.

With the original R packages installed, run this in R:

```r
shiny::runApp("app")
```

The Python rewrite started from Git revision `62b2714`.
