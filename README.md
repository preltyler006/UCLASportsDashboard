# UCLA Sports Dashboard (MVP)

[![tests](https://github.com/preltyler006/UCLASportsDashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/preltyler006/UCLASportsDashboard/actions/workflows/tests.yml)

Records, schedules and opponent records for UCLA varsity football, men's basketball and women's basketball, viewable by academic-year season (e.g. 2026-27 = fall 2026 football + 2026-27 basketball).

## Run it

```bash
pip install -r requirements.txt
python scrapers/scrape_ucla.py     # writes data/ucla_games.csv (last 4 academic years)
python scrapers/scrape_logos.py    # writes data/teams.csv and assets/logos/<team_id>.png
python scrapers/scrape_news.py     # writes data/news.csv (latest headlines)
python scrapers/scrape_boxscores.py  # writes data/boxscores.json (new games only)
python scrapers/scrape_league.py   # writes data/league_games.csv and data/d1_teams.csv (for the forecast)
streamlit run app.py
```

Pass academic start years to scrape specific seasons: `python scrapers/scrape_ucla.py 2023 2024 2025 2026`.

Run the scrapers from a home network (laptop or Raspberry Pi); some cloud hosts are blocked by the data sources.

`tools/daily_refresh.sh` runs every scraper (the league one for the current season only), runs the tests and pushes the data to `main` when it changed. `tools/com.uclasportsdashboard.refresh.plist` schedules it daily on macOS; the script's header has the crontab line for Linux.

Run the tests (offline: the scraper tests use canned ESPN JSON, and the page test runs Streamlit's `AppTest` on the committed data for every season):

```bash
pip install -r requirements-dev.txt
pytest
```

GitHub Actions runs the same suite on every push (`.github/workflows/tests.yml`).

## Layout

```
app.py              Streamlit page: season nav, season panels, game lists
theme.py            all CSS, fonts, icons and HTML helpers for the page
forecast.py         our own Elo win forecast (method and results in FORECAST.md)
field_graphic.py    top-down football field SVG; finds photo-built fields by team id
tools/
  field_from_photo.py  offline generator: field SVG from a stadium aerial photo (needs OpenCV)
  teams.json        example batch file for field_from_photo.py
  requirements.txt  OpenCV and numpy, for the generator only
tests/              pytest suite (forecast, scrapers, HTML helpers, AppTest smoke test)
scrapers/
  scrape_ucla.py    UCLA schedules, scores and opponent records from ESPN
  scrape_logos.py   team reference table and opponent logos from ESPN
  scrape_news.py    latest headlines per sport from the uclabruins.com RSS feeds
  scrape_boxscores.py  line score, team stats and leaders for each played game, from ESPN
  scrape_league.py  every Division I game since 2022-23, from ESPN's scoreboard, for the forecast
data/
  ucla_games.csv    one row per game (committed snapshot)
  last_updated.txt  when scrape_ucla.py last ran (shown as "Updated" on the page)
  teams.csv         team_id, name, abbreviation, logo_file, location, color, alt_color
  news.csv          sport, published, title, link (headlines only)
  boxscores.json    compact box score per played game, keyed by ESPN event id
  league_games.csv  every Division I game: date, home and away team ids, neutral site, score
  d1_teams.csv      sport, team_id of current Division I teams
assets/
  fonts/            Inter and Barlow Condensed (OFL, licenses alongside)
  logos/            one 96x96 PNG per team, named by ESPN team id (conf_<id>.png for conference logos)
```

## How it works

- `scrapers/scrape_ucla.py` pulls UCLA's schedule (regular + postseason) from ESPN's public JSON API, then each opponent's overall record for that season and ESPN's pregame win probability for UCLA in every game (its FPI and BPI matchup predictor, which ESPN keeps serving after the game). Standard library only.
- `scrapers/scrape_news.py` reads the per-sport RSS feeds on uclabruins.com and keeps the latest eight articles per sport. It stores only the headline, date and link, and the page links out to the full story.
- `scrapers/scrape_logos.py` builds `data/teams.csv`, a reference table of every Division I team (football and basketball) plus every opponent in `data/ucla_games.csv`. Each logo is stored once as `assets/logos/<team_id>.png`, and game rows find it by `opponent_id`.
- `app.py` renders the page with HTML and CSS from `theme.py`, in UCLA's brand colors with self-hosted fonts. Each sport tab opens with a season panel (record, streak, points per game, points allowed, average margin, home, away and neutral records, and a bar chart of the margin in every game), then the next game with its win probability, then results newest first. Clicking a result opens its box score in place (score by period, team leaders and team stats), with a link to the full box score on ESPN. A side column lists later games and, for the current season, the latest headlines. The top strip shows each sport's latest result and next game, and the calendar icon downloads every upcoming game as an `.ics` file. The opponent record cell is tinted from red (0.000) through yellow (.500) to green (1.000) by winning percentage; set `STRONGER_IS_GREEN = False` in `theme.py` to flip it.
- `forecast.py` is our own win forecast, set beside ESPN's. Every Division I team gets an Elo rating per sport, updated after every game in `data/league_games.csv` by an amount that grows with the log of the margin, so opponents are rated by whom they beat rather than by their records. Four parameters per sport are fit by maximum likelihood over a grid on about 48,000 games. The next-game card shows both numbers, each box score shows both pregame chances, and a "Forecast check" card scores both on the season's games. [FORECAST.md](FORECAST.md) derives the model step by step and reports how it compares with ESPN.

## Field graphics

Football box scores open with a field. For an away game it is the host's: a photo-built field from `assets/fields/<team_id>.svg` when one exists, with the photo's credit small in its corner, otherwise a field drawn in the host's ESPN colors with the school name in the end zones and its logo at midfield. Home games show a small CSS field with UCLA's logo, and neutral sites a plain one. `field_graphic.py` (standard library only) draws the fields with NCAA markings and looks photo-built ones up by ESPN team id, the same way logos are found. The colors and school names come from `data/teams.csv`.

`tools/field_from_photo.py` is the optional offline generator for those files. It searches Wikimedia Commons for an aerial photo of the stadium (or takes one with `--photo`), finds the field with OpenCV, traces the real end zone lettering into vector paths, samples the turf and end zone colors and places the ESPN logo at midfield. It writes `<team_id>.svg`, `<team_id>.json` (colors plus the photo's author and license, which the page shows as the credit) and `<team_id>_debug.jpg` to `assets/fields/`. Its extra dependency, OpenCV, is in `tools/requirements.txt`, apart from the app's:

```bash
pip install -r tools/requirements.txt
python tools/field_from_photo.py --team "Michigan" --stadium "Michigan Stadium" --espn-id 130
python tools/field_from_photo.py --team "Michigan" --photo path/to/aerial.jpg --espn-id 130
python tools/field_from_photo.py --batch tools/teams.json
```

Only commit fields built from openly licensed photos (Commons results are), and not the `_debug.jpg` files. It never builds a UCLA field, since tracing UCLA's end zone lettering would imitate UCLA marks.

It only works with near top-down photos and skips angled ones, so many stadiums need an aerial passed with `--photo`.

Unofficial fan project. Not affiliated with, endorsed by, or sponsored by UCLA or UCLA Athletics. Data comes from ESPN's public API.

## Next steps

- Cron job on a Raspberry Pi to rescrape daily and push `data/ucla_games.csv`
- Club sports via the UCLA Club Sports text schedules (`/services/schedule_txt.ashx?schedule=<id>`)
