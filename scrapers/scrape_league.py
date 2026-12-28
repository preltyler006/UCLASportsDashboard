"""
Scrape every completed Division I game (football FBS + FCS, men's and women's basketball) from ESPN's
public scoreboard, one request per date, so the forecast can rate every team the way it rates UCLA.

Usage:
    python scrapers/scrape_league.py                 # academic years starting 2022 through this year
    python scrapers/scrape_league.py 2025 2026       # refetch just these academic years, keep the rest

Writes data/league_games.csv (one row per game: sport, season, event_id, date, home_id, away_id, neutral,
home_score, away_score) and data/d1_teams.csv (sport, team_id: current Division I members, which start
the ratings at average while everyone else starts lower). Standard library only. Run it from a home
network; ESPN blocks many cloud IPs.
"""
import csv
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPORTS = {
    # key: (ESPN sport, league, scoreboard groups, first and last (month, day) of a season)
    "football": ("football", "college-football", (80, 81), (8, 20), (1, 25)),
    "mbb": ("basketball", "mens-college-basketball", (50,), (11, 1), (4, 15)),
    "wbb": ("basketball", "womens-college-basketball", (50,), (11, 1), (4, 15)),
}
BOARD = "https://site.api.espn.com/apis/site/v2/sports/{s}/{l}/scoreboard?dates={d}&groups={g}&limit=500"
TEAMS = "https://site.api.espn.com/apis/site/v2/sports/{s}/{l}/teams?groups={g}&limit=1000"


def get_json(url, tries=3):
    """GET and parse JSON, retrying twice (after 2 s, then 4 s) since ESPN's gateway times out now and then."""
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ucla-sports-mvp/0.1"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 ** (attempt + 1))


def season_dates(key, acad_start):
    """Every date of one sport's season: football from late August, basketball from November."""
    (m0, d0), (m1, d1) = SPORTS[key][3], SPORTS[key][4]
    day, last = date(acad_start, m0, d0), date(acad_start + 1, m1, d1)
    while day <= last:
        yield day
        day += timedelta(days=1)


def games_on(key, acad_start, day):
    """Completed games on one date, as CSV rows. Empty on a network error (reported, not fatal)."""
    s, l, groups = SPORTS[key][:3]
    rows = []
    for g in groups:
        try:
            j = get_json(BOARD.format(s=s, l=l, d=day.strftime("%Y%m%d"), g=g))
        except Exception as e:
            print(f"warn: {key} {day} group {g}: {e}", file=sys.stderr)
            continue
        for ev in j.get("events", []):
            if not ev.get("competitions"):  # a few placeholder events carry no game
                continue
            comp = ev["competitions"][0]
            if not comp.get("status", {}).get("type", {}).get("completed", False):
                continue
            home = next((c for c in comp["competitors"] if c.get("homeAway") == "home"), None)
            away = next((c for c in comp["competitors"] if c.get("homeAway") == "away"), None)
            if not home or not away or home.get("score") in (None, "") or away.get("score") in (None, ""):
                continue
            rows.append({"sport": key, "season": f"{acad_start}-{str(acad_start + 1)[2:]}", "event_id": ev["id"],
                         "date": ev["date"], "home_id": home["id"], "away_id": away["id"],
                         "neutral": int(bool(comp.get("neutralSite"))),
                         "home_score": home["score"], "away_score": away["score"]})
    return rows


def d1_teams():
    """(sport, team_id) for every current Division I team, from ESPN's team lists."""
    out = set()
    for key, (s, l, groups, *_) in SPORTS.items():
        for g in groups:
            j = get_json(TEAMS.format(s=s, l=l, g=g))
            for sp in j.get("sports", []):
                for lg in sp.get("leagues", []):
                    for item in lg.get("teams", []):
                        out.add((key, str(item.get("team", item)["id"])))
    return sorted(out)


def keep_other_seasons(path, years):
    """Saved rows from seasons not being refetched, so scraping one season doesn't drop the others."""
    if not path.exists():
        return []
    refetched = {f"{y}-{str(y + 1)[2:]}" for y in years}
    with path.open(newline="") as f:
        return [r for r in csv.DictReader(f) if r["season"] not in refetched]


def main():
    this_year = date.today().year
    years = [int(a) for a in sys.argv[1:]] or list(range(2022, this_year + 1))
    jobs = [(k, y, d) for k in SPORTS for y in years for d in season_dates(k, y) if d <= date.today()]
    print(f"fetching {len(jobs)} sport-dates")
    with ThreadPoolExecutor(max_workers=8) as ex:
        rows = [r for chunk in ex.map(lambda a: games_on(*a), jobs) for r in chunk]
    out = ROOT / "data" / "league_games.csv"
    rows = keep_other_seasons(out, years) + rows
    # FBS and FCS scoreboards both list FBS-FCS games, so keep each event once
    seen, clean = set(), []
    for r in sorted(rows, key=lambda r: (r["date"], r["event_id"])):
        if r["event_id"] not in seen:
            seen.add(r["event_id"])
            clean.append(r)
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(clean[0]))
        w.writeheader()
        w.writerows(clean)
    with (ROOT / "data" / "d1_teams.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sport", "team_id"])
        w.writerows(d1_teams())
    print(f"wrote {len(clean)} games to {out}")


if __name__ == "__main__":
    main()
