"""
Save a compact box score for every played UCLA game in data/ucla_games.csv,
from ESPN's public game summary endpoint.

Usage:
    python scrapers/scrape_boxscores.py            # only games not saved yet
    python scrapers/scrape_boxscores.py --refresh  # fetch every played game again

Writes data/boxscores.json, keyed by ESPN event id:
    {"line":    {"ucla": [...], "opp": [...]},        # points by quarter / half / OT
     "stats":   [[label, ucla, opp], ...],             # a short list of team stats
     "leaders": [[category, ucla name, ucla line, opp name, opp line], ...],
     "home_group": ESPN conference id of the home team that season, e.g. "5" (Big Ten)}
Run scrapers/scrape_ucla.py first. Standard library only.
"""
import csv
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAMES, OUT = ROOT / "data" / "ucla_games.csv", ROOT / "data" / "boxscores.json"
UCLA_ID = "26"
LEAGUES = {"football": ("football", "college-football"),
           "mbb": ("basketball", "mens-college-basketball"),
           "wbb": ("basketball", "womens-college-basketball")}
SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/{s}/{l}/summary?event={e}"

# Team stats to keep, as (ESPN label, label shown on the page), in display order.
STATS = {
    "football": [("Total Yards", "Total yards"), ("Passing", "Passing yards"), ("Rushing", "Rushing yards"),
                 ("1st Downs", "First downs"), ("3rd down efficiency", "Third downs"),
                 ("Turnovers", "Turnovers"), ("Penalties", "Penalties"), ("Possession", "Possession")],
    "basketball": [("FG", "Field goals"), ("3PT", "Threes"), ("FT", "Free throws"), ("Rebounds", "Rebounds"),
                   ("Assists", "Assists"), ("Turnovers", "Turnovers"), ("Steals", "Steals"), ("Blocks", "Blocks")],
}
LEADERS = {"football": ["Passing Yards", "Rushing Yards", "Receiving Yards"],
           "basketball": ["Points", "Rebounds", "Assists"]}


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ucla-sports-mvp/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def box_score(sport, event_id):
    """Compact box score for one game, or None if ESPN has no box score for it."""
    kind, league = LEAGUES[sport]
    j = get_json(SUMMARY.format(s=kind, l=league, e=event_id))
    comp = j.get("header", {}).get("competitions", [{}])[0]
    side = {("ucla" if c.get("id") == UCLA_ID else "opp"): c for c in comp.get("competitors", [])}
    teams = {("ucla" if t["team"]["id"] == UCLA_ID else "opp"): t for t in j.get("boxscore", {}).get("teams", [])}
    if set(side) != {"ucla", "opp"} or set(teams) != {"ucla", "opp"}:
        return None

    line = {k: [p.get("displayValue", "") for p in c.get("linescores", [])] for k, c in side.items()}
    values = {k: {s.get("label"): s.get("displayValue", "") for s in t.get("statistics", [])} for k, t in teams.items()}
    stats = [[shown, values["ucla"][espn], values["opp"][espn]]
             for espn, shown in STATS[kind] if espn in values["ucla"] and espn in values["opp"]]

    by_team = {}
    for group in j.get("leaders", []):
        key = "ucla" if group.get("team", {}).get("id") == UCLA_ID else "opp"
        by_team[key] = {c.get("displayName"): (c.get("leaders") or [{}])[0] for c in group.get("leaders", [])}
    leaders = []
    for cat in LEADERS[kind]:
        u, o = by_team.get("ucla", {}).get(cat), by_team.get("opp", {}).get(cat)
        if u or o:
            name = lambda x: (x or {}).get("athlete", {}).get("shortName") or (x or {}).get("athlete", {}).get("displayName", "")
            leaders.append([cat, name(u), (u or {}).get("displayValue", ""), name(o), (o or {}).get("displayValue", "")])
    # the host's conference that season (ESPN group id, e.g. "5" for the Big Ten), for the field graphic
    home = next((c for c in side.values() if c.get("homeAway") == "home"), {})
    home_group = home.get("team", {}).get("groups", {}).get("id", "")
    return {"line": line, "stats": stats, "leaders": leaders, "home_group": home_group}


def main():
    refresh = "--refresh" in sys.argv
    saved = {} if refresh or not OUT.exists() else json.loads(OUT.read_text())
    games = [g for g in csv.DictReader(GAMES.open()) if g["result"] and g["event_id"]]
    todo = [g for g in games if g["event_id"] not in saved]

    def fetch(g):
        try:
            return g["event_id"], box_score(g["sport"], g["event_id"])
        except Exception as e:
            print(f"warn: {g['sport']} {g['event_id']} {g['opponent']}: {e}", file=sys.stderr)
            return g["event_id"], None

    with ThreadPoolExecutor(max_workers=8) as ex:
        for event_id, box in ex.map(fetch, todo):
            if box:
                saved[event_id] = box
    OUT.write_text(json.dumps(saved, separators=(",", ":"), sort_keys=True) + "\n")
    print(f"fetched {len(todo)} games, {len(saved)} box scores saved to {OUT}")


if __name__ == "__main__":
    main()
