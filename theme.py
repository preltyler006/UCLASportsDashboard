"""Visual theme for the UCLA Sports dashboard.

Colors come from the UCLA brand guide (brand.ucla.edu). Layout and hover
behavior are inspired by uclabruins.com, ucla.edu and uclaclubsports.com:
flat surfaces, hairline borders, a short gold accent bar, and color-only
hover transitions of about 0.2s.
"""
import base64
import math
from html import escape
from pathlib import Path
from urllib.parse import quote

ASSETS = Path(__file__).with_name("assets")

BLUE = "#2774AE"
GOLD = "#FFD100"
DARKEST_BLUE = "#003B5C"
DARKER_BLUE = "#005587"
LIGHTER_BLUE = "#8BB8E8"
LIGHTEST_BLUE = "#DAEBFE"

FONT_FILES = [
    ("Inter", 400, "inter-latin-400-normal.woff2"),
    ("Inter", 600, "inter-latin-600-normal.woff2"),
    ("Inter", 700, "inter-latin-700-normal.woff2"),
    ("Inter", 800, "inter-latin-800-normal.woff2"),
    ("Barlow Condensed", 600, "barlow-condensed-latin-600-normal.woff2"),
    ("Barlow Condensed", 700, "barlow-condensed-latin-700-normal.woff2"),
]


def font_faces():
    """Embed the bundled OFL fonts (Inter, Barlow Condensed) so no external requests are needed."""
    css = []
    for family, weight, name in FONT_FILES:
        p = ASSETS / "fonts" / name
        if not p.exists():
            continue
        data = base64.b64encode(p.read_bytes()).decode()
        css.append(f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
                   f"font-display:swap;src:url(data:font/woff2;base64,{data}) format('woff2');}}")
    return "\n".join(css)


CSS_TEMPLATE = f"""
<style>
:root {{
  --blue: {BLUE}; --gold: {GOLD}; --navy: {DARKEST_BLUE};
  --deep: {DARKER_BLUE}; --sky: {LIGHTER_BLUE}; --mist: {LIGHTEST_BLUE};
  --line: #E5E5E5; --muted: #666666;
  --body: Inter, Helvetica, Arial, Roboto, sans-serif;
  --display: 'Barlow Condensed', Inter, Helvetica, Arial, sans-serif;
}}
html, body, [class*="css"], .stApp {{
  font-family: var(--body);
  color: var(--navy);
}}
.stApp *:not([data-testid="stIconMaterial"]):not([class*="material"]) {{ font-family: var(--body); }}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{ display: none; }}
header[data-testid="stHeader"] {{ background: transparent; height: 0; }}
[data-testid="stAppViewContainer"], .stApp {{ padding-top: 0; }}
/* Side margins are 0.75x of the original 1080px cap with 24px padding, at every width:
   margin = 0.75 * ((100vw - 1080px) / 2 + 24px) solves to a width cap of 25vw + 810px with 18px padding. */
[data-testid="stMainBlockContainer"] {{ max-width: calc(25vw + 810px); padding: 0 18px 4rem !important; }}
/* 100vw counts the scrollbar on desktop, so the full-width layers can still poke out a few px.
   clip (unlike hidden) cuts that off without turning the element into a scroll container. */
.stApp, [data-testid="stMain"] {{ overflow-x: clip; }}

/* nav bar: logo left, seasons as nav links */
/* no negative top margin: the scores strip above already sits flush with the top of the page.
   z-index keeps the nav (and its share menu) above the banner that follows it. */
.st-key-nav {{ position: relative; isolation: isolate; z-index: 5; }}
.st-key-nav::before {{
  content: ""; position: absolute; z-index: -1; top: 0; bottom: 0; left: 50%; width: 100vw;
  transform: translateX(-50%); background: var(--blue); border-bottom: 4px solid var(--gold);
}}
.st-key-nav [data-testid="stHorizontalBlock"] {{ align-items: center; gap: 24px; min-height: 88px; }}
/* Streamlit gives markdown a -16px bottom margin, which would push the logo below the row's center line */
.st-key-nav [data-testid="stMarkdownContainer"] {{ margin-bottom: 0; }}
.brand {{ display: flex; align-items: center; min-width: 120px; }}
.brand img {{ max-width: none; }}
.brand img {{ height: 44px; width: auto; transition: transform .4s ease; }}
.brand img:hover {{ transform: scale(1.06); }}
.brand .label {{ color: #fff; font-weight: 700; font-size: 14px; letter-spacing: .1em; text-transform: uppercase; }}

/* scores strip above the nav: latest result and next game per sport */
.ticker {{ position: relative; isolation: isolate; margin-top: -1rem; display: flex; align-items: stretch; height: 64px; }}
.ticker::before {{
  content: ""; position: absolute; z-index: -1; top: 0; bottom: 0; left: 50%; width: 100vw;
  transform: translateX(-50%); background: #fff; border-bottom: 1px solid var(--line);
}}
/* the card row scrolls on its own (swipe on phones) so the page never gets wider */
.ticker .cards {{ display: flex; flex: 1; min-width: 0; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; }}
.ticker .cards::-webkit-scrollbar {{ display: none; }}
.tk {{
  flex: 1 0 176px; padding: 8px 12px; border-right: 1px solid var(--line); scroll-snap-align: start;
  display: flex; flex-direction: column; justify-content: center; gap: 5px; transition: background-color .2s ease;
}}
.tk:first-child {{ border-left: 1px solid var(--line); }}
.tk:hover {{ background: var(--mist); }}
a.tk, a.tk:hover, a.linked, a.linked:hover {{ color: var(--navy) !important; text-decoration: none !important; }}
a.linked {{ cursor: pointer; }}
a.linked:focus-visible {{ outline: 2px solid var(--blue); outline-offset: 2px; }}
a.next.linked:hover {{ border-color: var(--sky); box-shadow: 0 2px 6px rgba(0,0,0,.14); }}
a.tk:focus-visible {{ outline: 2px solid var(--blue); outline-offset: -2px; }}
.tk .top {{ display: flex; justify-content: space-between; gap: 8px; white-space: nowrap; font-size: 10px; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }}
.tk .top .nx {{ color: var(--blue); }}
.tk .row {{ display: flex; align-items: center; gap: 7px; }}
.tk .row .team-logo {{ width: 20px; height: 20px; }}
/* upcoming games: both teams' logos, centered */
.tk .matchup {{ display: flex; align-items: center; justify-content: center; gap: 12px; }}
.tk .matchup .team-logo {{ width: 26px; height: 26px; }}
.tk .matchup small {{ font-size: 11px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }}
.tk .ab {{ flex: 1; min-width: 0; font-family: var(--display) !important; font-size: 17px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.tk .ab small {{ font-family: var(--body) !important; font-size: 11px; font-weight: 600; color: var(--muted); margin-right: 3px; }}
.tk .rs {{ display: flex; align-items: center; gap: 4px; font-family: var(--display) !important; font-size: 17px; font-weight: 700; white-space: nowrap; }}
.tk .mb {{
  display: inline-grid; place-items: center; width: 18px; height: 18px; border-radius: 50%; flex: none;
  font-family: var(--body) !important; font-size: 10px; font-weight: 800; background: var(--blue); color: #fff; border: 1.5px solid var(--blue);
}}
.tk .mb.L {{ background: #fff; color: var(--blue); }}
.tk .mb.T {{ background: var(--sky); border-color: var(--sky); color: var(--navy); }}
.ticker .upd {{
  flex: none; display: flex; flex-direction: column; justify-content: center; align-items: flex-end; padding-left: 16px;
  font-size: 10px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: var(--muted);
}}
.ticker .upd b {{ font-size: 13px; letter-spacing: .01em; text-transform: none; color: var(--navy); }}

/* right side of the nav: next-game pill and icon links */
.navtools {{ display: flex; align-items: center; justify-content: flex-end; gap: 6px; }}
.nextpill {{
  display: flex; align-items: center; gap: 8px; margin-right: 10px; padding: 7px 14px;
  border: 1.5px solid var(--gold); border-radius: 999px; color: #fff; font-size: 13px; font-weight: 600; white-space: nowrap;
}}
.nextpill .k {{ font-size: 11px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: var(--gold); }}
.nextpill .t {{ color: var(--mist); font-weight: 400; }}
.navtools .navicon:focus-visible {{ outline: 2px dotted #fff; outline-offset: 2px; }}
.navtools .navicon {{
  width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; cursor: pointer;
  color: #fff !important; text-decoration: none; transition: background-color .4s ease;
}}
.navtools .navicon:hover, .share[open] > .navicon {{ background: rgba(255,255,255,.14); }}
.navtools .navicon svg {{ width: 22px; height: 22px; }}
.share {{ position: relative; }}
.share > summary {{ list-style: none; }}
.share > summary::-webkit-details-marker {{ display: none; }}
.share .menu {{
  position: absolute; right: 0; top: 48px; z-index: 10; min-width: 200px; padding: 6px;
  background: #fff; border-radius: 8px; box-shadow: 0 8px 24px rgba(0,0,0,.18);
}}
.share .menu .mh {{ padding: 8px 10px 6px; font-size: 10px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
.share .menu a {{
  display: flex; align-items: center; gap: 10px; padding: 10px; border-radius: 6px;
  font-size: 14px; font-weight: 600; color: var(--navy) !important; text-decoration: none !important;
}}
.share .menu a:hover {{ background: var(--mist); }}
.share .menu a svg {{ width: 18px; height: 18px; color: var(--blue); }}

/* hero */
/* The banner stays as wide as the content column. A ::before layer behind it paints the
   full-width gradient, the same trick the nav bar uses, so nothing makes the page wider. */
.hero {{ position: relative; isolation: isolate; margin-top: -1rem; padding: 40px 0 36px; color: #fff; }}
.hero::before {{
  content: ""; position: absolute; z-index: -1; top: 0; bottom: 0; left: 50%; width: 100vw;
  transform: translateX(-50%); background: linear-gradient(180deg, var(--deep) 0%, var(--blue) 100%);
}}
.hero .eyebrow {{
  font-size: 13px; font-weight: 700; letter-spacing: .12em;
  text-transform: uppercase; color: var(--gold); margin-bottom: 8px;
}}
.hero .title {{
  font-family: var(--display) !important; font-size: 72px; line-height: .95; font-weight: 700; letter-spacing: .01em; text-transform: uppercase;
  margin: 0; color: #fff; padding: 0;
}}
.hero .sub, .hero .sub * {{ font-family: var(--display) !important; }}
.hero .sub {{
  display: flex; flex-wrap: wrap; align-items: center; gap: 4px 14px; margin-top: 16px;
  font-size: 24px; font-weight: 600; letter-spacing: .04em;
  text-transform: uppercase; color: #fff;
}}
.hero .sub .dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--gold); }}

/* championship count on the right side of the banner */
.hero-in {{ display: flex; justify-content: space-between; align-items: center; gap: 32px; }}
.titles {{ text-align: right; flex: none; }}
.titles .icon {{ display: inline-block; width: 34px; height: 34px; color: var(--gold); margin-bottom: 2px; }}
.titles .icon svg {{ width: 100%; height: 100%; }}
.titles .num {{
  font-family: var(--display) !important; font-size: 104px; font-weight: 700; line-height: .9;
  color: var(--gold); letter-spacing: .01em; font-variant-numeric: tabular-nums;
}}
/* Count up from 0 on load. @property makes --n an animatable integer, and the counter prints it.
   The real number stays in the HTML for screen readers and for browsers without @property. */
@property --n {{ syntax: '<integer>'; initial-value: 0; inherits: false; }}
@supports (counter-reset: n 1) {{
  .titles .num.counting {{ font-size: 0; animation: count-up 1.6s cubic-bezier(.2, .7, .2, 1) both; counter-reset: n var(--n); }}
  .titles .num.counting::after {{ content: counter(n); font-size: 104px; }}
}}
@keyframes count-up {{ from {{ --n: 0; }} to {{ --n: var(--to); }} }}
@media (prefers-reduced-motion: reduce) {{ .titles .num.counting {{ animation: none; --n: var(--to); }} }}
.titles .lbl {{ font-size: 13px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: #fff; margin-top: 6px; }}
.titles .more {{
  display: flex; align-items: center; justify-content: flex-end; gap: 10px; margin-top: 6px;
  font-family: var(--display) !important; font-size: 20px; font-weight: 600; font-style: italic;
  letter-spacing: .04em; text-transform: uppercase; color: var(--gold);
}}
.titles .more::before {{ content: ""; width: 28px; height: 2px; background: var(--gold); }}

/* season picker: st.selectbox restyled as an outlined pill for the blue bar.
   Streamlit 1.68 builds it as div[role=group] > input[role=combobox] + button (the arrow). */
.st-key-season {{ width: 220px !important; }}
.st-key-season div[role="group"] {{
  min-height: 44px; padding: 0 6px 0 18px; background: transparent !important; cursor: pointer;
  border: 1.5px solid rgba(255,255,255,.55) !important; border-radius: 999px !important; box-shadow: none !important;
  transition: border-color .4s ease, background-color .4s ease;
}}
.st-key-season div[role="group"]:hover {{ border-color: #fff !important; background: rgba(255,255,255,.1) !important; }}
.st-key-season div[role="group"]:focus-within {{ border-color: var(--gold) !important; }}
.st-key-season input[role="combobox"] {{
  color: #fff !important; -webkit-text-fill-color: #fff; caret-color: transparent; cursor: pointer;
  font-size: 15px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase;
}}
.st-key-season button, .st-key-season button svg {{ color: #fff !important; fill: currentColor; }}
/* the open menu is rendered at the end of <body>, outside the nav */
[data-testid="stSelectboxVirtualDropdown"] [role="option"] {{ font-weight: 600; }}
[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] {{ color: var(--blue); }}

/* tabs */
/* Streamlit's tabs are react-aria elements: role="tablist" holding [data-testid="stTab"] */
[data-testid="stTabs"] [role="tablist"] {{ gap: 8px; border-bottom: 1px solid var(--line); margin-top: 24px; }}
[data-testid="stTab"] {{
  padding: 12px 16px; color: var(--muted); box-shadow: inset 0 -4px 0 transparent;
  transition: color .2s ease, background-color .2s ease, box-shadow .2s ease;
}}
[data-testid="stTab"] p {{ font-weight: 700; font-size: 15px; }}
[data-testid="stTab"]:hover {{ color: var(--blue); background: var(--mist); }}
[data-testid="stTab"][aria-selected="true"] {{ color: var(--blue); box-shadow: inset 0 -4px 0 var(--gold); }}

/* game rows */
.game {{
  display: grid; grid-template-columns: 28px 96px 1fr 124px 140px;
  align-items: stretch; border: 1px solid var(--line); border-radius: 6px;
  overflow: hidden; margin: 12px 0; background: #fff;
  transition: background-color .2s ease, border-color .2s ease;
}}
.game:hover {{ background: var(--mist); border-color: var(--sky); }}
.game > div + div {{ border-left: 1px solid var(--line); }}
.game .side, .next .side {{
  display: flex; align-items: center; justify-content: center;
  writing-mode: vertical-rl; transform: rotate(180deg);
  font-size: 10px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase;
  background: var(--blue); color: #fff; border: 0;
}}
.game .side.away, .next .side.away {{ background: var(--gold); color: var(--navy); }}
.game .side.neutral, .next .side.neutral {{ background: var(--navy); color: #fff; }}
.game .when {{ padding: 14px 16px; }}
.game .when .dow {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; }}
.game .when .day {{ font-family: var(--display) !important; font-size: 22px; font-weight: 700; letter-spacing: .02em; }}
.game .who {{ padding: 14px 20px; display: flex; align-items: center; gap: 14px; }}
.game .who .names {{ display: flex; flex-direction: column; justify-content: center; min-width: 0; }}
.team-logo {{ width: 40px; height: 40px; object-fit: contain; flex: none; }}
.game .who .opp {{ font-family: var(--display) !important; font-size: 24px; font-weight: 600; letter-spacing: .01em; }}
.game .who .tag {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
.game .rec {{ padding: 14px 16px; display: flex; flex-direction: column; justify-content: center; }}
.game .rec .k {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }}
.game .rec .v {{ font-size: 16px; font-weight: 700; }}
.game .res {{ padding: 14px 16px; display: flex; align-items: center; gap: 12px; }}
.badge {{
  flex: none; display: inline-grid; place-items: center; width: 30px; height: 30px; border-radius: 50%;
  font-size: 13px; font-weight: 800; background: var(--blue); color: #fff; border: 2px solid var(--blue);
}}
.badge.L {{ background: #fff; color: var(--blue); }}
.badge.T {{ background: var(--sky); color: var(--navy); border-color: var(--sky); }}
.score {{ font-family: var(--display) !important; font-size: 26px; font-weight: 700; white-space: nowrap; }}
.upcoming {{ font-size: 14px; color: var(--muted); font-weight: 700; }}
.section-label {{
  font-size: 12px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase;
  color: var(--navy); margin: 28px 0 4px;
}}
/* tab body: results on the left, later upcoming games in a narrow column on the right */
.tab-layout {{ display: grid; grid-template-columns: minmax(0, 1fr) 280px; gap: 32px; align-items: start; }}
.tab-layout.solo {{ grid-template-columns: minmax(0, 1fr); }}
.tab-layout .main {{ min-width: 0; }}
.tab-layout .upcoming-col {{ position: sticky; top: 16px; min-width: 0; }}

/* season panel: scoring stats, home/away splits and a margin-by-game chart, above each tab's games */
.season {{
  display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); margin: 20px 0 4px;
  border: 1px solid var(--line); border-radius: 6px; background: #fff;
}}
.season > div {{ padding: 18px 22px; min-width: 0; }}
.season > div + div {{ border-left: 1px solid var(--line); }}
/* stats pinned to the top (level with the chart title), records to the bottom (level with the chart's dates) */
.season > div:first-child {{ display: grid; grid-template-rows: 1fr auto 1fr; align-items: center; padding-top: 0; padding-bottom: 0; }}
.season .rule {{ border-top: 1px solid var(--line); }}
.season .k {{ font-size: 11px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }}
/* two rows of three equal boxes, each centered; the top and bottom halves center themselves separately */
.season .stats, .season .splits {{ display: grid; grid-template-columns: repeat(var(--n, 3), minmax(0, 1fr)); padding: 16px 0; text-align: center; }}
.season .splits .v.W {{ color: var(--blue); }}
.season .v {{ white-space: nowrap; }}
.season .k .opt {{ display: inline; }}
.season .stats > div + div, .season .splits > div + div {{ border-left: 1px solid var(--line); }}
.season .stats > div, .season .splits > div {{ padding: 0 8px; min-width: 0; }}
.season .stat .v {{ font-family: var(--display) !important; font-size: 34px; font-weight: 700; line-height: 1.05; color: var(--navy); }}
.season .stat .v.pos {{ color: var(--blue); }}
.season .splits .v {{ font-family: var(--display) !important; font-size: 22px; font-weight: 700; line-height: 1.1; color: var(--navy); }}
/* each game is a column: wins grow up from the center line, losses hang below it */
.plot {{ display: flex; gap: 6px; margin-top: 12px; padding: 26px 0; }}
/* y axis: biggest win at the top, 0 at the center line, biggest loss at the bottom */
.yaxis {{
  position: relative; width: 30px; flex: none; border-right: 1px solid #C8C8C8;
  font-size: 10px; font-weight: 600; color: #A3A3A3; font-variant-numeric: tabular-nums;
}}
.yaxis span {{ position: absolute; right: 8px; transform: translateY(-50%); line-height: 1; white-space: nowrap; }}
.yaxis span::after {{ content: ""; position: absolute; right: -8px; top: 50%; width: 5px; border-top: 1px solid #C8C8C8; }}
.margins {{ flex: 1; min-width: 0; display: flex; gap: 3px; height: 104px; position: relative; }}
.margins::before {{ content: ""; position: absolute; left: 0; right: 0; top: var(--axis, 50%); border-top: 1px solid var(--line); }}
.margins .g {{ flex: 1 1 0; min-width: 2px; display: flex; flex-direction: column; position: relative; }}
.margins .g > i {{ display: flex; min-height: 0; }}
.margins .g > i:first-child {{ flex: var(--up, 1) 1 0; align-items: flex-end; }}
.margins .g > i:last-child {{ flex: var(--down, 1) 1 0; align-items: flex-start; }}
.margins .g b {{ display: block; width: 100%; border-radius: 3px 3px 0 0; background: var(--blue); transition: background-color .2s ease; }}
.margins .g.L b {{ border-radius: 0 0 3px 3px; background: #fff; box-shadow: inset 0 0 0 1.5px var(--blue); }}
/* opponent names on the biggest win (above its bar) and the worst loss (below it) */
.margins .g b {{ position: relative; }}
.margins .g em {{
  position: absolute; left: 50%; bottom: 100%; transform: translateX(-50%); margin-bottom: 3px; text-align: center;
  font-style: normal; font-size: 10px; font-weight: 700; color: #8A8A8A; white-space: nowrap; line-height: 1;
}}
.margins .g em small {{ display: block; margin-top: 2px; font-size: 9px; font-weight: 600; color: #A3A3A3; }}
.margins .g.L em {{ bottom: auto; top: 100%; margin: 3px 0 0; }}
.margins .g.T b {{ background: var(--sky); height: 3px !important; }}
.margins .g.U::after {{ content: ""; position: absolute; left: 50%; top: var(--axis, 50%); width: 4px; height: 4px; margin: -2px 0 0 -2px; border-radius: 50%; background: var(--sky); }}
.margins a.g:hover b {{ background: var(--deep); }}
.margins a.g.L:hover b {{ background: var(--mist); }}
.margins a.g:focus-visible {{ outline: 2px dotted var(--blue); outline-offset: 2px; }}
.chart-foot {{ display: flex; justify-content: space-between; margin: 2px 0 0 36px; font-size: 11px; color: #A3A3A3; }}
/* season average margin: a dashed gold line across the bars */
.margins .avg {{ position: absolute; left: 0; right: 0; border-top: 1.5px dashed var(--gold); pointer-events: none; z-index: 1; }}

/* expandable game: the row is the <summary> of a <details>; opening it shows the box score */
.gx {{ border: 1px solid var(--line); border-radius: 6px; overflow: hidden; margin: 12px 0; background: #fff; transition: border-color .2s ease; }}
.gx:hover, .gx[open] {{ border-color: var(--sky); }}
.gx > summary.game {{ border: 0; border-radius: 0; margin: 0; cursor: pointer; list-style: none; }}
.gx > summary.game::-webkit-details-marker {{ display: none; }}
.gx > summary.game:focus-visible {{ outline: 2px solid var(--blue); outline-offset: -2px; }}
.gx[open] > summary.game {{ background: var(--mist); }}
.game .res .chev {{ margin-left: auto; width: 16px; height: 16px; color: var(--muted); transition: transform .2s ease; flex: none; }}
.gx[open] .game .res .chev {{ transform: rotate(180deg); color: var(--blue); }}
.box {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px 32px; padding: 18px 22px 16px; border-top: 1px solid var(--line); }}
.box .bk {{ font-size: 11px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); margin-bottom: 8px; }}
.box table.ls {{ border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; margin-bottom: 18px; border: 0 !important; }}
.box .ls tr, .box .ls th, .box .ls td {{ border: 0 !important; background: transparent !important; }}
.box .ls th {{ font-size: 10px; font-weight: 700; color: #A3A3A3; text-align: center; padding: 0 4px 4px; }}
.box .ls td {{ font-size: 14px; text-align: center; padding: 5px 4px; border-top: 1px solid var(--line) !important; color: var(--navy); }}
.box .ls td:first-child, .box .ls th:first-child {{ text-align: left; padding-left: 0; font-weight: 800; font-size: 12px; letter-spacing: .04em; }}
.box .ls td:last-child {{ font-family: var(--display) !important; font-weight: 700; font-size: 17px; }}
.box .ls tr.won td:last-child {{ color: var(--blue); }}  /* UCLA's total, when UCLA won */
.box .ld {{ display: grid; grid-template-columns: 64px minmax(0, 1fr) minmax(0, 1fr); gap: 10px; padding: 7px 0; border-top: 1px solid var(--line); font-size: 13px; }}
.box .ld .cat {{ white-space: nowrap; font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); padding-top: 2px; }}
.box .ld b {{ display: block; color: var(--navy); font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.box .ld span {{ display: block; color: var(--muted); font-size: 12px; }}
.box .ld.head {{ border: 0; padding: 0 0 2px; }}
.box .ld .who {{ font-size: 10px; font-weight: 800; letter-spacing: .08em; color: #A3A3A3; }}
.box .st-head {{ display: flex; justify-content: space-between; font-size: 11px; font-weight: 800; letter-spacing: .08em; padding-bottom: 6px; }}
.box .st-head .u {{ color: var(--blue); }}
.box .st-head .o {{ color: #9A9A9A; }}
.box .pre {{ grid-column: 1 / -1; display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 18px; font-size: 12px; color: var(--muted); }}
.box .pre .k {{ font-size: 10px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; }}
.box .pre b {{ font-family: var(--display) !important; font-size: 15px; font-weight: 700; color: var(--navy); }}
/* favored the winner: a gold underline, so a correctly low UCLA number doesn't read as good news */
.box .pre .hit {{ box-shadow: inset 0 -3px 0 var(--gold); }}
/* shooting / third-down rings: a conic gradient filled to --p percent, hollowed out in the middle */
.box .rings {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(0, 1fr)); gap: 8px; padding: 10px 0 14px; border-top: 1px solid var(--line); }}
.box .rp {{ text-align: center; }}
.box .rl {{ font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin-bottom: 6px; }}
.box .rr {{ display: flex; justify-content: center; gap: 10px; }}
.box .ring {{
  --c: var(--blue); width: 54px; height: 54px; border-radius: 50%; margin: 0 auto; display: grid; place-items: center;
  background: radial-gradient(closest-side, #fff 76%, transparent 78%), conic-gradient(var(--c) calc(var(--p) * 1%), var(--mist) 0);
}}
.box .ring.o {{ --c: #B5B5B5; background: radial-gradient(closest-side, #fff 76%, transparent 78%), conic-gradient(var(--c) calc(var(--p) * 1%), #EFEFEF 0); }}
.box .ring b {{ font-family: var(--display) !important; font-size: 17px; font-weight: 700; color: var(--navy); line-height: 1; }}
.box .ring b small {{ font-size: 10px; margin-left: 1px; }}
.box .ra {{ font-size: 10px; color: #A3A3A3; margin-top: 3px; font-variant-numeric: tabular-nums; }}
/* mirrored bars: UCLA grows left from the center, the opponent right */
.box .mb {{ padding: 6px 0 7px; border-top: 1px solid var(--line); }}
.box .ml {{ font-size: 11px; color: var(--muted); text-align: center; margin-bottom: 3px; }}
.box .mr {{ display: grid; grid-template-columns: 56px 1fr 1fr 56px; align-items: center; gap: 6px; }}
.box .mr b {{ font-family: var(--display) !important; font-size: 17px; font-weight: 700; color: var(--navy); font-variant-numeric: tabular-nums; white-space: nowrap; }}
.box .mr b:last-child {{ text-align: right; }}
.box .mr .t {{ height: 8px; display: flex; }}
.box .mr .t.u {{ justify-content: flex-end; }}
.box .mr .t i {{ display: block; height: 100%; border-radius: 4px; transform-origin: left; }}
.box .mr .t.u i {{ background: var(--blue); transform-origin: right; }}
.box .mr .t.o i {{ background: #C4C4C4; }}
@keyframes grow {{ from {{ transform: scaleX(0); }} }}
.gx[open] .box .mr .t i {{ animation: grow .6s cubic-bezier(.2, .8, .2, 1) .15s both; }}
/* rings fill from 0 to their percentage; @property makes --p animatable */
@property --p {{ syntax: '<number>'; initial-value: 0; inherits: true; }}
@keyframes fill-ring {{ from {{ --p: 0; }} }}
.gx[open] .box .ring {{ animation: fill-ring .8s cubic-bezier(.2, .8, .2, 1) .15s both; }}
/* football: a small field with the home team's logo at midfield (blank at a neutral site) */
.box .field {{
  position: relative; height: 96px; border-radius: 6px; margin-bottom: 16px; overflow: hidden;
  background:
    linear-gradient(90deg, #2E6B3A 0 8.33%, transparent 8.33% 91.67%, #2E6B3A 91.67%),
    repeating-linear-gradient(90deg, transparent 0 calc(8.33% - 1px), rgba(255,255,255,.55) calc(8.33% - 1px) 8.33%),
    repeating-linear-gradient(90deg, #3C8A4A 0 8.33%, #368040 8.33% 16.67%);
  box-shadow: inset 0 0 0 2px rgba(255,255,255,.7);
}}
.box .field::before, .box .field::after {{
  content: ""; position: absolute; left: 8.33%; right: 8.33%; height: 6px;
  background: repeating-linear-gradient(90deg, rgba(255,255,255,.7) 0 1px, transparent 1px 1.67%);
}}
.box .field::before {{ top: 30%; }}
.box .field::after {{ bottom: 30%; }}
.box .field .mid {{
  position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); width: 52px; height: 52px; border-radius: 50%;
  background: #fff; display: grid; place-items: center; box-shadow: 0 1px 4px rgba(0,0,0,.25); z-index: 1;
}}
.box .field .mid .team-logo {{ width: 36px; height: 36px; }}
.box .field .paint {{ position: absolute; top: 50%; transform: translate(-50%, -50%); z-index: 1; filter: drop-shadow(0 1px 1px rgba(0,0,0,.3)); }}
.box .field .paint.l {{ left: 29%; }}
.box .field .paint.r {{ left: 71%; }}
.box .field .paint .team-logo {{ width: 30px; height: 30px; opacity: .92; }}
.box .field .tag {{
  position: absolute; left: 50%; bottom: 6px; transform: translateX(-50%); z-index: 1; white-space: nowrap;
  font-size: 9px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: #fff; text-shadow: 0 1px 2px rgba(0,0,0,.4);
}}
.box .field.neutral .tag {{ bottom: auto; top: 50%; transform: translate(-50%, -50%); font-size: 11px; }}
/* photo-built field (tools/field_from_photo.py) in place of the CSS one, its photo credit small in the corner */
.box .field-art {{ position: relative; margin-bottom: 12px; border-radius: 6px; overflow: hidden; line-height: 0; }}
.box .field-art svg {{ max-width: none !important; }}
.box .field-art .credit {{
  position: absolute; right: 4px; bottom: 3px; max-width: 70%; padding: 1px 5px; border-radius: 3px;
  font-size: 9px; line-height: 1.4; color: rgba(255,255,255,.85); background: rgba(0,0,0,.35);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.box .more {{ grid-column: 1 / -1; justify-self: end; font-size: 12px; font-weight: 700; }}
.box a.more, .box a.more:hover {{ color: var(--blue) !important; text-decoration: none !important; }}
.box a.more:hover {{ text-decoration: underline !important; }}

/* opening a game: the panel's height grows from 0 (where the browser can animate to auto),
   and its two halves slide up and fade in one after the other */
:root {{ interpolate-size: allow-keywords; }}
.gx::details-content {{
  block-size: 0; overflow: clip;
  transition: block-size .38s cubic-bezier(.2, .8, .2, 1), content-visibility .38s allow-discrete;
}}
.gx[open]::details-content {{ block-size: auto; }}
@keyframes whoosh {{ from {{ opacity: 0; transform: translateY(-14px); }} to {{ opacity: 1; transform: none; }} }}
.gx[open] .box > * {{ animation: whoosh .42s cubic-bezier(.2, .8, .2, 1) both; }}
.gx[open] .box > *:nth-child(2) {{ animation-delay: .07s; }}
.gx[open] .box > *:nth-child(3) {{ animation-delay: .14s; }}
.gx > summary.game {{ transition: background-color .2s ease, transform .12s ease; }}
.gx > summary.game:active {{ transform: scale(.995); }}
@media (prefers-reduced-motion: reduce) {{
  .gx::details-content {{ transition: none; }}
  .gx[open] .box > * {{ animation: none; }}
}}

/* featured next game */
.next {{
  /* same last two columns as .game rows, so the record and countdown line up with the results below */
  display: grid; grid-template-columns: 28px minmax(0, 1fr) 124px 140px; margin: 20px 0 8px;
  border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: #fff;
  box-shadow: 0 1px 3px rgba(0,0,0,.08);
}}
.next .body {{ padding: 18px 22px; display: flex; align-items: center; gap: 18px; min-width: 0; }}
.next .team-logo {{ width: 56px; height: 56px; }}
.next .k {{ font-size: 11px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--blue); }}
.next .opp {{ font-family: var(--display) !important; font-size: 30px; font-weight: 700; line-height: 1.1; }}
.next .when {{ font-size: 14px; color: var(--muted); margin-top: 2px; }}
/* pregame win probabilities, ESPN's and our Elo model's: a thin meter and the percentage each */
.wps {{ display: flex; flex-wrap: wrap; gap: 4px 28px; margin-top: 10px; }}
.wp {{ margin-top: 0; }}
.wp .lbl {{ font-size: 10px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
.wp .row {{ display: flex; align-items: center; gap: 10px; margin-top: 3px; }}
.wp .meter {{ width: 120px; height: 6px; border-radius: 3px; background: var(--mist); overflow: hidden; flex: none; }}
.wp .meter > div {{ height: 100%; border-radius: 3px; background: linear-gradient(90deg, var(--blue), var(--sky)); }}
.wp b {{ font-family: var(--display) !important; font-size: 18px; font-weight: 700; color: var(--blue); letter-spacing: .01em; }}
.wp.ours .meter > div {{ background: linear-gradient(90deg, var(--gold), #FFE580); }}
.wp.ours b {{ color: var(--navy); }}
.next .rec, .next .count {{ padding: 14px 16px; display: flex; flex-direction: column; justify-content: center; border-left: 1px solid var(--line); }}
.next .k2 {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }}
.next .rec .v {{ font-size: 16px; font-weight: 700; }}
.next .count .v {{ font-family: var(--display) !important; font-size: 24px; font-weight: 700; color: var(--blue); line-height: 1.1; }}

/* compact upcoming list */
.up-head {{ display: flex; justify-content: space-between; align-items: baseline; margin: 28px 0 8px; }}
.up-head .n {{ font-size: 12px; color: var(--muted); }}
.up-list {{ border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: #fff; }}
/* latest headlines, under the upcoming list */
.news {{ display: block; padding: 10px 12px; border-left: 4px solid var(--mist); transition: background-color .2s ease, border-color .2s ease; }}
.news + .news {{ border-top: 1px solid var(--line); }}
.news:hover {{ background: var(--mist); border-left-color: var(--blue); }}
.news .d {{ font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }}
.news .t {{
  font-size: 14px; font-weight: 600; line-height: 1.35; color: var(--navy); margin-top: 2px;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}}
a.news, a.news:hover {{ color: var(--navy) !important; text-decoration: none !important; }}
a.news:focus-visible {{ outline: 2px dotted var(--blue); outline-offset: -2px; }}
/* forecast check: how ESPN and our Elo model did on this season's games */
.fc {{ width: 100%; border-collapse: collapse; border: 0 !important; margin: 0 !important; font-variant-numeric: tabular-nums; }}
.fc tr, .fc th, .fc td {{ border: 0 !important; background: transparent !important; }}
.fc th {{ font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); text-align: right; padding: 10px 12px 4px; }}
.fc th:first-child, .fc td:first-child {{ text-align: left; }}
.fc td {{ padding: 8px 12px; border-top: 1px solid var(--line) !important; text-align: right; color: var(--navy); font-size: 14px; }}
.fc td:first-child {{ font-weight: 700; font-size: 13px; }}
.fc td b {{ font-family: var(--display) !important; font-size: 17px; font-weight: 700; }}
.fc td.best b {{ color: var(--blue); }}
.fc-note {{ padding: 8px 12px 10px; border-top: 1px solid var(--line); font-size: 11px; line-height: 1.4; color: var(--muted); }}
.up {{
  display: grid; grid-template-columns: 52px 1fr auto; align-items: center; gap: 10px;
  padding: 9px 12px 9px 10px; border-left: 4px solid var(--blue); transition: background-color .2s ease;
}}
.up + .up {{ border-top: 1px solid var(--line); }}
.up:hover {{ background: var(--mist); }}
.up.away {{ border-left-color: var(--gold); }}
.up.neutral {{ border-left-color: var(--navy); }}
.up .d {{ line-height: 1.1; }}
.up .d .dow {{ font-size: 10px; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; }}
.up .d .day {{ font-family: var(--display) !important; font-size: 17px; font-weight: 700; }}
.up .o {{ display: flex; align-items: center; gap: 8px; min-width: 0; }}
.up .o .team-logo {{ width: 22px; height: 22px; }}
.up .o span {{ font-family: var(--display) !important; font-size: 16px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.up .s {{ font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); text-align: right; line-height: 1.2; }}
.up .s b {{ display: block; font-family: var(--display) !important; font-size: 15px; letter-spacing: .01em; color: var(--blue); }}

.source {{ margin-top: 48px; padding-top: 16px; border-top: 1px solid var(--line); font-size: 12px; color: var(--muted); }}

@media (max-width: 760px) {{
  .hero .title {{ font-size: 48px; }}
  .hero-in {{ align-items: center; gap: 32px; }}
  .titles {{ max-width: 150px; padding-right: 14px; text-align: center; }}
  .titles .more {{ justify-content: center; }}
  .titles .icon {{ width: 24px; height: 24px; }}
  .titles .num, .titles .num.counting::after {{ font-size: 64px; }}
  .titles .num.counting {{ font-size: 0; }}
  .titles .lbl {{ font-size: 11px; letter-spacing: .1em; line-height: 1.35; }}
  .titles .more {{ font-size: 15px; }}
  .titles .more::before {{ width: 18px; }}
  .hero .sub {{ flex-direction: column; align-items: flex-start; gap: 2px; font-size: 20px; }}
  .hero .sub .dot {{ display: none; }}
  .st-key-nav [data-testid="stHorizontalBlock"] {{ gap: 0; }}
  .st-key-nav [data-testid="stColumn"]:nth-child(-n+2) {{ flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }}
  .st-key-nav [data-testid="stColumn"]:nth-child(3) {{ flex: 1 1 0 !important; width: auto !important; min-width: 0 !important; }}
  .brand {{ height: 76px; }}
  .game {{ grid-template-columns: 24px 1fr 128px; }}
  .game .res {{ padding: 14px 12px; gap: 8px; }}
  .score {{ font-size: 22px; }}
  .tab-layout {{ grid-template-columns: minmax(0, 1fr); gap: 0; }}
  .season {{ grid-template-columns: minmax(0, 1fr); }}
  .season > div + div {{ border-left: 0; border-top: 1px solid var(--line); }}
  .season > div {{ padding: 16px; }}
  .season > div:first-child {{ padding: 0 16px; }}
  .season .stat .v {{ font-size: 28px; }}
  .tab-layout .upcoming-col {{ position: static; }}
  .next {{ grid-template-columns: 24px minmax(0, 1fr) 128px; }}
  .next .count {{ padding: 14px 12px; }}
  .next .rec {{ display: none; }}
  .next .body {{ padding: 14px 16px; gap: 14px; }}
  .next .team-logo {{ width: 44px; height: 44px; }}
  .next .opp {{ font-size: 24px; }}
  .wp .meter {{ width: 56px; }}
  .wp {{ margin-top: 8px; }}
  .game .rec {{ display: none; }}
  .game .when {{ display: none; }}
  .box {{ grid-template-columns: minmax(0, 1fr); padding: 14px 14px 12px; gap: 6px; }}
  .box .ld {{ grid-template-columns: 68px minmax(0, 1fr) minmax(0, 1fr); }}
  .box .pre {{ padding-bottom: 10px; border-bottom: 1px solid var(--line); margin-bottom: 6px; }}
}}
@media (max-width: 1100px) {{ .nextpill {{ display: none; }} }}
/* below ~1400px not every card fits: fade the right edge so the row reads as scrollable */
@media (max-width: 1400px) {{
  .ticker .cards {{ -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 40px), transparent);
                    mask-image: linear-gradient(to right, #000 calc(100% - 40px), transparent); }}
}}
/* Streamlit stacks columns below 640px: center the logo, season menu and icons once they sit on separate rows.
   Each element's stElementContainer shrinks to fit, so center those wrappers inside the column. */
@media (max-width: 640px) {{
  /* logo and season menu share the first row, the icons sit centered below */
  .st-key-nav [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap; justify-content: center; column-gap: 16px; min-height: 0; padding-top: 12px; }}
  .st-key-nav [data-testid="stColumn"]:nth-child(3) {{ flex: 1 0 100% !important; }}
  .st-key-nav .brand {{ height: auto; min-width: 0; }}
  .st-key-nav .brand img {{ height: 38px; }}
  .st-key-season {{ width: 190px !important; }}
  .st-key-season div[role="group"] {{ padding-left: 14px; }}
  .st-key-season input[role="combobox"] {{ font-size: 13px; }}
  .st-key-nav [data-testid="stVerticalBlock"] {{ align-items: center; }}
  .navtools {{ justify-content: center; padding-bottom: 6px; }}
  .ticker {{ height: 58px; }}
  .tk {{ flex-basis: 168px; padding: 6px 10px; }}
}}
/* small phones */
@media (max-width: 440px) {{
  .ticker .upd {{ display: none; }}
  .season .stats .k, .season .splits .k {{ font-size: 10px; letter-spacing: .06em; white-space: nowrap; }}
  .season .k .opt {{ display: none; }}
  .season .stat .v {{ font-size: 24px; }}
  .season .splits .v {{ font-size: 20px; }}
  .season .stats > div, .season .splits > div {{ padding: 0 4px; }}
  [data-testid="stTabs"] [role="tablist"] {{ gap: 12px; }}
  [data-testid="stTab"] {{ padding: 12px 0; }}
  [data-testid="stTab"]:hover {{ background: transparent; }}
  [data-testid="stTab"] p {{ font-size: 13px; }}
}}
@media (max-width: 360px) {{
  .st-key-nav [data-testid="stHorizontalBlock"] {{ column-gap: 10px; }}
  .st-key-nav .brand img {{ height: 30px; }}
  .st-key-season {{ width: 178px !important; }}
  .st-key-season div[role="group"] {{ padding-left: 10px; }}
  .st-key-season input[role="combobox"] {{ font-size: 12px; letter-spacing: .02em; }}
  .next {{ grid-template-columns: 20px minmax(0, 1fr) 100px; }}
  .next .body {{ padding: 12px; gap: 10px; }}
  .next .team-logo {{ width: 34px; height: 34px; }}
  .next .count {{ padding: 12px 10px; }}
  .hero .eyebrow {{ font-size: 10px; letter-spacing: .12em; white-space: nowrap; }}
  .hero .title {{ font-size: 40px; }}
  .hero .sub {{ font-size: 16px; }}
  .hero-in {{ gap: 20px; }}
  .titles {{ max-width: 120px; padding-right: 8px; }}
  .titles .num, .titles .num.counting::after {{ font-size: 50px; }}
  .titles .lbl {{ font-size: 10px; }}
  .titles .more {{ font-size: 13px; }}
  [data-testid="stTabs"] [role="tablist"] {{ gap: 6px; }}
  [data-testid="stTab"] p {{ font-size: 11px; }}
}}
</style>
"""


CSS = "<style>" + font_faces() + "</style>" + CSS_TEMPLATE


def logo_tag(alt="UCLA"):
    """Return an <img> for the first logo found in assets/, or '' if none."""
    for name in ("ucla_script_gold.svg", "ucla_script_gold.png", "ucla_script_white.svg", "ucla_script_white.png",
                 "ucla_script.svg", "ucla_script.png"):
        p = ASSETS / name
        if p.exists():
            mime = "image/svg+xml" if p.suffix == ".svg" else "image/png"
            data = base64.b64encode(p.read_bytes()).decode()
            return f'<img src="data:{mime};base64,{data}" alt="{escape(alt)}">'
    return ""


def brand():
    """Logo if one is in assets/, otherwise a plain text label."""
    img = logo_tag()
    return f'<div class="brand">{img or "<span class=label>Bruin Athletics Dashboard</span>"}</div>'


def hero(season, items, titles=None):
    """Season banner. items is a list of short labels shown under the title, split by gold dots.
    titles, if given, is UCLA's NCAA team championship count, shown on the right."""
    sub = '<span class="dot"></span>'.join(f'<span>{escape(i)}</span>' for i in items)
    main = (f'<div><div class="eyebrow">UCLA Bruins season</div>'
            f'<div class="title">{escape(season)}</div><div class="sub">{sub}</div></div>')
    side = ""
    if titles:
        side = (f'<div class="titles"><div class="icon">{ICONS["trophy"]}</div>'
                f'<div class="num counting" style="--to:{int(titles)}" aria-label="{int(titles)}">{int(titles)}</div>'
                f'<div class="lbl">NCAA team championships</div><div class="more">and counting</div></div>')
    return f'<div class="hero"><div class="hero-in">{main}{side}</div></div>'


# Line icons drawn on a 24px grid. They use currentColor, so CSS sets their color.
_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>')
ICONS = {
    "chevron": _SVG.format('<path d="m6 9 6 6 6-6"/>'),
    "calendar": _SVG.format('<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>'
                            '<path d="M12 13v5M9.5 15.5 12 18l2.5-2.5"/>'),
    "share": _SVG.format('<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/>'
                         '<path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>'),
    "message": _SVG.format('<path d="M20 15a2 2 0 0 1-2 2H8l-4 4V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v10Z"/>'),
    "mail": _SVG.format('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>'),
    "schedule": _SVG.format('<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/>'
                            '<circle cx="4.5" cy="18" r="1"/>'),
    "trophy": _SVG.format('<path d="M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3"/>'
                          '<path d="M12 14v4M8 21h8M9 18h6"/>'),
}


def win_pct(record):
    """Winning percentage from '8-5' or '8-4-1' (a tie counts half). None if unparseable."""
    try:
        parts = [int(p) for p in record.strip().split("-")]
    except ValueError:
        return None
    if len(parts) not in (2, 3) or any(p < 0 for p in parts):
        return None
    wins, losses, ties = parts[0], parts[1], (parts[2] if len(parts) == 3 else 0)
    games = wins + losses + ties
    return (wins + ties / 2) / games if games else None


def record_color(record, lightness=84):
    """Green-yellow-red tint for an opponent's record, or None if there is no record.

    Winning percentage maps straight onto hue: 0.000 is red (0 deg), .500 is
    yellow (60 deg) and 1.000 is green (120 deg). A stronger opponent is greener.
    Flip STRONGER_IS_GREEN if you would rather read green as an easier opponent.
    """
    pct = win_pct(record or "")
    if pct is None:
        return None
    if not STRONGER_IS_GREEN:
        pct = 1 - pct
    return f"hsl({round(120 * pct)}, 75%, {lightness}%)"


STRONGER_IS_GREEN = True

_logo_cache = {}


def team_logo(team_id, alt=""):
    """<img> for assets/logos/<team_id>.png embedded as base64, or '' if that logo isn't downloaded."""
    if team_id not in _logo_cache:
        p = ASSETS / "logos" / f"{team_id}.png"
        if team_id and p.exists():
            data = base64.b64encode(p.read_bytes()).decode()
            _logo_cache[team_id] = f"data:image/png;base64,{data}"
        else:
            _logo_cache[team_id] = ""
    src = _logo_cache[team_id]
    return f'<img class="team-logo" src="{src}" alt="{escape(alt)}">' if src else ""


def _box(cls, inner, href="", title=""):
    """A row or card as an <a> to its ESPN game page when href is given, otherwise a plain <div>."""
    if href:
        tip = escape(f"{title} (open on ESPN)" if title else "Open on ESPN")
        return f'<a class="{cls} linked" href="{escape(href)}" target="_blank" rel="noopener" title="{tip}">{inner}</a>'
    return f'<div class="{cls}">{inner}</div>'


def game_row(dow, day, site, opponent, tag, opp_record, result, score, logo="", href="", detail=""):
    """One result row. With detail (box_score() HTML) the row expands in place to show it;
    otherwise the whole row links to href."""
    side = {"Home": ("home", "Home"), "Away": ("away", "Away")}.get(site, ("neutral", "Neutral"))
    if result:
        res = f'<span class="badge {result}">{escape(result)}</span><span class="score">{escape(score)}</span>'
        if detail:
            res += ICONS["chevron"].replace("<svg ", '<svg class="chev" ', 1)
    else:
        res = '<span class="upcoming">Upcoming</span>'
    rec = escape(opp_record) if opp_record else "—"
    color = record_color(opp_record)
    rec_style = f' style="background:{color}"' if color else ""
    tag_html = f'<div class="tag">{escape(tag)}</div>' if tag else ""
    inner = (f'<div class="side {side[0]}">{side[1]}</div>'
             f'<div class="when"><div class="dow">{escape(dow)}</div><div class="day">{escape(day)}</div></div>'
             f'<div class="who">{logo}<div class="names"><div class="opp">{escape(opponent)}</div>{tag_html}</div></div>'
             f'<div class="rec"{rec_style}><div class="k">Opp. record</div><div class="v">{rec}</div></div>'
             f'<div class="res">{res}</div>')
    if detail:
        # one shared name makes the box scores an exclusive accordion: opening one closes the others (no JavaScript)
        return (f'<details class="gx" name="box"><summary class="game" title="{escape(opponent)}: show box score">{inner}</summary>'
                f'{detail}</details>')
    return _box("game", inner, href, opponent)


# made-attempted stats drawn as percentage rings; everything else is a mirrored bar
RING_STATS = {"Field goals", "Threes", "Free throws", "Third downs"}


def _amount(v):
    """A stat value as one number for a bar: '289' -> 289, '12-111' (penalties-yards) -> 12,
    '26:10' (possession) -> 1570 seconds. None if it can't be read."""
    try:
        if ":" in v:
            m, sec = v.split(":")
            return int(m) * 60 + int(sec)
        return int(v.split("-")[0])
    except ValueError:
        return None


def _ring(made_att, who):
    """One percentage ring for a made-attempted value such as '35-65'."""
    try:
        made, att = (int(x) for x in made_att.split("-"))
    except ValueError:
        return ""
    pct = 100 * made / att if att else 0
    return (f'<div class="ring {who}" style="--p:{pct:.0f}"><b>{pct:.0f}<small>%</small></b></div>'
            f'<div class="ra">{escape(made_att)}</div>')


def _ring_pair(label, uv, ov):
    return (f'<div class="rp"><div class="rl">{escape(label)}</div>'
            f'<div class="rr"><div>{_ring(uv, "u")}</div><div>{_ring(ov, "o")}</div></div></div>')


def _mirror_bar(label, uv, ov):
    """UCLA's bar grows left from the center and the opponent's grows right, scaled to the larger value."""
    nu, no = _amount(uv), _amount(ov)
    top = max(nu or 0, no or 0) or 1
    fill = lambda n: f'<i style="width:{100 * (n or 0) / top:.0f}%"></i>'
    return (f'<div class="mb"><div class="ml">{escape(label)}</div>'
            f'<div class="mr"><b>{escape(uv)}</b><div class="t u">{fill(nu)}</div>'
            f'<div class="t o">{fill(no)}</div><b>{escape(ov)}</b></div></div>')


def box_score(box, opp_abbr, halves=False, href="", field=None, photo_field=None, pregame=None):
    """Expanded panel for a played game: line score and leaders on the left, team stats on the right.
    box is one entry of data/boxscores.json. halves labels basketball periods H1/H2 instead of 1-4.
    field, for football, is (home team logo HTML, caption, conference logo HTML or ''): a small field
    drawn above the line score, with an empty home logo for a neutral site.
    photo_field, for an away game, is (svg markup, photo credit or '') for the host's photo-built or drawn field
    and replaces the CSS field.
    pregame is (UCLA won, [(forecast name, percent or '')]): each forecast's pregame chance, shown on top."""
    line = box.get("line", {})
    u, o = line.get("ucla", []), line.get("opp", [])
    base = 2 if halves else 4
    heads = [(f"H{i + 1}" if halves else str(i + 1)) if i < base else ("OT" if i == base else f"{i - base + 1}OT")
             for i in range(max(len(u), len(o)))]
    left = ""
    if photo_field:
        art, credit = photo_field
        tag = f'<span class="credit" title="{escape(credit)}">{escape(credit)}</span>' if credit else ""
        left += f'<div class="field-art">{art}{tag}</div>'
    elif field is not None:
        home_logo, caption, conf_logo = field
        # like a real college field: the conference logo at midfield when the host has one,
        # otherwise the host's logo there, and the host's logo painted on each side
        mid = f'<div class="mid">{conf_logo or home_logo}</div>' if home_logo else ""
        sides = (f'<div class="paint l">{home_logo}</div><div class="paint r">{home_logo}</div>'
                 if home_logo else "")
        left += (f'<div class="field{"" if home_logo else " neutral"}" role="img" aria-label="{escape(caption)}">'
                 f'{sides}{mid}<div class="tag">{escape(caption)}</div></div>')
    if heads:
        tu, to = sum(int(x or 0) for x in u), sum(int(x or 0) for x in o)
        row = lambda name, vals, tot, won: (f'<tr{" class=won" if won else ""}><td>{escape(name)}</td>'
                                           + "".join(f"<td>{escape(v)}</td>" for v in vals) + f"<td>{tot}</td></tr>")
        left += (f'<table class="ls"><tr><th></th>{"".join(f"<th>{h}</th>" for h in heads)}<th>T</th></tr>'
                 f'{row("UCLA", u, tu, tu > to)}{row(opp_abbr, o, to, False)}</table>')
    if box.get("leaders"):
        left += '<div class="bk">Leaders</div>'
        left += f'<div class="ld head"><div></div><div class="who">UCLA</div><div class="who">{escape(opp_abbr)}</div></div>'
        for cat, un, uv, on, ov in box["leaders"]:
            short = cat.replace(" Yards", "")
            left += (f'<div class="ld"><div class="cat">{escape(short)}</div>'
                     f'<div><b>{escape(un) or "-"}</b><span>{escape(uv)}</span></div>'
                     f'<div><b>{escape(on) or "-"}</b><span>{escape(ov)}</span></div></div>')
    right = ""
    if box.get("stats"):
        rings = [row for row in box["stats"] if row[0] in RING_STATS]
        bars = [row for row in box["stats"] if row[0] not in RING_STATS]
        right = (f'<div class="bk">Team stats</div><div class="st-head"><span class="u">UCLA</span>'
                 f'<span class="o">{escape(opp_abbr)}</span></div>')
        if rings:
            right += '<div class="rings">' + "".join(_ring_pair(label, uv, ov) for label, uv, ov in rings) + "</div>"
        right += "".join(_mirror_bar(label, uv, ov) for label, uv, ov in bars)
    link = (f'<a class="more" href="{escape(href)}" target="_blank" rel="noopener">Full box score on ESPN \u2197</a>'
            if href else "")
    pre = ""
    if pregame and any(v not in ("", None) for _, v in pregame[1]):
        won, items = pregame
        # a forecast "called it" when it gave the eventual winner better than even odds (an exact 50% never does)
        called = lambda v: (won is True and float(v) > 50) or (won is False and float(v) < 50)
        pre = '<div class="pre"><span class="k">Pregame win chance</span>' + "".join(
            f'<span>{escape(name)} <b{' class="hit" title="Favored the winner"' if called(v) else ""}>'
            f'{float(v):.1f}%</b></span>'
            for name, v in items if v not in ("", None)) + "</div>"
    return f'<div class="box">{pre}<div>{left}</div><div>{right}</div>{link}</div>'


SITES = {"Home": ("home", "Home"), "Away": ("away", "Away")}
SITE_SHORT = {"Home": "vs", "Away": "at"}


def win_meter(prob, label="ESPN win probability", tip="ESPN matchup predictor (FPI / BPI)", cls=""):
    """A pregame win probability for UCLA (0-100) as a small meter, or '' if there is none."""
    if prob in ("", None):
        return ""
    p = float(prob)
    return (f'<div class="wp {cls}" title="{escape(tip)}"><div class="lbl">{escape(label)}</div>'
            f'<div class="row"><div class="meter"><div style="width:{p:.1f}%"></div></div><b>{p:.1f}%</b></div></div>')


def forecast_check(rows, games):
    """Side-column card scoring the forecasts on this season's played games.
    rows: (name, correct picks, Brier score) tuples. games: how many games both forecasts covered."""
    best = min(b for _, _, b in rows)
    body = "".join(f'<tr><td>{escape(name)}</td><td><b>{right}</b>/{games}</td>'
                   f'<td class="{"best" if brier == best else ""}"><b>{brier:.3f}</b></td></tr>'
                   for name, right, brier in rows)
    return (f'<div class="up-head"><div class="section-label" style="margin:0">Forecast check</div>'
            f'<div class="n">This season</div></div>'
            f'<div class="up-list"><table class="fc"><tr><th>Model</th><th>Called</th><th>Brier</th></tr>{body}</table>'
            f'<div class="fc-note">Called: picked the winner. Brier: mean squared error of the win chance, '
            f'lower is better.</div></div>')


def next_game(when, site, opponent, opp_record, countdown, logo="", href="", win_prob="", our_prob=""):
    """Featured card for the next unplayed game. when is a preformatted date and time,
    countdown a short phrase such as 'In 3 days'. win_prob is ESPN's percentage for UCLA and
    our_prob our Elo model's, each shown when known."""
    meters = win_meter(win_prob, "ESPN") + win_meter(our_prob, "Our Elo", "Our Elo rating model (method in FORECAST.md)", "ours")
    meters = f'<div class="wps">{meters}</div>' if meters else ""
    cls, label = SITES.get(site, ("neutral", "Neutral"))
    rec = escape(opp_record) if opp_record else "—"
    color = record_color(opp_record)
    rec_style = f' style="background:{color}"' if color else ""
    return _box("next", f'<div class="side {cls}">{label}</div>'
                f'<div class="body">{logo}<div><div class="k">Next game</div>'
                f'<div class="opp">{SITE_SHORT.get(site, "vs")} {escape(opponent)}</div>'
                f'<div class="when">{escape(when)}</div>{meters}</div></div>'
                f'<div class="rec"{rec_style}><div class="k2">Opp. record</div><div class="v">{rec}</div></div>'
                f'<div class="count"><div class="k2">Game day</div><div class="v">{escape(countdown)}</div></div>',
                href, opponent)


def upcoming_row(dow, day, site, opponent, logo="", href="", win_prob=""):
    """One compact row in the upcoming list. The left border color marks home, away or neutral;
    win_prob, if known, shows under the site as UCLA's chance of winning."""
    cls = SITES.get(site, ("neutral", ""))[0]
    short = {"Home": "Home", "Away": "Away"}.get(site, "Neut.")
    return _box(f"up {cls}", f'<div class="d"><div class="dow">{escape(dow)}</div><div class="day">{escape(day)}</div></div>'
                f'<div class="o">{logo}<span>{escape(opponent)}</span></div>'
                f'<div class="s">{short}{f"<b>{float(win_prob):.1f}%</b>" if win_prob not in ("", None) else ""}</div>', href, opponent)


def upcoming_list(rows):
    """Narrow column of later games. rows is a list of upcoming_row() strings."""
    n = len(rows)
    return (f'<div class="up-head"><div class="section-label" style="margin:0">Upcoming</div>'
            f'<div class="n">{n} game{"s" if n != 1 else ""}</div></div>'
            f'<div class="up-list">{"".join(rows)}</div>')


def news_list(items):
    """Latest headlines as links out to uclabruins.com. items: (date label, title, link) tuples."""
    rows = "".join(f'<a class="news" href="{escape(link)}" target="_blank" rel="noopener" title="{escape(title)} (uclabruins.com)">'
                   f'<div class="d">{escape(day)}</div><div class="t">{escape(title)}</div></a>' for day, title, link in items)
    return (f'<div class="up-head"><div class="section-label" style="margin:0">Latest news</div>'
            f'<div class="n">uclabruins.com</div></div><div class="up-list">{rows}</div>')


def tab_layout(main, side=""):
    """Results column, plus the upcoming column when there is one."""
    if not side:
        return f'<div class="tab-layout solo"><div class="main">{main}</div></div>'
    return f'<div class="tab-layout"><div class="main">{main}</div><aside class="upcoming-col">{side}</aside></div>'


def season_panel(stats, splits, bars, first="", last="", avg=None):
    """Season summary above a tab's games.
    stats: (label HTML, value, positive) tuples. splits: (label, value, css class) tuples.
    bars: one dict per game in date order with margin (int, None if unplayed), result, title, href
    and an optional label and sub (an opponent name and date shown at the end of the bar).
    first/last label the chart's ends.
    avg, if given, draws the season's average margin as a dashed line."""
    tiles = "".join(f'<div class="stat"><div class="k">{k}</div><div class="v{" pos" if pos else ""}">{escape(v)}</div></div>'
                    for k, v, pos in stats)
    chips = "".join(f'<div><div class="k">{escape(k)}</div><div class="v {cls}">{escape(v)}</div></div>' for k, v, cls in splits)
    # Wins and losses share one scale. The tick step is a multiple of 10 that splits the bigger side
    # into at most three parts, and each side's axis runs to the first tick at or past its biggest margin.
    played = [b["margin"] for b in bars if b["margin"] is not None]
    hi, lo = max([m for m in played if m > 0], default=0), max([-m for m in played if m < 0], default=0)
    step = 10 * max(1, math.ceil(max(hi, lo) / 30))
    up, down = step * math.ceil(hi / step), step * math.ceil(lo / step)
    if not up + down:
        up = step
    axis = 100 * up / (up + down)
    split = f"--up:{up};--down:{down};--axis:{axis:.1f}%"
    ticks = "".join(f'<span style="top:{100 * (up - v) / (up + down):.1f}%">{"+" if v > 0 else "\u2212" if v < 0 else ""}{abs(v)}</span>'
                    for v in range(up, -down - 1, -step))
    cols = []
    for b in bars:
        m, res = b["margin"], b["result"] or "U"
        h = f"{max(4, round(100 * abs(m) / (up if m > 0 else down or 1)))}%" if m is not None else "0"
        sub = f'<small>{escape(b["sub"])}</small>' if b.get("sub") else ""
        label = f'<em>{escape(b["label"])}{sub}</em>' if b.get("label") else ""
        bar = f'<b style="height:{h}">{label}</b>' if m is not None else ""
        top_bar, low_bar = (bar, "") if res in ("W", "T") else ("", bar)
        tag, attrs = ("a", f' href="{escape(b["href"])}" target="_blank" rel="noopener"') if b.get("href") else ("div", "")
        cols.append(f'<{tag} class="g {res}" title="{escape(b["title"])}"{attrs}><i>{top_bar}</i><i>{low_bar}</i></{tag}>')
    avg_line = ""
    if avg is not None:
        avg_line = f'<div class="avg" style="top:{100 * (up - avg) / (up + down):.1f}%"></div>'
    foot = f'<div class="chart-foot"><span>{escape(first)}</span><span>{escape(last)}</span></div>' if first or last else ""
    return (f'<div class="season"><div><div class="stats" style="--n:{len(stats)}">{tiles}</div><div class="rule"></div>'
            f'<div class="splits" style="--n:{len(splits)}">{chips}</div></div>'
            f'<div><div class="k">Margin by game</div>'
            f'<div class="plot"><div class="yaxis" aria-hidden="true">{ticks}</div>'
            f'<div class="margins" style="{split}" role="img" aria-label="Point margin of each game this season">{avg_line}{"".join(cols)}</div></div>'
            f'{foot}</div></div>')


def ticker_card(sport, status, logo, opp_short, prefix, result="", score="", when="", title="", href="",
                ucla_logo=""):
    """One card in the scores strip. Pass result and score for a played game, when for an upcoming one.
    An upcoming game with ucla_logo shows both teams' logos centered instead of the opponent's name.
    href, if given, makes the whole card a link (the ESPN game page), opened in a new tab."""
    is_next = not result
    # For an upcoming game the start time replaces "Final" in the top row, which leaves the
    # second row free for the opponent's name.
    status_html = escape(when) if is_next else escape(status)
    top = f'<div class="top"><span>{escape(sport)}</span><span class="{"nx" if is_next else ""}">{status_html}</span></div>'
    right = "" if is_next else f'<span class="rs"><span class="mb {result}">{escape(result)}</span>{escape(score)}</span>'
    if is_next and ucla_logo and logo:
        body = f'{top}<div class="matchup">{ucla_logo}<small>{escape(prefix)}</small>{logo}</div>'
    else:
        body = (f'{top}<div class="row">{logo}'
                f'<span class="ab"><small>{escape(prefix)}</small>{escape(opp_short)}</span>{right}</div>')
    if href:
        return f'<a class="tk" href="{escape(href)}" target="_blank" rel="noopener" title="{escape(title)}">{body}</a>'
    return f'<div class="tk" title="{escape(title)}">{body}</div>'


def ticker(cards, updated=""):
    """Scores strip. cards are ticker_card() strings; updated is a short date for the data timestamp."""
    upd = f'<div class="upd">Updated<b>{escape(updated)}</b></div>' if updated else ""
    return f'<div class="ticker"><div class="cards">{"".join(cards)}</div>{upd}</div>'


def share_menu(url):
    """Share icon with a small menu (a <details> element, so it opens without JavaScript):
    text the page to a friend or email it. url is the page's own address."""
    msg = quote(f"UCLA Bruins scores and schedules: {url}")
    return (f'<details class="share"><summary class="navicon" title="Share this page" aria-label="Share">{ICONS["share"]}</summary>'
            f'<div class="menu"><div class="mh">Share with friends</div>'
            f'<a href="sms:?&body={msg}">{ICONS["message"]}Text a friend</a>'
            f'<a href="mailto:?subject={quote("UCLA Bruins dashboard")}&body={msg}">{ICONS["mail"]}Email</a></div></details>')


def nav_tools(next_label="", ics_href="", links=(), share_url=""):
    """Right side of the nav. next_label is preformatted HTML-safe text for the pill,
    ics_href a data: URI for the calendar file, links a list of (icon, title, url),
    share_url the page address for the share menu."""
    pill = f'<div class="nextpill"><span class="k">Next</span>{next_label}</div>' if next_label else ""
    cal = (f'<a class="navicon" href="{ics_href}" download="ucla-bruins-games.ics" '
           f'title="Add upcoming games to your calendar" aria-label="Download calendar">{ICONS["calendar"]}</a>') if ics_href else ""
    ext = "".join(f'<a class="navicon" href="{escape(url)}" target="_blank" rel="noopener" title="{escape(t)}" '
                  f'aria-label="{escape(t)}">{ICONS[icon]}</a>' for icon, t, url in links)
    share = share_menu(share_url) if share_url else ""
    return f'<div class="navtools">{pill}{cal}{ext}{share}</div>'
