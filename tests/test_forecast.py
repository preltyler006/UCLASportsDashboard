"""The Elo forecast: update rule invariants, no look-ahead, season carry, fitting and scoring."""
import math

import numpy as np
import pandas as pd
import pytest

import forecast

D1 = {"26", "A", "B", "C"}


def league(rows):
    """League games from (season, date, home, away, home score, away score[, neutral]) tuples."""
    out = []
    for i, r in enumerate(rows):
        season, day, home, away, hs, as_ = r[:6]
        out.append({"sport": "mbb", "season": season, "event_id": f"e{i}", "date": f"{day}T20:00Z",
                    "home_id": home, "away_id": away, "neutral": str(r[6]) if len(r) > 6 else "0",
                    "home_score": str(hs), "away_score": str(as_)})
    return pd.DataFrame(out)


def probs(games, **params):
    p = dict(k=60, h=80, carry=0.7, gap=600) | params
    return [float(prob[0]) for _, prob, _ in forecast.walk(games, D1, p["k"], p["h"], p["carry"], p["gap"])]


def test_margin_weight_is_one_at_ten_points_and_grows_with_the_log():
    assert forecast.margin_weight(10) == pytest.approx(1.0)
    assert forecast.margin_weight(1) == pytest.approx(math.log(2) / math.log(11))
    assert forecast.margin_weight(-40) == pytest.approx(math.log(41) / math.log(11))
    assert forecast.margin_weight(0) == 0


def test_even_teams_on_a_neutral_floor_are_a_coin_flip_and_home_edge_helps_the_host():
    neutral = league([("2023-24", "2023-11-10", "A", "B", 70, 60, 1)])
    home = league([("2023-24", "2023-11-10", "A", "B", 70, 60, 0)])
    assert probs(neutral)[0] == pytest.approx(0.5)
    assert probs(home, h=80)[0] == pytest.approx(1 / (1 + 10 ** (-80 / 400)))


def final_ratings(games, **params):
    """Ratings after walking every game: the walk's return value."""
    p = dict(k=60, h=80, carry=0.7, gap=600) | params
    gen = forecast.walk(games, D1, p["k"], p["h"], p["carry"], p["gap"])
    while True:
        try:
            next(gen)
        except StopIteration as done:
            return done.value[0]


def test_an_update_moves_both_teams_by_the_same_amount_so_total_rating_is_conserved():
    games = league([("2023-24", "2023-11-10", "A", "B", 80, 60), ("2023-24", "2023-11-12", "B", "C", 55, 70),
                    ("2023-24", "2023-11-14", "C", "A", 61, 60)])
    rating = final_ratings(games)
    assert sum(float(r[0]) for r in rating.values()) == pytest.approx(1500 * len(rating))
    assert float(rating["A"][0]) != 1500  # ratings did move


def test_a_forecast_never_depends_on_its_own_result_or_later_ones():
    rows = [("2023-24", "2023-11-10", "A", "B", 80, 60), ("2023-24", "2023-11-12", "B", "C", 55, 70),
            ("2023-24", "2023-11-14", "C", "A", 61, 60), ("2023-24", "2023-11-16", "A", "C", 70, 72)]
    base = probs(league(rows))
    flipped = rows.copy()
    flipped[2] = ("2023-24", "2023-11-14", "C", "A", 40, 90)  # change game 2's result only
    changed = probs(league(flipped))
    assert changed[:3] == base[:3]          # games up to and including it are untouched
    assert changed[3] != base[3]            # the next game sees the new result


def test_season_carry_pulls_a_rating_back_toward_its_start():
    games = league([("2023-24", "2024-01-10", "A", "B", 90, 50), ("2024-25", "2024-11-10", "A", "B", 70, 70)])
    seen = [{t: float(r[0]) for t, r in rating.items()}
            for _, _, rating in forecast.walk(games, D1, 60, 80, 0.5, 600)]
    a_end = float(final_ratings(games.iloc[:1], carry=0.5)["A"][0])
    assert seen[1]["A"] == pytest.approx(1500 + 0.5 * (a_end - 1500))


def test_teams_outside_division_one_start_below_average():
    games = league([("2023-24", "2023-11-10", "A", "X", 90, 50)])
    _, prob, rating = next(forecast.walk(games, D1, 60, 0, 0.7, 600))
    assert float(rating["X"][0]) == 1500 - 600
    assert float(prob[0]) == pytest.approx(1 / (1 + 10 ** (-600 / 400)))


def synthetic_league():
    """Two seasons in which A beats everyone, UCLA beats B and C, and B and C split."""
    rows, day = [], 0
    for season, year in (("2022-23", 2022), ("2023-24", 2023)):
        for _ in range(6):
            for home, away, hs, as_ in (("A", "26", 80, 65), ("26", "B", 75, 60), ("C", "26", 58, 70),
                                        ("A", "B", 85, 60), ("B", "C", 66, 64), ("C", "A", 55, 79)):
                d = pd.Timestamp(f"{year}-11-01") + pd.Timedelta(days=day)
                rows.append((season, d.strftime("%Y-%m-%d"), home, away, hs, as_))
                day += 1
    return league(rows)


def ucla_games(lg):
    """UCLA's rows in ucla_games.csv form, plus one upcoming home game against C."""
    out = []
    for r in lg.itertuples():
        if "26" not in (r.home_id, r.away_id):
            continue
        home = r.home_id == "26"
        us, them = (int(r.home_score), int(r.away_score)) if home else (int(r.away_score), int(r.home_score))
        out.append({"sport": "mbb", "season": r.season, "event_id": r.event_id, "date": r.date,
                    "site": "Home" if home else "Away", "opponent_id": r.away_id if home else r.home_id,
                    "result": "W" if us > them else "L", "win_prob": "60"})
    out.append({"sport": "mbb", "season": "2023-24", "event_id": "next", "date": "2024-12-01T20:00Z",
                "site": "Home", "opponent_id": "C", "result": "", "win_prob": "70"})
    return pd.DataFrame(out)


@pytest.fixture(scope="module")
def fitted():
    lg = synthetic_league()
    d1 = pd.DataFrame({"sport": "mbb", "team_id": sorted(D1)})
    return forecast.fit(ucla_games(lg), lg, d1)


def test_fit_rates_the_strong_team_above_the_weak_ones_and_forecasts_every_ucla_game(fitted):
    df, params = fitted
    assert set(params) == {"mbb"}
    assert df["our_prob"].between(0, 100).all()
    vs_a = df[(df["opponent_id"] == "A") & ~df["warmup"]]["our_prob"]
    vs_b = df[(df["opponent_id"] == "B") & ~df["warmup"]]["our_prob"]
    assert vs_a.mean() < 50 < vs_b.mean()


def test_the_upcoming_game_uses_the_latest_ratings(fitted):
    df, _ = fitted
    upcoming = df[df["event_id"] == "next"].iloc[0]
    assert upcoming["our_prob"] > 50  # UCLA has beaten C every time, and it is at home
    assert not upcoming["scored"]


def test_the_warmup_season_is_never_scored(fitted):
    df, _ = fitted
    assert not df.loc[df["season"] == "2022-23", "scored"].any()
    assert df.loc[df["season"] == "2023-24", "scored"].sum() == 18


def scored_frame(ours, espn, results):
    return pd.DataFrame({"our_prob": ours, "win_prob": espn, "result": results, "scored": True})


def test_scores_compare_both_forecasts_on_the_same_games_only():
    df = scored_frame([80.0, 30.0, 60.0], ["70", "", "40"], ["W", "L", "W"])
    s = forecast.scores(df)
    assert s["ours"]["games"] == s["espn"]["games"] == 2      # the game without an ESPN number is dropped
    assert s["ours"]["brier"] == pytest.approx(((0.8 - 1) ** 2 + (0.6 - 1) ** 2) / 2)
    assert s["espn"]["right"] == 1


def test_an_exact_fifty_percent_is_never_a_correct_call():
    s = forecast.scores(scored_frame([50.0, 50.0], ["50", "50"], ["W", "L"]))
    assert s["ours"]["right"] == 0 and s["espn"]["right"] == 0


def test_scores_report_no_games_when_nothing_is_scored():
    df = scored_frame([80.0], ["70"], ["W"]).assign(scored=False)
    assert forecast.scores(df) == {"ours": {"games": 0}, "espn": {"games": 0}}


def test_scores_never_divide_by_zero_on_certain_forecasts():
    s = forecast.scores(scored_frame([100.0, 0.0], ["100", "0"], ["L", "W"]))
    assert np.isfinite(s["ours"]["log_loss"])
