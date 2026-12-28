"""Headless smoke test of the whole page with Streamlit's AppTest, on the committed data, for every season."""
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
SEASONS = sorted(pd.read_csv(ROOT / "data" / "ucla_games.csv", dtype=str)["season"].unique(), reverse=True)


@pytest.fixture(scope="module")
def app():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)
    at.run()
    return at


def page(at):
    return " ".join(m.value for m in at.markdown)


@pytest.mark.parametrize("season", SEASONS)
def test_every_season_renders_without_errors(app, season):
    app.selectbox(key="season").set_value(season).run()
    assert not app.exception
    html = page(app)
    assert html.count("Forecast check") == 3          # one card per sport tab
    assert 'name="box"' in html                        # expandable box scores


def test_the_current_season_shows_both_forecasts_on_the_next_game(app):
    app.selectbox(key="season").set_value(SEASONS[0]).run()
    html = page(app)
    assert html.count('class="wp ours"') >= 1 and "ESPN" in html


def test_the_footer_disclaimer_stays(app):
    assert "Not affiliated with, endorsed by, or sponsored by UCLA" in page(app)
