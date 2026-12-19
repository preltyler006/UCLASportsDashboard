"""
Our own pregame win forecast, set beside ESPN's FPI / BPI number. The math is written out in FORECAST.md.

UCLA gets an Elo rating per sport, updated after every game. The CSV holds only UCLA's games, so opponents
cannot be rated the same way. Instead each opponent's rating comes from its record that season, with its games
against UCLA taken out (so the result being predicted never leaks into the prediction) and shrunk toward .500.

Four parameters are fit by grid search on log loss: the Elo step size K, the home edge H, the scale c that
turns an opponent's record into rating points and the share of UCLA's rating carried into the next season. Every prediction uses only UCLA results from before that game.
"""
import numpy as np
import pandas as pd

BASE = 1500.0      # rating of an average (.500) team
PRIOR_GAMES = 8    # pseudo games added to every opponent record, at last season's win share (or .500)
SITE_SIGN = {"Home": 1, "Away": -1, "Neutral": 0}
GRID_K = np.arange(8, 241, 8)                     # rating points moved per unit of surprise
GRID_H = np.arange(0, 201, 10)                    # home edge in rating points
GRID_C = np.round(np.arange(0.2, 3.01, 0.1), 2)   # record-to-rating scale
GRID_CARRY = np.round(np.arange(0.5, 1.01, 0.1), 2)  # share of UCLA's distance from BASE kept between seasons


def parse_record(rec):
    """'8-5' or '8-5-1' as (wins, losses, ties), or None when blank or unreadable."""
    try:
        parts = [int(x) for x in str(rec).split("-")]
    except ValueError:
        return None
    if len(parts) not in (2, 3):
        return None
    return (parts[0], parts[1], parts[2] if len(parts) == 3 else 0)


def opponent_logit(df):
    """log10 odds of each opponent's shrunk win share. Uses opp_record_pre, the record it brought into the game,
    when the CSV has it. Otherwise falls back to opp_record (its record at scrape time) minus its UCLA games,
    which still carries its later results into forecasts of past games."""
    played = df[df["result"] != ""]
    pre = df["opp_record_pre"] if "opp_record_pre" in df else pd.Series("", index=df.index)
    prev = df["opp_record_prev"] if "opp_record_prev" in df else pd.Series("", index=df.index)
    out = []
    for i, r in df.iterrows():
        rec = parse_record(pre[i])
        if rec is not None:  # only games before this one, so there is nothing to take out
            out.append(_logit(*rec, center=_share(parse_record(prev[i]))))
            continue
        rec = parse_record(r["opp_record"])
        if rec is None:
            out.append(0.0)  # unknown record: treat as an average team
            continue
        w, l, t = rec
        meetings = played[(played["sport"] == r["sport"]) & (played["season"] == r["season"])
                          & (played["opponent_id"] == r["opponent_id"])]["result"]
        # a UCLA win is an opponent loss, and the reverse
        l -= (meetings == "W").sum()
        w -= (meetings == "L").sum()
        t -= (meetings == "T").sum()
        out.append(_logit(max(w, 0), max(l, 0), max(t, 0)))
    return np.array(out)


def _share(rec):
    """Win share of last season's record, itself shrunk by one win and one loss; .500 when there is none."""
    if rec is None:
        return 0.5
    w, l, t = rec
    return (w + t / 2 + 1) / (w + l + t + 2)


def _logit(w, l, t, center=0.5):
    """log10 odds of a record's win share after adding PRIOR_GAMES pseudo games at the center share
    (last season's share for a pregame record, .500 otherwise)."""
    share = (w + t / 2 + PRIOR_GAMES * center) / (w + l + t + PRIOR_GAMES)
    return float(np.log10(share / (1 - share)))


def walk(df, k, h, c, carry):
    """Walk every game in date order, yielding (row number, UCLA's pregame chance, UCLA's pregame rating).
    k, h, c, carry are arrays (one entry per parameter set) or scalars, so each yield is one value per set."""
    k, h, c, carry = (np.atleast_1d(np.asarray(x, dtype=float)) for x in (k, h, c, carry))
    n = np.broadcast(k, h, c, carry).shape
    rating, season_of = {}, {}
    logit = df["opp_logit"].to_numpy()
    for i, r in enumerate(df.itertuples(index=False)):
        sport = r.sport
        if sport not in rating:
            rating[sport] = np.full(n, BASE)
        elif season_of[sport] != r.season:
            rating[sport] = BASE + carry * (rating[sport] - BASE)
        season_of[sport] = r.season
        opp = BASE + 400 * c * logit[i]
        diff = rating[sport] - opp + h * SITE_SIGN.get(r.site, 0)
        p = 1 / (1 + 10 ** (-diff / 400))
        yield i, p, rating[sport]
        if r.result in ("W", "L", "T"):
            score = {"W": 1.0, "L": 0.0, "T": 0.5}[r.result]
            rating[sport] = rating[sport] + k * margin_weight(r.ucla_score, r.opp_score) * (score - p)


def margin_weight(ucla_score, opp_score):
    """How much a result moves the rating, by margin: ln(|margin| + 1) / ln(11), so a 10-point game
    counts as 1, a 1-point game as about 0.29 and a 40-point rout as about 1.55."""
    margin = abs(int(ucla_score) - int(opp_score))
    return float(np.log(margin + 1) / np.log(11))


def grid_log_loss(df, mask, k, h, c, carry):
    """Mean log loss over the games in mask, for every parameter set at once. Sums as it walks, so memory
    stays at a few arrays the size of the grid however many games there are."""
    total = 0.0
    won = (df["result"] == "W").to_numpy()
    for i, p, _ in walk(df, k, h, c, carry):
        if mask[i]:
            p = np.clip(p, 1e-6, 1 - 1e-6)
            total = total - (np.log(p) if won[i] else np.log(1 - p))
    return total / mask.sum()


def scored_mask(df):
    """Games that count toward fitting and the track record: played, not a tie, and past each sport's
    first season, which only warms the rating up from 1500."""
    first = df.groupby("sport")["season"].transform("min")
    return (df["result"].isin(["W", "L"]) & (df["season"] != first)).to_numpy()


def fit(games):
    """Fit K, H, c and the carry-over on all played games, then add our probability (percent) and UCLA's pregame rating
    to every game. Returns (games with columns opp_logit, scored, warmup, our_prob, elo; dict of fitted
    parameters, or None when there is no season past the warm-up to fit on, in which case our_prob is blank).
    scored is set here, on the full history, so scores() can be called on any slice of the result."""
    df = games.sort_values(["date", "event_id"], kind="stable").reset_index(drop=True).copy()
    df["opp_logit"] = opponent_logit(df)
    mask = scored_mask(df)
    df["scored"] = mask
    first = df.groupby("sport")["season"].transform("min")
    df["warmup"] = df["season"] == first
    if not mask.any():
        # one season only: nothing past the warm-up to fit on, so no forecast rather than one from arbitrary parameters
        df["our_prob"], df["elo"] = "", ""
        return df, None
    grid = [g.ravel() for g in np.meshgrid(GRID_K, GRID_H, GRID_C, GRID_CARRY, indexing="ij")]
    loss = grid_log_loss(df, mask, *grid)
    best = int(loss.argmin())
    params = {name: float(g[best]) for name, g in zip(("K", "H", "c", "carry"), grid)}
    params.update(log_loss=float(loss[best]), games=int(mask.sum()))
    df["our_prob"], df["elo"] = 0.0, 0.0
    for i, p, rating in walk(df, params["K"], params["H"], params["c"], params["carry"]):
        df.loc[i, "our_prob"] = 100 * float(p[0])  # unrounded; the page formats it to one decimal
        df.loc[i, "elo"] = round(float(rating[0]))
    return df, params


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
