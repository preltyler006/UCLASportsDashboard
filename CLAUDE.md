# UCLA Sports Dashboard

Streamlit dashboard of UCLA varsity football, men's basketball and women's basketball: records, schedules, results and opponent records, by academic-year season. Public repo meant for a resume, so keep code clean and the README current.

## Layout

- `scrapers/scrape_ucla.py`: pulls UCLA schedules, scores and opponent records from ESPN's public JSON API (`site.api.espn.com` for schedules, `sports.core.api.espn.com` for records) and writes `data/ucla_games.csv`. Standard library only, thread pool for parallel requests. Pass academic start years to pick seasons: `python scrapers/scrape_ucla.py 2023 2024 2025 2026`.
- `scrapers/scrape_logos.py`: writes `data/teams.csv` (`team_id, name, abbreviation, logo_file`) and `assets/logos/<team_id>.png`. Covers all D1 football (FBS + FCS) and basketball teams, plus every opponent in `data/ucla_games.csv`. `--refresh` re-downloads.
- `app.py`: the Streamlit page, kept in the repo root as the entry point (with `theme.py` beside it for the import). Scrapers live in `scrapers/` and resolve paths from the repo root, data in `data/`. Season pills in a top nav (no sidebar), record cards with sport icons, one tab per sport.
- `theme.py`: all CSS and HTML helpers (`brand`, `hero`, `record_card`, `game_row`, `team_logo`, `record_color`). Styling changes go here, not in `app.py`.
- `.streamlit/config.toml`: light theme in brand colors, telemetry off.
- `assets/`: UCLA script logo, self-hosted Inter and Barlow Condensed fonts (licenses alongside), team logos.
- `docs/`: gitignored personal notes. `handoff.md` is the most recent and detailed context (it corrects `project_status.md`, the older history). `context.txt` is the feature wishlist.

## Data

`data/ucla_games.csv` columns: `sport` (`football` / `mbb` / `wbb`), `season`, `date` (UTC ISO, the app converts to America/Los_Angeles), `type` (`Regular` / `Postseason`), `opponent`, `opponent_id` (ESPN team id, one id per school across sports), `site` (`Home` / `Away` / `Neutral`), `ucla_score`, `opp_score`, `result` (`W` / `L` / `T`, blank if not played yet), `opp_record`.

Seasons are academic years: fall football and the following winter basketball share one label, for example `2026-27`.

The CSVs are public sports data and are committed on purpose, so the repo shows working data without anyone running the scrapers.

## Working rules

- Do not commit or push unless asked in the current session. When work is done, list the files to `git add`.
- Clean and uncluttered beats feature-dense. New features must fit the existing visual system, not add default-styled Streamlit widgets.
- Don't pull more UCLA marks or athletics photos from uclabruins.com. The hero stays plain CSS. Never typeset "UCLA" in bold italic as a stand-in logo (brand rules forbid imitating the marks).
- Keep work lean: one stream at a time, and ask before spawning parallel agents.
- After any visual change, run a headless smoke test with `streamlit.testing.v1.AppTest`, then take Playwright screenshots at 1280px and 420px wide. The phone layout matters.

## Conventions

- Run the scrapers from a home network (laptop or Raspberry Pi). ESPN and uclabruins.com block many cloud and sandbox IPs (403).
- Scrapers use only the standard library. The app's dependencies are just `streamlit` and `pandas`; ask before adding more.
- Brand colors (brand.ucla.edu): Blue `#2774AE`, Gold `#FFD100`, Darkest Blue `#003B5C`, Darker Blue `#005587`, Lighter Blue `#8BB8E8`, Lightest Blue `#DAEBFE`. Layouts stay bright, led by blue with gold accents. Constants live in `theme.py`.
- Fonts: Inter (400/600/700/800) for body and UI, Barlow Condensed (600/700) for headlines and numbers. Both are bundled in `assets/fonts/` and embedded as base64 `@font-face` by `font_faces()`; nothing loads from Google. A blanket rule applies Inter to `.stApp *` but excludes Material icon elements. Check that rule first if icons go missing.
- `theme.py` builds its CSS as one big f-string, so literal braces must be doubled (`{{ }}`).
- The season picker is `st.pills` inside `st.container(key="nav")`, styled as a uclabruins.com-style blue nav bar through `.st-key-nav ...` selectors. Many selectors target Streamlit internals (`data-testid`, `data-variant="pills"`, `data-selected`, `.st-key-*`). If the layout breaks after a Streamlit upgrade, check those first. Tabs are react-aria now: style `[data-testid="stTab"]` inside `[role="tablist"]` (the old `[data-baseweb="tab"]` selectors match nothing). Streamlit sets font size on the `<p>` inside buttons and tabs, so size rules must target that `p`.
- Each sport tab shows the next unplayed game as a featured card, then results newest first; the remaining upcoming games go in a compact sticky column on the right (below the results on phones).
- After CSS edits, restart `streamlit run`: the server can keep a stale `theme` module and serve old CSS or crash on a changed helper signature.
- Visual language: light background, hairline borders, flat surfaces. Game rows have a side strip (Home blue, Away gold, Neutral navy). Results are a filled blue W, an outlined L (the brand guide reserves red for errors), a sky-blue T, or "Upcoming". Hover transitions are color-only, about 0.2s (the nav uses 0.4s).
- Logo lookup checks `assets/ucla_script_gold.(svg|png)`, then `ucla_script_white`, then `ucla_script`. The current PNG is only 288px wide; a larger PNG or SVG with the same name replaces it automatically.
- Logos come from ESPN at 96x96 through `a.espncdn.com/combiner/i?img=/i/teamlogos/ncaa/500/{id}.png&w=96&h=96`, falling back to the full 500px file. Some small non-D1 schools have no ESPN logo, and their rows show the name only.
- Opponent record cells are tinted red (.000) to yellow (.500) to green (1.000); `STRONGER_IS_GREEN` in `theme.py` flips it. Open question: this brings red back in despite the brand guide, so a blue-to-gold scale may be preferable.
- Keep the footer disclaimer: unofficial fan project, not affiliated with or endorsed by UCLA or UCLA Athletics.
- macOS filesystem is case-insensitive: never create branches or files that differ only by case (a `main`/`Main` branch clash happened before).

## Run

```bash
source .venv/bin/activate
pip install -r requirements.txt
python scrapers/scrape_ucla.py
python scrapers/scrape_logos.py
streamlit run app.py
```

## Roadmap (not started; ideas, not commitments)

- Live scores and betting odds
- Win forecasts (for example Elo or a logistic model on rating difference plus home/away/neutral). Format any math in LaTeX and explain every step.
- News feed for big results and championships, linking out to articles. Store only headline, source, date and link, never article bodies. Look for Sidearm RSS feeds before scraping HTML.
- More sports: hockey, lacrosse, other non-D1 and top club sports (start with hockey, then lacrosse; check whether ACHA and MCLA publish cleaner data. UCLA Club Sports has text schedules at `/services/schedule_txt.ashx?schedule=<id>`, but the data is inconsistent across ~40-60 clubs). Past three sports, replace the single CSV and the hardcoded `SPORT_NAMES` with a `data/` folder or SQLite plus a sports config.
- Raspberry Pi cron job to rescrape daily and push `data/ucla_games.csv`
