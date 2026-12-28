"""Scraper parsing on canned ESPN JSON, so the tests run offline."""
from datetime import date

import pytest

import scrape_league
import scrape_logos
import scrape_ucla


def event(eid, when, home, away, home_score, away_score, completed=True, neutral=False, ctype=None, notes=()):
    """One ESPN scoreboard/schedule event with two competitors."""
    comp = {"status": {"type": {"completed": completed}}, "neutralSite": neutral,
            "competitors": [
                {"id": home, "homeAway": "home", "score": str(home_score), "winner": home_score > away_score},
                {"id": away, "homeAway": "away", "score": str(away_score), "winner": away_score > home_score}],
            "notes": [{"headline": n} for n in notes]}
    if ctype:
        comp["type"] = {"type": ctype}
    return {"id": eid, "date": when, "competitions": [comp]}


# --- scrape_ucla -------------------------------------------------------------------------------------------

def test_record_before_counts_only_earlier_games():
    results = [("2025-11-01T00:00Z", "W"), ("2025-11-05T00:00Z", "L"), ("2025-11-09T00:00Z", "T")]
    assert scrape_ucla.record_before(results, "2025-11-05T00:00Z") == "1-0"
    assert scrape_ucla.record_before(results, "2025-12-01T00:00Z") == "1-1-1"
    assert scrape_ucla.record_before(results, "2025-10-01T00:00Z") == "0-0"
    assert scrape_ucla.record_before([], "2025-12-01T00:00Z") == ""


@pytest.mark.parametrize("headline, ctype, expected", [
    ("Big Ten Tournament - Quarterfinal", "tournament", True),
    ("Pac-12 Tournament - 1st Round", "tournament", True),
    ("Allstate Maui Invitational", "tournament", False),       # in-season invitational
    ("Players Era Championship", "tournament", False),
    ("Big Ten Tournament - Final", None, False),                # not tagged as a tournament
])
def test_conference_tournaments_are_told_apart_from_invitationals(headline, ctype, expected):
    comp = {"notes": [{"headline": headline}]}
    if ctype:
        comp["type"] = {"type": ctype}
    assert scrape_ucla.conference_tournament(comp) is expected


def test_opponent_results_reads_both_feeds_skips_unplayed_games_and_dedupes(monkeypatch):
    regular = {"events": [event("1", "2025-11-01T00:00Z", "99", "5", 70, 60),
                          event("2", "2025-11-08T00:00Z", "6", "99", 80, 75),
                          event("3", "2025-11-15T00:00Z", "99", "7", 0, 0, completed=False)]}
    post = {"events": [event("2", "2025-11-08T00:00Z", "6", "99", 80, 75),     # overlaps the regular feed
                       event("4", "2026-03-20T00:00Z", "99", "8", 66, 66)]}
    monkeypatch.setattr(scrape_ucla, "get_json", lambda url: post if "seasontype=3" in url else regular)
    scrape_ucla._sched_cache.clear()
    got = scrape_ucla.opponent_results("basketball", "mens-college-basketball", 2026, "99")
    assert got == [("2025-11-01T00:00Z", "W"), ("2025-11-08T00:00Z", "L"), ("2026-03-20T00:00Z", "T")]


def test_opponent_results_survives_a_failed_request(monkeypatch):
    def boom(url):
        raise OSError("403")
    monkeypatch.setattr(scrape_ucla, "get_json", boom)
    scrape_ucla._sched_cache.clear()
    assert scrape_ucla.opponent_results("football", "college-football", 2025, "12") == []


# --- scrape_league -----------------------------------------------------------------------------------------

def test_season_dates_cover_the_whole_season():
    days = list(scrape_league.season_dates("mbb", 2025))
    assert days[0] == date(2025, 11, 1) and days[-1] == date(2026, 4, 15)
    football = list(scrape_league.season_dates("football", 2025))
    assert football[0] == date(2025, 8, 20) and football[-1] == date(2026, 1, 25)


def test_games_on_keeps_completed_games_and_skips_placeholders(monkeypatch):
    board = {"events": [event("10", "2025-11-03T00:00Z", "1", "2", 81, 70, neutral=True),
                        event("11", "2025-11-03T02:00Z", "3", "4", 0, 0, completed=False),
                        {"id": "12", "date": "2025-11-03T03:00Z"}]}       # no competitions block
    monkeypatch.setattr(scrape_league, "get_json", lambda url: board)
    rows = scrape_league.games_on("mbb", 2025, date(2025, 11, 3))
    assert rows == [{"sport": "mbb", "season": "2025-26", "event_id": "10", "date": "2025-11-03T00:00Z",
                     "home_id": "1", "away_id": "2", "neutral": 1, "home_score": "81", "away_score": "70"}]


def test_games_on_reports_and_skips_a_failed_date(monkeypatch, capsys):
    def boom(url):
        raise OSError("504")
    monkeypatch.setattr(scrape_league, "get_json", boom)
    assert scrape_league.games_on("wbb", 2025, date(2025, 11, 3)) == []
    assert "warn" in capsys.readouterr().err


# --- scrape_logos ------------------------------------------------------------------------------------------

def test_parse_teams_reads_names_and_colors():
    payload = {"sports": [{"leagues": [{"teams": [
        {"team": {"id": 130, "displayName": "Michigan Wolverines", "abbreviation": "MICH",
                  "location": "Michigan", "color": "00274c", "alternateColor": "ffcb05"}},
        {"team": {"id": 9999, "name": "Somewhere"}}]}]}]}
    michigan, other = scrape_logos.parse_teams(payload)
    assert michigan == {"team_id": "130", "name": "Michigan Wolverines", "abbreviation": "MICH",
                        "location": "Michigan", "color": "00274c", "alt_color": "ffcb05"}
    assert other["team_id"] == "9999" and other["name"] == "Somewhere" and other["color"] == ""


def test_scraping_some_seasons_keeps_the_others(tmp_path):
    saved = tmp_path / "league_games.csv"
    saved.write_text("sport,season,event_id\nmbb,2024-25,1\nmbb,2025-26,2\nfootball,2026-27,3\n")
    kept = scrape_league.keep_other_seasons(saved, [2026])
    assert [r["event_id"] for r in kept] == ["1", "2"]
    assert scrape_league.keep_other_seasons(tmp_path / "missing.csv", [2026]) == []
