"""
UCLA sports MVP dashboard.  Run:  pip install streamlit pandas  &&  streamlit run app.py
Reads ucla_games.csv produced by scrape_ucla.py.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

SPORT_NAMES = {"football": "Football", "mbb": "Men's Basketball", "wbb": "Women's Basketball"}

st.set_page_config(page_title="UCLA Sports", layout="wide")
df = pd.read_csv(Path(__file__).with_name("ucla_games.csv"), dtype=str).fillna("")
df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert("America/Los_Angeles")

seasons = sorted(df["season"].unique(), reverse=True)
season = st.sidebar.selectbox("Season (academic year)", seasons)
sdf = df[df["season"] == season]

st.title(f"UCLA Bruins · {season}")


cols = st.columns(len(SPORT_NAMES))
for col, (key, name) in zip(cols, SPORT_NAMES.items()):
    g = sdf[sdf["sport"] == key]
    w, l, t = [(g["result"] == r).sum() for r in ("W", "L", "T")]
    left = (g["result"] == "").sum()
    col.metric(name, f"{w}-{l}" + (f"-{t}" if t else ""),
               help=f"{left} games still to play" if left else "Season complete")

for key, name in SPORT_NAMES.items():
    g = sdf[sdf["sport"] == key].sort_values("date")
    if g.empty:
        continue
    st.subheader(name)
    show = pd.DataFrame({
        "Date": g["date"].dt.strftime("%a %b %-d"),
        "": g["site"].map({"Home": "vs", "Away": "at", "Neutral": "vs (N)"}),
        "Opponent": g["opponent"],
        "Opp. record": g["opp_record"],
        "Result": [f"{r} {u}-{o}" if r else "—" for r, u, o in zip(g["result"], g["ucla_score"], g["opp_score"])],
        "Type": g["type"],
    })
    st.dataframe(show, hide_index=True, use_container_width=True)

st.caption("Data: ESPN public API. Opponent records are each team's overall record for that season "
           "(to date, for a season in progress).")
