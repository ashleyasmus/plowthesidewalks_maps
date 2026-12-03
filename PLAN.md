# Python version: implementation plan

This file records implementation decisions and work status for developers and
coding agents. [VISION.md](VISION.md) explains the purpose of the project.
[The development guide](docs/development.md) covers commands and files.

## Working agreement

- Work on the `python-version` branch. The starting R revision is `62b2714`.
- Keep the original R app and data available for comparison during the rewrite.
- Finish a runnable piece of work, check it, and pause for the author's review.
- Apply review feedback and rerun the affected checks before committing that stage.
- Ask about choices that affect the analysis or experience. Make routine code
  decisions without adding extra approval steps.
- Keep the code specific to this project. Do not use ponytail.

## Agreed choices

| Part | Choice |
| --- | --- |
| App | Shiny for Python Core |
| Data tables and scoring | Polars |
| Spatial calculations | Polars ST; check required operations before use |
| Story maps and charts | Plotly |
| Drawing and map exploration | ipyleaflet with Geoman |
| Scorecards | Great Tables |
| Styling | Small, scoped CSS files; little JavaScript |
| Prepared files | Compressed Parquet with geometry and coordinate-system information |
| Hosting | Posit Connect Cloud |
| Updates | Manual scripts that produce a dated set of prepared files |
| Downloads | Results as CSV; zone boundaries as GeoJSON |
| Language and units | American English; square miles on screen; meters for calculations |

Use equal weights to start, plus disability and density presets. Use people
below 200% of the poverty threshold instead of the old household-income cutoff.
Measure current scheduled transit service; show observed rail and bus-route
ridership separately. Visitors need no API keys.

## Work stages

### 1. Python setup — built; awaiting author review

The branch, `app.py`, Python environment, and sample maps are in place. The
app uses two invented areas to check the tools before loading real data.

Completed checks:

- The sample areas contain 25 and 75 people. Polars ST recovers those counts
  after converting map coordinates back to the local coordinate system.
- Intersections, point assignment, GeoJSON output, and compressed Parquet work.
- Plotly and Great Tables accept the Polars data.
- Chromium checks passed for polygon drawing, moving a corner, deletion,
  clearing drawings, and the keyboard-operated sample selector.
- Both maps and the table were inspected at desktop width and at 390 pixels.
- Ruff checks and formatting passed.
- Linux package resolution passed in a dry run. Execution on Linux is untested.

The first basemap choice, CARTO, served tiles asking for an API key. Both maps
now use OpenStreetMap. Styling can be revisited during visual design.

NVDA and real-device touch checks are still pending. Browser checks were run
as local development checks; no browser-test framework was added to the repo.

Proposed commit: `Set up Python Shiny app and verify spatial and widget support`

### 2. Refresh the inputs

Add scripts for ACS 2020–2024, 311, transit, and city boundaries. Use a five-year
311 window ending at the latest complete month. Save source dates, URLs, record
counts, and exclusions in `data/sources.json`.

Check each measure's meaning and population before calculating scores. Request
Census credentials when needed. A Socrata app token is optional.

Review: source dates, definitions, counts, and gaps.

Commit: `Add reproducible acquisition of refreshed Chicago data`

### 3. Correct the calculations

Build roughly half-square-mile cells across Chicago, keeping clipped edge
cells. Allocate population using the actual overlap with each source tract.
Keep fractional counts until display. Calculate area from the final geometry.

Fix the defects found in the R review: inflated population totals, vacant
reports dropped by a snow-first join, unclear disability denominators, and
undefined scores when all weights are zero. The old income measure also omitted
households below $10,000; replace it with the agreed poverty measure.

Use consistent percentiles and rank scores before rounding them. Filters should
not change the citywide comparison group. Calculate drawn-zone estimates from
source tracts and points. Check how results change with different weights.

Add small tests for scoring, spatial allocation, and data preparation. Check
population totals against the area covered by the grid.

Review: corrected totals, hand-checkable examples, and interpretation.

Commit: `Correct spatial allocation and implement tested priority scoring`

### 4. Build the explorer

Add weights, presets, filters, optional layers, and zone summaries. Connect
Geoman drawing to Great Tables scorecards and downloads. Provide an accessible
cell-selection alternative to drawing. Update map colors without rebuilding
all the shapes.

Review: drawing, editing, selection, labels, results, and downloads.

Commit: `Build interactive zone explorer and accessible results`

### 5. Build the story and design

Add the Plotly story maps and charts. Refine the purple palette, type, spacing,
and phone layouts. Use CSS sticky positioning and a small `IntersectionObserver`
script to respond to scrolling. Provide explicit navigation and a reduced-motion
view. Put the methods text in `docs/methods.md` and display it in the app.

Review: the story, map design, language, and desktop and phone layouts.

Commit: `Modernize the responsive story and visualization design`

### 6. Check accessibility and speed

Check the main tasks with a keyboard and NVDA. Scan representative views for
accessibility problems. Inspect contrast, reading order, zoom, touch drawing,
and announcements when results change.

Measure loading, map updates, and zone calculations. Load maps and optional
layers when needed. Use Shiny `ExtendedTask` only if a measured delay calls for
background work. Rerun affected calculation tests after fixes.

Review: measured results and specific limits; distinguish tested behavior from
work still needing a device or screen-reader check.

Commit: `Improve accessibility and address measured rendering bottlenecks`

### 7. Prepare the portfolio release

Finish the methods, setup guide, screenshots, and a short account of the work.
Make the Python app the main version and remove obsolete files after comparison.
Keep the original in Git history. Prepare and check Posit Connect Cloud settings.

Review: the final branch, docs, files, and deployment. Settle pushing, publishing,
and merging at this review.

Commit: `Document and prepare the Python portfolio visualization for publication`

## Keep testing small

Use pytest for calculations and tiny examples with known answers. Plan three
test files: `test_scoring.py`, `test_spatial.py`, and `test_data_prep.py`.
Keep routine checks offline and free of API keys. Use Ruff for common mistakes
and formatting. Check the browser, screen reader, and phone layouts directly.

Avoid coverage targets, large saved outputs, mock servers, and extra test layers.
Check prepared data once. Handle empty selections, zero weights, and invalid
drawings with clear messages. Let unexpected programming errors show during
development instead of silently substituting values.
