"""
UCLA sports dashboard.  Run:  pip install -r requirements.txt  &&  streamlit run app.py
Reads ucla_games.csv produced by scrape_ucla.py.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

import theme

SPORT_NAMES = {"football": "Football", "mbb": "Men's Basketball", "wbb": "Women's Basketball"}

st.set_page_config(page_title="UCLA Bruins Dashboard", page_icon="🐻", layout="wide")
st.markdown(theme.CSS, unsafe_allow_html=True)

df = pd.read_csv(Path(__file__).with_name("ucla_games.csv"), dtype=str).fillna("")
df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert("America/Los_Angeles")

seasons = sorted(df["season"].unique(), reverse=True)

with st.container(key="nav"):
    logo_col, nav_col = st.columns([1, 4], vertical_alignment="center")
    logo_col.markdown(theme.brand(), unsafe_allow_html=True)
    with nav_col:
        season = st.pills("Academic year", seasons, default=seasons[0], label_visibility="collapsed") or seasons[0]
sdf = df[df["season"] == season]
st.markdown(theme.hero(season, "UCLA Bruins · Football, Men's and Women's Basketball"), unsafe_allow_html=True)


def record(g):
    w, l, t = [(g["result"] == r).sum() for r in ("W", "L", "T")]
    left = (g["result"] == "").sum()
    text = f"{w}-{l}" + (f"-{t}" if t else "")
    return text, ("Season complete" if not left else f"{left} game{'s' if left != 1 else ''} to play")


cards = "".join(theme.record_card(name, *record(sdf[sdf["sport"] == key])) for key, name in SPORT_NAMES.items())
st.markdown(f'<div class="records">{cards}</div>', unsafe_allow_html=True)

tabs = st.tabs(list(SPORT_NAMES.values()))
for tab, (key, name) in zip(tabs, SPORT_NAMES.items()):
    with tab:
        g = sdf[sdf["sport"] == key].sort_values("date")
        if g.empty:
            st.write("No games found for this season.")
            continue
        out = []
        for phase in ("Regular", "Postseason"):
            p = g[g["type"] == phase]
            if p.empty:
                continue
            if phase == "Postseason":
                out.append('<div class="section-label">Postseason</div>')
            for _, r in p.iterrows():
                score = f'{r["ucla_score"]}-{r["opp_score"]}' if r["result"] else ""
                out.append(theme.game_row(
                    r["date"].strftime("%a"), r["date"].strftime("%b %-d"), r["site"],
                    r["opponent"], "", r["opp_record"], r["result"], score))
        st.markdown("".join(out), unsafe_allow_html=True)

st.markdown('<div class="source">Data: ESPN public API. Opponent records are each team\'s overall record '
            'for that season (to date, for a season in progress).<br>'
            'Unofficial fan project. Not affiliated with, endorsed by, or sponsored by UCLA or UCLA Athletics.</div>',
            unsafe_allow_html=True)
