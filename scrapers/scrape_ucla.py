"""
Scrape UCLA varsity football, men's basketball and women's basketball
schedules, results and opponent records from ESPN's public JSON API.

Seasons follow the academic year: "2026-27" = football fall 2026 +
basketball winter/spring 2027.

Usage:
    python scrape_ucla.py                 # last 4 academic years
    python scrape_ucla.py 2024 2025 2026  # academic years starting in these years

Writes data/ucla_games.csv and data/last_updated.txt. Standard library only.
Run it from a home network (laptop or Raspberry Pi); some cloud hosts are blocked.
"""
import csv
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path

UCLA_ID = "26"
SPORTS = {
    "football": ("football", "college-football"),
    "mbb": ("basketball", "mens-college-basketball"),
    "wbb": ("basketball", "womens-college-basketball"),
}
SITE = "https://site.api.espn.com/apis/site/v2/sports/{s}/{l}/teams/{t}/schedule?season={y}&seasontype={st}"
CORE = "https://sports.core.api.espn.com/v2/sports/{s}/leagues/{l}/seasons/{y}/types/{st}/teams/{t}/record"
# ESPN's matchup predictor (FPI for football, BPI for basketball). It keeps the pregame number
# after the game is played, so the dashboard can score ESPN's forecasts beside its own.
PREDICTOR = "https://sports.core.api.espn.com/v2/sports/{s}/leagues/{l}/events/{e}/competitions/{e}/predictor"


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ucla-sports-mvp/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


_rec_cache = {}


def opponent_record(sport, league, espn_season, team_id):
    """Final overall record (postseason type includes it); falls back to regular season."""
    key = (sport, league, espn_season, team_id)
    if key in _rec_cache:
        return _rec_cache[key]
    rec = None
    for st in (3, 2):
        try:
            j = get_json(CORE.format(s=sport, l=league, y=espn_season, st=st, t=team_id))
            for item in j.get("items", []):
                if item.get("name") == "overall" or item.get("type") == "total":
                    rec = item.get("summary")
                    break
            if rec:
                break
        except Exception:
            continue
    _rec_cache[key] = rec
    return rec


def win_probability(sport, league, event_id):
    """UCLA's pregame chance of winning, in percent to one decimal, from ESPN's predictor. None if ESPN has none yet."""
    try:
        j = get_json(PREDICTOR.format(s=sport, l=league, e=event_id))
    except Exception:
        return None
    for side in ("homeTeam", "awayTeam"):
        t = j.get(side, {})
        if t.get("team", {}).get("$ref", "").split("?")[0].endswith(f"/teams/{UCLA_ID}"):
            v = next((s.get("value") for s in t.get("statistics", []) if s.get("name") == "gameProjection"), None)
            return round(v, 1) if v is not None else None
    return None


_sched_cache = {}


def opponent_results(sport, league, espn_season, team_id):
    """(date, 'W'/'L'/'T') for each of a team's completed games that season, regular season and postseason,
    from its own ESPN schedule. Used to rebuild its record as it stood before each UCLA game."""
    key = (sport, league, espn_season, team_id)
    if key in _sched_cache:
        return _sched_cache[key]
    out = []
    for st in (2, 3):
        try:
            j = get_json(SITE.format(s=sport, l=league, t=team_id, y=espn_season, st=st))
        except Exception:
            continue
        for ev in j.get("events", []):
            comp = ev["competitions"][0]
            if not comp.get("status", {}).get("type", {}).get("completed", False):
                continue
            me = next((c for c in comp["competitors"] if c["id"] == team_id), None)
            other = next((c for c in comp["competitors"] if c["id"] != team_id), None)
            if me and other:
                out.append((ev["date"], "W" if me.get("winner") else ("L" if other.get("winner") else "T")))
    _sched_cache[key] = sorted(set(out))  # the two feeds can overlap
    return _sched_cache[key]


def record_before(results, when):
    """'W-L' (or 'W-L-T' with ties) from the games dated strictly before when, or '' if the schedule was empty."""
    if not results:
        return ""
    prior = [r for d, r in results if d < when]
    w, l, t = prior.count("W"), prior.count("L"), prior.count("T")
    return f"{w}-{l}" + (f"-{t}" if t else "")


def score(c):
    s = c.get("score")
    if isinstance(s, dict):
        return s.get("displayValue") or s.get("value")
    return s


def conference_tournament(comp):
    """True for a conference tournament game, which ESPN files under the regular season. ESPN tags
    in-season invitationals (Maui, Players Era and the like) as tournaments too, but only conference
    tournaments carry "Tournament" in their headline, e.g. "Big Ten Tournament - Quarterfinal"."""
    headline = " ".join(n.get("headline", "") for n in comp.get("notes", []))
    return comp.get("type", {}).get("type") == "tournament" and "Tournament" in headline


def games_for(key, acad_start):
    sport, league = SPORTS[key]
    espn_season = acad_start if key == "football" else acad_start + 1
    season_label = f"{acad_start}-{str(acad_start + 1)[2:]}"
    rows = []
    for st in (2, 3):
        try:
            j = get_json(SITE.format(s=sport, l=league, t=UCLA_ID, y=espn_season, st=st))
        except Exception as e:
            print(f"warn: {key} {season_label} type {st}: {e}", file=sys.stderr)
            continue
        for ev in j.get("events", []):
            comp = ev["competitions"][0]
            us = next((c for c in comp["competitors"] if c["id"] == UCLA_ID), None)
            op = next((c for c in comp["competitors"] if c["id"] != UCLA_ID), None)
            if not us or not op:
                continue
            done = comp.get("status", {}).get("type", {}).get("completed", False)
            site = "Neutral" if comp.get("neutralSite") else ("Home" if us["homeAway"] == "home" else "Away")
            result = None
            if done:
                result = "W" if us.get("winner") else ("L" if op.get("winner") else "T")
            rows.append({
                "sport": key,
                "season": season_label,
                "event_id": ev["id"],  # ESPN game id, used to link to the game page
                "date": ev["date"],
                "type": "Postseason" if st == 3 or conference_tournament(comp) else "Regular",
                "opponent": op["team"]["displayName"],
                "opponent_id": op["id"],
                "site": site,
                "ucla_score": score(us) if done else "",
                "opp_score": score(op) if done else "",
                "result": result or "",
                "_espn_season": espn_season,
            })
    return rows


def main():
    years = [int(a) for a in sys.argv[1:]] or list(range(date.today().year - 3, date.today().year + 1))
    jobs = [(k, y) for k in SPORTS for y in years]
    with ThreadPoolExecutor(max_workers=8) as ex:
        rows = [r for chunk in ex.map(lambda a: games_for(*a), jobs) for r in chunk]

    # de-duplicate (regular and postseason feeds can overlap) and sort
    seen, clean = set(), []
    for r in sorted(rows, key=lambda r: r["date"]):
        k = (r["sport"], r["date"], r["opponent_id"])
        if k not in seen:
            seen.add(k)
            clean.append(r)

    def add_record(r):
        sport, league = SPORTS[r["sport"]]
        espn_season = r.pop("_espn_season")
        r["opp_record"] = opponent_record(sport, league, espn_season, r["opponent_id"]) or ""
        # the record the opponent brought into this game, so forecasts of past games see only what was known then
        r["opp_record_pre"] = record_before(opponent_results(sport, league, espn_season, r["opponent_id"]), r["date"])
        # last season's final record: the forecast's starting point for the opponent before it has played much
        r["opp_record_prev"] = opponent_record(sport, league, espn_season - 1, r["opponent_id"]) or ""
        p = win_probability(sport, league, r["event_id"])
        r["win_prob"] = "" if p is None else p
        return r

    with ThreadPoolExecutor(max_workers=8) as ex:
        clean = list(ex.map(add_record, clean))

    out = Path(__file__).resolve().parent.parent / "data" / "ucla_games.csv"
    fields = ["sport", "season", "event_id", "date", "type", "opponent", "opponent_id", "site",
              "ucla_score", "opp_score", "result", "opp_record", "opp_record_pre", "opp_record_prev", "win_prob"]
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(clean)
    # The dashboard shows this as "Updated <date>" in its scores strip.
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out.with_name("last_updated.txt").write_text(stamp + "\n")
    print(f"wrote {len(clean)} games to {out}")


if __name__ == "__main__":
    main()
