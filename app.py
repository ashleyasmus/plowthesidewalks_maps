"""Run with: uv run shiny run --reload app.py."""

from pathlib import Path

from great_tables.shiny import output_gt, render_gt
from shiny import App, ui
from shinywidgets import output_widget, render_widget

from plow.explorer import sample_explorer
from plow.sample import sample_cells
from plow.story import sample_map
from plow.tables import sample_scorecard

ROOT = Path(__file__).parent
CELLS = sample_cells()

app_ui = ui.page_fluid(
    ui.include_css(ROOT / "www/css/tokens.css"),
    ui.include_css(ROOT / "www/css/base.css"),
    ui.include_css(ROOT / "www/css/explorer.css"),
    ui.tags.a("Skip to main content", href="#main", class_="skip-link"),
    ui.tags.main(
        ui.tags.header(
            ui.p("PLOW THE SIDEWALKS", class_="eyebrow"),
            ui.h1("Where should Chicago plow first?"),
            ui.p(
                "Explore the choices behind sidewalk-clearing priorities.",
                class_="intro",
            ),
            ui.p(
                "Demonstration data: these two invented areas test the maps and calculations. "
                "They are not census estimates or proposed pilot zones.",
                class_="demo-notice",
            ),
        ),
        ui.navset_tab(
            ui.nav_panel(
                "Drawing workspace",
                ui.layout_columns(
                    ui.card(
                        ui.card_header("Create a sample zone"),
                        ui.p(
                            "Choose the polygon tool at the left of the map. Click its corners, "
                            "then click the first corner to finish. You can edit or remove it.",
                            id="drawing-help",
                        ),
                        output_widget("drawing_map", height="420px"),
                        class_="map-card",
                    ),
                    ui.card(
                        ui.card_header("Zone summary"),
                        ui.output_ui("zone_summary"),
                        ui.input_action_button("clear_zone", "Clear drawings"),
                        ui.input_select(
                            "sample_area",
                            "Or select a sample area without drawing",
                            {"west": "Western quarter", "east": "Eastern three quarters"},
                        ),
                        ui.input_action_button("use_area", "Use selected area"),
                        ui.p("The two sample areas together contain 100 people."),
                    ),
                    col_widths=[8, 4],
                ),
            ),
            ui.nav_panel(
                "Plotly preview",
                ui.card(
                    ui.card_header("The same sample in Plotly"),
                    ui.p("Purple shading shows 25 people in the west and 75 in the east."),
                    output_widget("story_map", height="450px"),
                ),
            ),
        ),
        output_gt("sample_table"),
        id="main",
        tabindex="-1",
    ),
    title="Plow the Sidewalks",
    lang="en",
)


def server(input, output, session):
    sample_explorer(input, output, session, CELLS)

    @render_widget
    def story_map():
        return sample_map(CELLS)

    @render_gt
    def sample_table():
        return sample_scorecard(CELLS)


app = App(app_ui, server, static_assets=ROOT / "www")
