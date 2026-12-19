# UCLA Sports Dashboard (MVP)

Records, schedules and opponent records for UCLA varsity football, men's basketball and women's basketball, viewable by academic-year season (e.g. 2026-27 = fall 2026 football + 2026-27 basketball).

## Run it

```bash
pip install -r requirements.txt
python scrapers/scrape_ucla.py     # writes data/ucla_games.csv (last 4 academic years)
python scrapers/scrape_logos.py    # writes data/teams.csv and assets/logos/<team_id>.png
streamlit run app.py
```

Pass academic start years to scrape specific seasons: `python scrapers/scrape_ucla.py 2023 2024 2025 2026`.

Run the scrapers from a home network (laptop or Raspberry Pi); some cloud hosts are blocked by the data sources.

## Layout

```
app.py              Streamlit page: season nav, record cards, game lists
theme.py            all CSS, fonts, icons and HTML helpers for the page
scrapers/
  scrape_ucla.py    UCLA schedules, scores and opponent records from ESPN
  scrape_logos.py   team reference table and opponent logos from ESPN
data/
  ucla_games.csv    one row per game (committed snapshot)
  last_updated.txt  when scrape_ucla.py last ran (shown as "Updated" on the page)
  teams.csv         team_id, name, abbreviation, logo_file
assets/
  fonts/            Inter and Barlow Condensed (OFL, licenses alongside)
  logos/            one 96x96 PNG per team, named by ESPN team id
```

## How it works

- `scrapers/scrape_ucla.py` pulls UCLA's schedule (regular + postseason) from ESPN's public JSON API, then each opponent's overall record for that season. Standard library only.
- `scrapers/scrape_logos.py` builds `data/teams.csv`, a reference table of every Division I team (football and basketball) plus every opponent in `data/ucla_games.csv`. Each logo is stored once as `assets/logos/<team_id>.png`, and game rows find it by `opponent_id`.
- `app.py` renders the page with HTML and CSS from `theme.py`, in UCLA's brand colors with self-hosted fonts. Games are listed newest first. The top strip shows each sport's latest result and next game, and the calendar icon downloads every upcoming game as an `.ics` file. The opponent record cell is tinted from red (0.000) through yellow (.500) to green (1.000) by winning percentage; set `STRONGER_IS_GREEN = False` in `theme.py` to flip it.

Unofficial fan project. Not affiliated with, endorsed by, or sponsored by UCLA or UCLA Athletics. Data comes from ESPN's public API.

## Next steps

- Cron job on a Raspberry Pi to rescrape daily and push `data/ucla_games.csv`
- Club sports via the UCLA Club Sports text schedules (`/services/schedule_txt.ashx?schedule=<id>`)
