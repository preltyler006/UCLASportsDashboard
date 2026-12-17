# UCLA Sports Dashboard (MVP)

Records, schedules and opponent records for UCLA varsity football, men's basketball and women's basketball, viewable by academic-year season (e.g. 2026-27 = fall 2026 football + 2026-27 basketball).

## Run it

```bash
pip install -r requirements.txt
python scrape_ucla.py          # writes ucla_games.csv (last 4 academic years)
streamlit run app.py
```

Pass academic start years to scrape specific seasons: `python scrape_ucla.py 2023 2024 2025 2026`.

## How it works

- `scrape_ucla.py` pulls UCLA's schedule (regular + postseason) from ESPN's public JSON API, then each opponent's overall record for that season. Standard library only.
- `app.py` is a Streamlit page: season picker, record per sport, and a game list with opponent records.

Run the scraper from a home network (laptop or Raspberry Pi); some cloud hosts are blocked by the data sources.

## Next steps

- Cron job on a Raspberry Pi to rescrape daily and push `ucla_games.csv`
- Club sports via the UCLA Club Sports text schedules (`/services/schedule_txt.ashx?schedule=<id>`)
