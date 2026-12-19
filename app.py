"""
UCLA sports dashboard.  Run:  pip install -r requirements.txt  &&  streamlit run app.py
Reads data/ucla_games.csv produced by scrapers/scrape_ucla.py.
"""
import json
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st

import forecast
import theme
from field_graphic import drawn_field, photo_field

SPORT_NAMES = {"football": "Football", "mbb": "Men's Basketball", "wbb": "Women's Basketball"}

# UCLA's NCAA team championships, all sports. Update after each new title.
# Source: UCLA Newsroom, Dec 7, 2026 (men's water polo title was the 128th).
NCAA_TEAM_TITLES = 128

SPORT_SHORT = {"football": "Football", "mbb": "Men's BB", "wbb": "Women's BB"}
GAME_HOURS = {"football": 3.5, "mbb": 2, "wbb": 2}  # calendar event length
LINKS = [("schedule", "All-sports schedule on uclabruins.com", "https://uclabruins.com/all-sports-schedule")]
ESPN_LEAGUE = {"football": "college-football", "mbb": "mens-college-basketball", "wbb": "womens-college-basketball"}
DATA = Path(__file__).parent / "data"
CONF_LOGOS = {"5"}  # ESPN conference ids with a logo in assets/logos/conf_<id>.png (5 = Big Ten)
UCLA_ID = "26"  # ESPN team id; its logo sits beside the opponent's on upcoming games in the strip
TZ = "America/Los_Angeles"

st.set_page_config(page_title="UCLA Bruins Dashboard", page_icon="🐻", layout="wide")
st.markdown(theme.CSS, unsafe_allow_html=True)


@st.cache_data
def with_forecast(games, league_stamp):
    """Our Elo forecast for every UCLA game (see forecast.py), fit on every Division I game in
    data/league_games.csv. Cached, so the grid search reruns only when the UCLA games change or the
    league file does (league_stamp is its modification time, a cheap stand-in for hashing 60k rows)."""
    league = pd.read_csv(DATA / "league_games.csv", dtype=str)
    d1 = pd.read_csv(DATA / "d1_teams.csv", dtype=str)
    return forecast.fit(games, league, d1)


df = pd.read_csv(DATA / "ucla_games.csv", dtype=str).fillna("")
df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert(TZ)
df, FORECAST_PARAMS = with_forecast(df, (DATA / "league_games.csv").stat().st_mtime)
teams = pd.read_csv(DATA / "teams.csv", dtype=str).fillna("")
ABBR = dict(zip(teams["team_id"], teams["abbreviation"]))
TEAM = teams.set_index("team_id")  # school name (location) and ESPN colors, for drawn fields

box_file = DATA / "boxscores.json"  # written by scrapers/scrape_boxscores.py, keyed by event_id
BOXES = json.loads(box_file.read_text()) if box_file.exists() else {}
news_file = DATA / "news.csv"  # written by scrapers/scrape_news.py
news = (pd.read_csv(news_file, dtype=str).fillna("") if news_file.exists()
        else pd.DataFrame(columns=["sport", "published", "title", "link"]))
seasons = sorted(df["season"].unique(), reverse=True)
played_all = df[df["result"] != ""].sort_values("date")
upcoming_all = df[df["result"] == ""].sort_values("date")


def logo(r):
    return theme.team_logo(r["opponent_id"], r["opponent"])


def short_name(r):
    """ESPN abbreviation (e.g. QUIN), or the school name without its mascot as a fallback."""
    return ABBR.get(r["opponent_id"]) or r["opponent"].rsplit(" ", 1)[0]


def espn_url(r):
    """ESPN game page (box score, or preview before tip-off), from the event_id the scraper saves."""
    return f'https://www.espn.com/{ESPN_LEAGUE[r["sport"]]}/game/_/gameId/{r["event_id"]}' if r["event_id"] else ""


def prefix(r):
    return {"Home": "vs", "Away": "at"}.get(r["site"], "vs")


def updated_label():
    """When the scraper last ran, from data/last_updated.txt (written by scrapers/scrape_ucla.py)."""
    f = DATA / "last_updated.txt"
    if not f.exists():
        return ""
    return pd.Timestamp(f.read_text().strip()).tz_convert(TZ).strftime("%b %-d")


def ics_uri(games):
    """All upcoming games as an iCalendar file, packed into a data: URI for a download link."""
    stamp = pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//UCLA Sports Dashboard//EN",
             "CALSCALE:GREGORIAN", "X-WR-CALNAME:UCLA Bruins games"]
    for _, r in games.iterrows():
        start = r["date"].tz_convert("UTC")
        end = start + pd.Timedelta(hours=GAME_HOURS[r["sport"]])
        summary = f'UCLA {SPORT_NAMES[r["sport"]]} {prefix(r)} {r["opponent"]}'
        lines += ["BEGIN:VEVENT",
                  f'UID:{r["sport"]}-{start:%Y%m%dT%H%M}-{r["opponent_id"]}@ucla-sports-dashboard',
                  f"DTSTAMP:{stamp}", f"DTSTART:{start:%Y%m%dT%H%M%SZ}", f"DTEND:{end:%Y%m%dT%H%M%SZ}",
                  "SUMMARY:" + summary.replace(",", "\\,").replace(";", "\\;"),
                  f'DESCRIPTION:{r["site"]} game', "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "data:text/calendar;charset=utf-8," + quote("\r\n".join(lines) + "\r\n")


# Scores strip: each sport's latest result and next game, oldest to newest left to right.
strip = []
for key in SPORT_NAMES:
    for frame, last in ((played_all, True), (upcoming_all, False)):
        g = frame[frame["sport"] == key]
        if g.empty:
            continue
        r = g.iloc[-1] if last else g.iloc[0]
        title = f'{SPORT_NAMES[key]} {prefix(r)} {r["opponent"]}, {r["date"]:%a %b %-d} (open on ESPN)'
        if last:
            card = theme.ticker_card(SPORT_SHORT[key], "Final", logo(r), short_name(r), prefix(r),
                                     result=r["result"], score=f'{r["ucla_score"]}-{r["opp_score"]}', title=title,
                                     href=espn_url(r))
        else:
            card = theme.ticker_card(SPORT_SHORT[key], "Next", logo(r), short_name(r), prefix(r),
                                     when=f'{r["date"]:%a %-I:%M %p}', title=title, href=espn_url(r),
                                     ucla_logo=theme.team_logo(UCLA_ID, "UCLA"))
        strip.append((r["date"], card))
st.markdown(theme.ticker([c for _, c in sorted(strip, key=lambda x: x[0])], updated_label()),
            unsafe_allow_html=True)

next_label = ""
if not upcoming_all.empty:
    n = upcoming_all.iloc[0]
    next_label = (f'{theme.escape(SPORT_SHORT[n["sport"]])} {prefix(n)} {theme.escape(short_name(n))}'
                  f'<span class="t">{n["date"]:%a %-I:%M %p}</span>')

with st.container(key="nav"):
    logo_col, nav_col, tools_col = st.columns([1, 1.2, 3], vertical_alignment="center")
    logo_col.markdown(theme.brand(), unsafe_allow_html=True)
    with nav_col:
        season = st.selectbox("Season", seasons, index=0, format_func=lambda s: f"{s} season",
                              label_visibility="collapsed", key="season")
    tools_col.markdown(theme.nav_tools(next_label, ics_uri(upcoming_all) if not upcoming_all.empty else "", LINKS,
                                       share_url=st.context.url or ""),
                       unsafe_allow_html=True)
sdf = df[df["season"] == season]
st.markdown(theme.hero(season, SPORT_NAMES.values(), titles=NCAA_TEAM_TITLES), unsafe_allow_html=True)


def host_field(r):
    """(svg, '') for the host's field drawn in its ESPN colors, used when no photo-built field exists.
    None when teams.csv has no colors for the host (the box score then keeps its CSS field)."""
    if r["opponent_id"] not in TEAM.index or not TEAM.at[r["opponent_id"], "color"]:
        return None
    t = TEAM.loc[r["opponent_id"]]
    logo_path = DATA.parent / "assets" / "logos" / f'{r["opponent_id"]}.png'
    return drawn_field(r["opponent_id"], t["location"] or short_name(r), t["color"], t["alt_color"], str(logo_path)), ""


def box_html(r):
    """Expandable box score for a played game, or '' when the box score scraper has none for it."""
    box = BOXES.get(r["event_id"])
    if not box:
        return ""
    field = art = None
    if r["sport"] == "football":  # whose turf: UCLA's at home, the opponent's away, nobody's at a neutral site
        conf = theme.team_logo(f'conf_{box["home_group"]}', "Conference") if box.get("home_group") in CONF_LOGOS else ""
        field = {"Home": (theme.team_logo(UCLA_ID, "UCLA"), "UCLA home field", conf),
                 "Away": (logo(r), f"{short_name(r)} home field", conf)}.get(r["site"], ("", "Neutral site", ""))
        if r["site"] == "Away":
            art = photo_field(r["opponent_id"]) or host_field(r)
    ours = "" if r["warmup"] else r["our_prob"]  # the first season only warms the ratings up
    pregame = ({"W": True, "L": False}.get(r["result"]), [("ESPN", r["win_prob"]), ("Our Elo", ours)])
    return theme.box_score(box, short_name(r), halves=r["sport"] == "mbb", href=espn_url(r), field=field,
                           photo_field=art, pregame=pregame)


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
                r["opp_record"], r["result"], f'{r["ucla_score"]}-{r["opp_score"]}', logo=logo(r),
                href=espn_url(r), detail=box_html(r)))
    return out


def record(results):
    """W-L, with ties added only when there are any, e.g. 10-3 or 6-5-1."""
    w, l, t = results.count("W"), results.count("L"), results.count("T")
    return f"{w}-{l}" + (f"-{t}" if t else "")


def season_html(g):
    """Record, streak, scoring averages, home/away/neutral records and the margin chart for one sport-season."""
    g = g.sort_values("date")
    done = g[g["result"] != ""]
    pts, opp = done["ucla_score"].astype(int), done["opp_score"].astype(int)
    results = done["result"].tolist()
    stats, splits = [], []
    if results:
        margin = (pts - opp).mean()
        stats = [("Record", record(results), False),
                 ("PPG", f"{pts.mean():.1f}", False),
                 ("Opp PPG", f"{opp.mean():.1f}", False),
                 ('<span class="opt">Avg </span>Margin', f"{margin:+.1f}".replace("-", "\u2212"), margin > 0)]
        # current streak: the last result and how many games in a row it has held
        run = next((i for i, r in enumerate(reversed(results)) if r != results[-1]), len(results))
        splits = [("Streak", f"{results[-1]}{run}", results[-1])]
        splits += [(site, record(done[done["site"] == site]["result"].tolist()), "")
                   for site in ("Home", "Away", "Neutral")]
    bars = []
    for _, r in g.iterrows():
        when = r["date"].strftime("%b %-d")
        if r["result"]:
            m = int(r["ucla_score"]) - int(r["opp_score"])
            title = f'{when} {prefix(r)} {r["opponent"]}: {r["result"]} {r["ucla_score"]}-{r["opp_score"]}'
        else:
            m, title = None, f'{when} {prefix(r)} {r["opponent"]} (upcoming)'
        bars.append(dict(margin=m, result=r["result"], title=title, href=espn_url(r), short=short_name(r), day=when))
    avg = float((pts - opp).mean()) if not done.empty else None
    # Name the opponent and date on the biggest win and the worst loss.
    played = [b for b in bars if b["margin"] is not None]
    if played:
        hi, lo = max(played, key=lambda b: b["margin"]), min(played, key=lambda b: b["margin"])
        if hi["margin"] > 0:
            hi["label"], hi["sub"] = hi["short"], hi["day"]
        if lo["margin"] < 0:
            lo["label"], lo["sub"] = lo["short"], lo["day"]
    return theme.season_panel(stats, splits, bars,
                              first=g["date"].iloc[0].strftime("%b %-d"), last=g["date"].iloc[-1].strftime("%b %-d"),
                              avg=avg)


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
            main.append(theme.next_game(when, n["site"], n["opponent"], n["opp_record"], countdown, logo=logo(n),
                                        href=espn_url(n), win_prob=n["win_prob"], our_prob=n["our_prob"]))
            later = [theme.upcoming_row(r["date"].strftime("%a"), r["date"].strftime("%b %-d"),
                                        r["site"], r["opponent"], logo=logo(r), href=espn_url(r),
                                        win_prob=r["win_prob"])
                     for _, r in upcoming.iloc[1:].iterrows()]
            side = theme.upcoming_list(later) if later else ""
        # How each forecast did on this season's games (the first season only warms the Elo rating up).
        check = forecast.scores(g)
        if check["ours"]["games"]:
            side += theme.forecast_check([("ESPN", check["espn"]["right"], check["espn"]["brier"]),
                                          ("Our Elo", check["ours"]["right"], check["ours"]["brier"])],
                                         check["ours"]["games"])
        # Headlines are today's news, so they only go with the current season.
        if season == seasons[0]:
            items = [(pd.Timestamp(r["published"]).tz_convert(TZ).strftime("%b %-d"), r["title"], r["link"])
                     for _, r in news[news["sport"] == key].head(5).iterrows()]
            side += theme.news_list(items) if items else ""
        main += results_html(played, label_all=not upcoming.empty)
        st.markdown(season_html(g) + theme.tab_layout("".join(main), side), unsafe_allow_html=True)

st.markdown('<div class="source">Data: ESPN public API. Opponent records are each team\'s overall record '
            'for that season (to date, for a season in progress). Win chances are ESPN\'s pregame matchup '
            'predictor (FPI for football, BPI for basketball) as of the last update, beside our own Elo model '
            '(every Division I team rated from every game since 2022-23; method in FORECAST.md).<br>'
            'Unofficial fan project. Not affiliated with, endorsed by, or sponsored by UCLA or UCLA Athletics.</div>',
            unsafe_allow_html=True)
