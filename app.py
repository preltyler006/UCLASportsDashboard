"""
UCLA sports dashboard.  Run:  pip install -r requirements.txt  &&  streamlit run app.py
Reads data/ucla_games.csv produced by scrapers/scrape_ucla.py.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

import theme

SPORT_NAMES = {"football": "Football", "mbb": "Men's Basketball", "wbb": "Women's Basketball"}
SPORT_ICONS = {"football": "football", "mbb": "basketball", "wbb": "basketball"}

st.set_page_config(page_title="UCLA Bruins Dashboard", page_icon="🐻", layout="wide")
st.markdown(theme.CSS, unsafe_allow_html=True)

df = pd.read_csv(Path(__file__).parent / "data" / "ucla_games.csv", dtype=str).fillna("")
df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert("America/Los_Angeles")

seasons = sorted(df["season"].unique(), reverse=True)

with st.container(key="nav"):
    logo_col, nav_col = st.columns([1, 4], vertical_alignment="center")
    logo_col.markdown(theme.brand(), unsafe_allow_html=True)
    with nav_col:
        season = st.pills("Academic year", seasons, default=seasons[0], label_visibility="collapsed") or seasons[0]
sdf = df[df["season"] == season]
st.markdown(theme.hero(season, SPORT_NAMES.values()), unsafe_allow_html=True)


def record(g):
    w, l, t = [(g["result"] == r).sum() for r in ("W", "L", "T")]
    left = (g["result"] == "").sum()
    text = f"{w}-{l}" + (f"-{t}" if t else "")
    return text, ("Season complete" if not left else f"{left} game{'s' if left != 1 else ''} to play")


cards = "".join(theme.record_card(name, *record(sdf[sdf["sport"] == key]), icon=SPORT_ICONS[key])
                for key, name in SPORT_NAMES.items())
st.markdown(f'<div class="records">{cards}</div>', unsafe_allow_html=True)

def logo(r):
    return theme.team_logo(r["opponent_id"], r["opponent"])


def results_html(played, label_all):
    """Played games, newest first, so postseason games lead and the regular season follows."""
    out = []
    has_post = (played["type"] == "Postseason").any()
    for phase, label in (("Postseason", "Postseason"), ("Regular", "Regular season")):
        p = played[played["type"] == phase]
        if p.empty:
            continue
        if has_post:
            out.append(f'<div class="section-label">{label}</div>')
        elif label_all:
            out.append('<div class="section-label">Results</div>')
        for _, r in p.iterrows():
            out.append(theme.game_row(
                r["date"].strftime("%a"), r["date"].strftime("%b %-d"), r["site"], r["opponent"], "",
                r["opp_record"], r["result"], f'{r["ucla_score"]}-{r["opp_score"]}', logo=logo(r)))
    return out


tabs = st.tabs(list(SPORT_NAMES.values()))
for tab, (key, name) in zip(tabs, SPORT_NAMES.items()):
    with tab:
        g = sdf[sdf["sport"] == key]
        if g.empty:
            st.write("No games found for this season.")
            continue
        played = g[g["result"] != ""].sort_values("date", ascending=False)
        upcoming = g[g["result"] == ""].sort_values("date")

        # The next game goes on top, the games after it go in the side column,
        # so the latest results stay near the top of the page during a season.
        main, side = [], ""
        if not upcoming.empty:
            n = upcoming.iloc[0]
            when = n["date"].strftime("%a, %b %-d · %-I:%M %p PT")
            days = (n["date"].normalize() - pd.Timestamp.now(tz="America/Los_Angeles").normalize()).days
            countdown = "Today" if days <= 0 else "Tomorrow" if days == 1 else f"In {days} days"
            main.append(theme.next_game(when, n["site"], n["opponent"], n["opp_record"], countdown, logo=logo(n)))
            later = [theme.upcoming_row(r["date"].strftime("%a"), r["date"].strftime("%b %-d"),
                                        r["site"], r["opponent"], logo=logo(r))
                     for _, r in upcoming.iloc[1:].iterrows()]
            side = theme.upcoming_list(later) if later else ""
        main += results_html(played, label_all=not upcoming.empty)
        st.markdown(theme.tab_layout("".join(main), side), unsafe_allow_html=True)

st.markdown('<div class="source">Data: ESPN public API. Opponent records are each team\'s overall record '
            'for that season (to date, for a season in progress).<br>'
            'Unofficial fan project. Not affiliated with, endorsed by, or sponsored by UCLA or UCLA Athletics.</div>',
            unsafe_allow_html=True)
