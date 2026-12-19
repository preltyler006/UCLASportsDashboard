"""
Our own pregame win forecast, set beside ESPN's FPI / BPI number. The math is written out in FORECAST.md.

Every Division I team gets an Elo rating per sport, updated after every game in data/league_games.csv
(scrapers/scrape_league.py), so an opponent is rated by whom it beat and lost to rather than by its record.
Each update is weighted by the log of the margin. Teams outside Division I start below average.

Four parameters per sport are fit by grid search on log loss over every league game after the first
(warm-up) season: the step size K, the home edge H, the share of a rating carried into the next season
and how far below average non-Division I teams start. UCLA's games are under 1% of those games, so the
track record against ESPN is close to out of sample. Every forecast uses only games played before it.
"""
import numpy as np
import pandas as pd

BASE = 1500.0                                     # rating of an average Division I team
UCLA_ID = "26"
GRID_K = np.arange(40, 241, 20)                   # rating points moved per unit of surprise
GRID_H = np.arange(20, 161, 20)                   # home edge in rating points
GRID_CARRY = np.round(np.arange(0.6, 1.01, 0.1), 2)  # share of a team's distance from its start kept each season
GRID_GAP = np.arange(0, 1201, 300)                # how far below BASE a non-Division I team starts


def margin_weight(margin):
    """How much a result moves the ratings: ln(|margin| + 1) / ln(11), so a 10-point game counts as 1,
    a 1-point game as about 0.29 and a 40-point rout as about 1.55. Works on scalars or arrays."""
    return np.log(np.abs(margin) + 1) / np.log(11)


def walk(games, d1, k, h, carry, gap):
    """Walk one sport's league games in date order. k, h, carry, gap are arrays (one entry per parameter
    set) or scalars. Yields (row number, home team's pregame chance, ratings before the game), then returns
    (ratings, each team's last season) after the last game. A team's rating starts at BASE (Division I,
    per d1) or BASE - gap, and each new season keeps carry of its distance from that start."""
    k, h, carry, gap = (np.atleast_1d(np.asarray(x, dtype=float)) for x in (k, h, carry, gap))
    n = np.broadcast(k, h, carry, gap).shape
    rating, season_of = {}, {}
    margin = (games["home_score"].astype(int) - games["away_score"].astype(int)).to_numpy()
    for i, r in enumerate(games.itertuples(index=False)):
        for team in (r.home_id, r.away_id):
            start = BASE if team in d1 else BASE - gap
            if team not in rating:
                rating[team] = np.broadcast_to(start, n).astype(float)
            elif season_of[team] != r.season:
                rating[team] = start + carry * (rating[team] - start)
            season_of[team] = r.season
        diff = rating[r.home_id] - rating[r.away_id] + (0 if str(r.neutral) == "1" else 1) * h
        p = 1 / (1 + 10 ** (-diff / 400))
        yield i, p, rating
        score = 1.0 if margin[i] > 0 else 0.0 if margin[i] < 0 else 0.5
        delta = k * margin_weight(margin[i]) * (score - p)
        rating[r.home_id] = rating[r.home_id] + delta
        rating[r.away_id] = rating[r.away_id] - delta
    return rating, season_of


def fit_sport(games, d1):
    """Grid-search K, H, carry and gap on mean log loss over one sport's games after its first season
    (ties left out). Returns the best parameters, their log loss and how many games it averaged over."""
    grid = [g.ravel() for g in np.meshgrid(GRID_K, GRID_H, GRID_CARRY, GRID_GAP, indexing="ij")]
    scored = (games["season"] != games["season"].min()).to_numpy()
    margin = (games["home_score"].astype(int) - games["away_score"].astype(int)).to_numpy()
    total, count = 0.0, 0
    for i, p, _ in walk(games, d1, *grid):
        if scored[i] and margin[i] != 0:
            p = np.clip(p, 1e-6, 1 - 1e-6)
            total = total - (np.log(p) if margin[i] > 0 else np.log(1 - p))
            count += 1
    loss = total / count
    best = int(loss.argmin())
    params = {name: float(g[best]) for name, g in zip(("K", "H", "carry", "gap"), grid)}
    params.update(log_loss=float(loss[best]), games=count)
    return params


def fit(games, league, d1_teams):
    """Fit each sport on the league games, then add our probability (percent, unrounded) and UCLA's pregame
    rating to every UCLA game. Returns (games sorted by date with columns warmup, scored, our_prob, elo; dict of
    fitted parameters per sport). scored marks played W/L games after the league's warm-up season; it is
    set on the full history so scores() can be called on any slice."""
    df = games.sort_values(["date", "event_id"], kind="stable").reset_index(drop=True).copy()
    df["our_prob"], df["elo"] = np.nan, np.nan
    params = {}
    for sport, lg in league.groupby("sport"):
        lg = lg.sort_values(["date", "event_id"], kind="stable").reset_index(drop=True)
        d1 = set(d1_teams.loc[d1_teams["sport"] == sport, "team_id"])
        params[sport] = p = fit_sport(lg, d1)
        pregame, (rating, season_of) = _replay(lg, d1, p)

        def current(team, season):
            """A team's latest rating, with the season carry applied if the game is in a new season."""
            start = BASE if team in d1 else BASE - p["gap"]
            if team not in rating:
                return start
            r = float(rating[team][0])
            return r if season_of[team] == season else start + p["carry"] * (r - start)

        for i in df.index[df["sport"] == sport]:
            r = df.loc[i]
            if r["event_id"] in pregame:
                prob, elo = pregame[r["event_id"]]
            else:  # not in the league file yet (upcoming): from the latest ratings
                us, them = current(UCLA_ID, r["season"]), current(r["opponent_id"], r["season"])
                edge = {"Home": 1, "Away": -1}.get(r["site"], 0) * p["H"]
                prob, elo = 1 / (1 + 10 ** (-(us - them + edge) / 400)), us
            df.loc[i, "our_prob"], df.loc[i, "elo"] = 100 * prob, round(elo)
    first = league["season"].min()
    df["warmup"] = df["season"] == first  # the league's first season only warms the ratings up
    df["scored"] = df["result"].isin(["W", "L"]) & ~df["warmup"] & df["our_prob"].notna()
    return df, params


def _replay(lg, d1, p):
    """One walk with the fitted parameters. Returns ({event_id: (UCLA's chance, UCLA's pregame rating)}
    for UCLA's games, (final ratings, each team's last season))."""
    pregame = {}
    gen = walk(lg, d1, p["K"], p["H"], p["carry"], p["gap"])
    while True:
        try:
            i, prob, rating = next(gen)
        except StopIteration as done:
            return pregame, done.value
        home, away = lg.at[i, "home_id"], lg.at[i, "away_id"]
        if UCLA_ID in (home, away):
            chance = float(prob[0]) if home == UCLA_ID else 1 - float(prob[0])
            pregame[lg.at[i, "event_id"]] = (chance, float(rating[UCLA_ID][0]))


def scores(df):
    """Track record of both forecasts on the same scored games (those where ESPN also has a number).
    Returns {'ours': {...}, 'espn': {...}} with games, correct picks, Brier score and log loss."""
    probs = {name: pd.to_numeric(df[col], errors="coerce") / 100
             for name, col in (("ours", "our_prob"), ("espn", "win_prob"))}
    m = df["scored"] & probs["ours"].notna() & probs["espn"].notna()
    out = {}
    for name, p in probs.items():
        if not m.any():
            out[name] = {"games": 0}
            continue
        y = (df.loc[m, "result"] == "W").astype(float)
        q = p[m].clip(1e-6, 1 - 1e-6)
        # called: better than even odds on the eventual winner, so an exact 50% is never a correct call
        called = ((q > 0.5) & (y == 1)) | ((q < 0.5) & (y == 0))
        out[name] = {"games": int(m.sum()),
                     "right": int(called.sum()),
                     "brier": float(((q - y) ** 2).mean()),
                     "log_loss": float(-(y * np.log(q) + (1 - y) * np.log(1 - q)).mean())}
    return out
