"""
Build the team logo reference table.

Writes:
    data/teams.csv         one row per team: team_id, name, abbreviation, logo_file,
                           location (school name, e.g. Michigan), color, alt_color (hex, no #)
    assets/logos/<id>.png  one small logo per team, named by ESPN team id

The dashboard looks a logo up by opponent_id, so data/teams.csv is the pointer table
and each logo is stored exactly once, even though the same school shows up in
football, men's basketball and women's basketball (ESPN uses one id per school).

Coverage:
    - every Division I team ESPN lists for FBS and FCS football and for men's and
      women's basketball
    - every opponent_id found in data/ucla_games.csv, so non-D1 opponents get a logo too

Usage:
    python scrapers/scrape_logos.py            # skips logos already downloaded
    python scrapers/scrape_logos.py --refresh  # re-download everything

Standard library only. Run it from a home network, like scrape_ucla.py.
"""
import csv
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # repo root; this file lives in scrapers/
LOGO_DIR = ROOT / "assets" / "logos"
TEAMS_CSV = ROOT / "data" / "teams.csv"
GAMES_CSV = ROOT / "data" / "ucla_games.csv"

# (sport, league, ESPN group id). Group 50 is all of Division I basketball,
# 80 is FBS football, 81 is FCS football.
TEAM_LISTS = [
    ("basketball", "mens-college-basketball", 50),
    ("basketball", "womens-college-basketball", 50),
    ("football", "college-football", 80),
    ("football", "college-football", 81),
]
TEAMS_URL = "https://site.api.espn.com/apis/site/v2/sports/{s}/{l}/teams?groups={g}&limit=1000"
# ESPN's image combiner resizes on the fly, which keeps each logo to a few KB.
LOGO_SMALL = "https://a.espncdn.com/combiner/i?img=/i/teamlogos/ncaa/500/{id}.png&w=96&h=96"
LOGO_FULL = "https://a.espncdn.com/i/teamlogos/ncaa/500/{id}.png"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ucla-sports-mvp/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


FIELDS = ["team_id", "name", "abbreviation", "logo_file", "location", "color", "alt_color"]


def parse_teams(payload):
    """One dict per team in an ESPN teams response: id, name, abbreviation, school name and colors.
    The colors paint each team's drawn football field (field_graphic.py)."""
    out = []
    for sport in payload.get("sports", []):
        for league in sport.get("leagues", []):
            for item in league.get("teams", []):
                t = item.get("team", item)
                if t.get("id"):
                    out.append({"team_id": str(t["id"]), "name": t.get("displayName") or t.get("name", ""),
                                "abbreviation": t.get("abbreviation", ""), "location": t.get("location", ""),
                                "color": t.get("color", ""), "alt_color": t.get("alternateColor", "")})
    return out


def collect_teams():
    teams = {}
    for s, l, g in TEAM_LISTS:
        try:
            found = parse_teams(json.loads(fetch(TEAMS_URL.format(s=s, l=l, g=g))))
        except Exception as e:
            print(f"warn: team list {l} group {g}: {e}", file=sys.stderr)
            continue
        for t in found:
            teams.setdefault(t["team_id"], t)
    # opponents UCLA has actually played, including any non-D1 schools
    if GAMES_CSV.exists():
        with GAMES_CSV.open(newline="") as f:
            for row in csv.DictReader(f):
                teams.setdefault(row["opponent_id"], {"team_id": row["opponent_id"], "name": row["opponent"]})
    return teams


def download_logo(tid, refresh):
    dest = LOGO_DIR / f"{tid}.png"
    if dest.exists() and dest.stat().st_size > 0 and not refresh:
        return tid, True
    for url in (LOGO_SMALL.format(id=tid), LOGO_FULL.format(id=tid)):
        try:
            data = fetch(url)
            if data[:4] == b"\x89PNG":
                dest.write_bytes(data)
                return tid, True
        except Exception:
            continue
    return tid, False


# Conference logos drawn on the football field graphic, by ESPN group id. Saved as conf_<id>.png.
CONF_LOGOS = {"5": "big_ten"}
CONF_SMALL = "https://a.espncdn.com/combiner/i?img=/i/teamlogos/ncaa_conf/500/{name}.png&w=96&h=96"


def download_conference_logos(refresh):
    for gid, name in CONF_LOGOS.items():
        dest = LOGO_DIR / f"conf_{gid}.png"
        if dest.exists() and not refresh:
            continue
        try:
            data = fetch(CONF_SMALL.format(name=name))
            if data[:4] == b"\x89PNG":
                dest.write_bytes(data)
        except Exception as e:
            print(f"warn: conference logo {name}: {e}", file=sys.stderr)


def main():
    refresh = "--refresh" in sys.argv
    LOGO_DIR.mkdir(parents=True, exist_ok=True)
    download_conference_logos(refresh)
    teams = collect_teams()
    if not teams:
        sys.exit("no teams found; check your network connection")
    with ThreadPoolExecutor(max_workers=8) as ex:
        ok = dict(ex.map(lambda t: download_logo(t, refresh), teams))
    rows = [{**{k: "" for k in FIELDS}, **t, "logo_file": f"{tid}.png" if ok[tid] else ""}
            for tid, t in sorted(teams.items(), key=lambda kv: kv[1]["name"])]
    with TEAMS_CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    missing = [r["name"] for r in rows if not r["logo_file"]]
    print(f"wrote {len(rows)} teams to {TEAMS_CSV}, {len(rows) - len(missing)} logos in {LOGO_DIR}")
    if missing:
        print(f"no logo for {len(missing)} teams, e.g. {', '.join(missing[:5])}", file=sys.stderr)


if __name__ == "__main__":
    main()
