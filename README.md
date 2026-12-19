# UCLA Sports Dashboard (MVP)

Records, schedules and opponent records for UCLA varsity football, men's basketball and women's basketball, viewable by academic-year season (e.g. 2026-27 = fall 2026 football + 2026-27 basketball).

## Run it

```bash
pip install -r requirements.txt
python scrapers/scrape_ucla.py     # writes data/ucla_games.csv (last 4 academic years)
python scrapers/scrape_logos.py    # writes data/teams.csv and assets/logos/<team_id>.png
python scrapers/scrape_news.py     # writes data/news.csv (latest headlines)
python scrapers/scrape_boxscores.py  # writes data/boxscores.json (new games only)
streamlit run app.py
```

Pass academic start years to scrape specific seasons: `python scrapers/scrape_ucla.py 2023 2024 2025 2026`.

Run the scrapers from a home network (laptop or Raspberry Pi); some cloud hosts are blocked by the data sources.

## Layout

```
app.py              Streamlit page: season nav, season panels, game lists
theme.py            all CSS, fonts, icons and HTML helpers for the page
field_graphic.py    top-down football field SVG (not used by the app yet)
tools/
  field_from_photo.py  offline generator: field SVG from a stadium aerial photo (needs OpenCV)
  teams.json        example batch file for field_from_photo.py
scrapers/
  scrape_ucla.py    UCLA schedules, scores and opponent records from ESPN
  scrape_logos.py   team reference table and opponent logos from ESPN
  scrape_news.py    latest headlines per sport from the uclabruins.com RSS feeds
  scrape_boxscores.py  line score, team stats and leaders for each played game, from ESPN
data/
  ucla_games.csv    one row per game (committed snapshot)
  last_updated.txt  when scrape_ucla.py last ran (shown as "Updated" on the page)
  teams.csv         team_id, name, abbreviation, logo_file
  news.csv          sport, published, title, link (headlines only)
  boxscores.json    compact box score per played game, keyed by ESPN event id
assets/
  fonts/            Inter and Barlow Condensed (OFL, licenses alongside)
  logos/            one 96x96 PNG per team, named by ESPN team id (conf_<id>.png for conference logos)
```

## How it works

- `scrapers/scrape_ucla.py` pulls UCLA's schedule (regular + postseason) from ESPN's public JSON API, then each opponent's overall record for that season and, for games not yet played, ESPN's pregame win probability for UCLA (its FPI and BPI matchup predictor). Standard library only.
- `scrapers/scrape_news.py` reads the per-sport RSS feeds on uclabruins.com and keeps the latest eight articles per sport. It stores only the headline, date and link, and the page links out to the full story.
- `scrapers/scrape_logos.py` builds `data/teams.csv`, a reference table of every Division I team (football and basketball) plus every opponent in `data/ucla_games.csv`. Each logo is stored once as `assets/logos/<team_id>.png`, and game rows find it by `opponent_id`.
- `app.py` renders the page with HTML and CSS from `theme.py`, in UCLA's brand colors with self-hosted fonts. Each sport tab opens with a season panel (record, streak, points per game, points allowed, average margin, home, away and neutral records, and a bar chart of the margin in every game), then the next game with its win probability, then results newest first. Clicking a result opens its box score in place (score by period, team leaders and team stats), with a link to the full box score on ESPN. A side column lists later games and, for the current season, the latest headlines. The top strip shows each sport's latest result and next game, and the calendar icon downloads every upcoming game as an `.ics` file. The opponent record cell is tinted from red (0.000) through yellow (.500) to green (1.000) by winning percentage; set `STRONGER_IS_GREEN = False` in `theme.py` to flip it.

## Field graphics (optional, not wired in yet)

`field_graphic.py` draws a top-down football field as an inline SVG with NCAA markings (standard library only). `load_field(team)` returns `assets/fields/<slug>.svg` if one exists, otherwise a plain field in the colors you pass. The app doesn't use it yet; box scores still show the small CSS field from `theme.py`.

`tools/field_from_photo.py` is an offline generator for those SVGs. It searches Wikimedia Commons for an aerial photo of the stadium (or takes one with `--photo`), finds the field with OpenCV, traces the real end zone lettering into vector paths, samples the turf and end zone colors and places the ESPN logo at midfield. It writes `<slug>.svg`, `<slug>.json` (colors plus the photo's author and license, which Commons licenses require you to credit) and `<slug>_debug.jpg` to `assets/fields/`. It needs `opencv-python` and `numpy`, which are not in `requirements.txt`, so install them separately:

```bash
pip install opencv-python numpy
python tools/field_from_photo.py --team "Michigan" --stadium "Michigan Stadium" --espn-id 130
python tools/field_from_photo.py --team "Michigan" --photo path/to/aerial.jpg --espn-id 130
python tools/field_from_photo.py --batch tools/teams.json
```

It only works with near top-down photos and skips angled ones, so many stadiums need an aerial passed with `--photo`.

Unofficial fan project. Not affiliated with, endorsed by, or sponsored by UCLA or UCLA Athletics. Data comes from ESPN's public API.

## Next steps

- Cron job on a Raspberry Pi to rescrape daily and push `data/ucla_games.csv`
- Club sports via the UCLA Club Sports text schedules (`/services/schedule_txt.ashx?schedule=<id>`)
