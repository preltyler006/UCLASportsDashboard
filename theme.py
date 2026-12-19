"""Visual theme for the UCLA Sports dashboard.

Colors come from the UCLA brand guide (brand.ucla.edu). Layout and hover
behavior are inspired by uclabruins.com, ucla.edu and uclaclubsports.com:
flat surfaces, hairline borders, a short gold accent bar, and color-only
hover transitions of about 0.2s.
"""
import base64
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

/* record cards: sport header with streak, big record with win pct, last-5 form, season progress */
.records {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; margin: 24px 0 8px; }}
.record {{
  position: relative; overflow: hidden; background: #fff; border: 1px solid var(--line);
  border-radius: 10px; padding: 24px 22px 20px;
  transition: box-shadow .2s ease, transform .2s ease, border-color .2s ease;
}}
.record::before {{
  content: ""; position: absolute; top: 0; left: 0; right: 0; height: 4px;
  background: linear-gradient(90deg, var(--blue), var(--sky) 55%, var(--gold));
}}
.record:hover {{ box-shadow: 0 6px 18px rgba(0,59,92,.12); transform: translateY(-2px); border-color: var(--sky); }}
.record .head {{ display: flex; align-items: center; gap: 12px; }}
.record .icon {{
  width: 40px; height: 40px; border-radius: 50%; flex: none;
  display: grid; place-items: center; background: var(--mist); color: var(--blue);
  transition: background-color .2s ease, color .2s ease;
}}
.record:hover .icon {{ background: var(--blue); color: #fff; }}
.record .icon svg {{ width: 22px; height: 22px; }}
.record .name {{
  font-family: var(--display) !important; font-size: 21px; font-weight: 700; line-height: 1.05;
  letter-spacing: .02em; text-transform: uppercase; color: var(--navy);
}}
.record .streak {{
  margin-left: auto; flex: none; padding: 4px 10px; border-radius: 999px; border: 1.5px solid var(--blue);
  font-size: 11px; font-weight: 800; letter-spacing: .06em; background: var(--blue); color: #fff;
}}
.record .streak.L {{ background: #fff; color: var(--blue); }}
.record .streak.T {{ background: var(--sky); border-color: var(--sky); color: var(--navy); }}
.record .mid {{ display: flex; align-items: baseline; gap: 14px; margin-top: 14px; }}
.record .wl {{ font-family: var(--display) !important; font-size: 64px; font-weight: 700; color: var(--blue); line-height: 1; }}
.record .pct {{ display: flex; flex-direction: column; line-height: 1.15; }}
.record .pct b {{ font-family: var(--display) !important; font-size: 24px; font-weight: 700; color: var(--navy); }}
.record .pct span, .record .lbl {{ font-size: 10px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
.record .form {{ display: flex; align-items: center; gap: 6px; margin-top: 16px; }}
.record .form .lbl {{ margin-right: 4px; }}
.record .form i {{
  display: inline-grid; place-items: center; width: 22px; height: 22px; border-radius: 50%; font-style: normal;
  font-size: 10px; font-weight: 800; background: var(--blue); color: #fff; border: 1.5px solid var(--blue);
}}
.record .form i.L {{ background: #fff; color: var(--blue); }}
.record .form i.T {{ background: var(--sky); border-color: var(--sky); color: var(--navy); }}
.record .form i.none {{ background: var(--mist); border-color: var(--mist); }}
.record .prog {{ margin-top: 16px; }}
.record .bar {{ height: 6px; border-radius: 999px; background: var(--mist); overflow: hidden; }}
.record .bar > div {{ height: 100%; border-radius: 999px; background: linear-gradient(90deg, var(--blue), var(--sky)); }}
.record .cap {{ display: flex; justify-content: space-between; margin-top: 6px; font-size: 12px; color: var(--muted); }}
.record .cap b {{ color: var(--navy); font-weight: 700; }}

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
.next .rec, .next .count {{ padding: 14px 16px; display: flex; flex-direction: column; justify-content: center; border-left: 1px solid var(--line); }}
.next .k2 {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }}
.next .rec .v {{ font-size: 16px; font-weight: 700; }}
.next .count .v {{ font-family: var(--display) !important; font-size: 24px; font-weight: 700; color: var(--blue); line-height: 1.1; }}

/* compact upcoming list */
.up-head {{ display: flex; justify-content: space-between; align-items: baseline; margin: 28px 0 8px; }}
.up-head .n {{ font-size: 12px; color: var(--muted); }}
.up-list {{ border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: #fff; }}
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
.up .s {{ font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }}

.source {{ margin-top: 48px; padding-top: 16px; border-top: 1px solid var(--line); font-size: 12px; color: var(--muted); }}

@media (max-width: 760px) {{
  .records {{ grid-template-columns: 1fr; }}
  .hero .title {{ font-size: 48px; }}
  .hero-in {{ flex-direction: column; align-items: flex-start; gap: 24px; }}
  .titles {{ text-align: left; width: 100%; padding-top: 20px; border-top: 1px solid rgba(255,255,255,.25); }}
  .titles .icon {{ width: 28px; height: 28px; }}
  .titles .num, .titles .num.counting::after {{ font-size: 72px; }}
  .titles .num.counting {{ font-size: 0; }}
  .titles .more {{ justify-content: flex-start; font-size: 18px; }}
  .hero .sub {{ flex-direction: column; align-items: flex-start; gap: 2px; font-size: 20px; }}
  .hero .sub .dot {{ display: none; }}
  .st-key-nav [data-testid="stHorizontalBlock"] {{ gap: 0; }}
  .brand {{ height: 76px; }}
  .game {{ grid-template-columns: 24px 1fr 128px; }}
  .game .res {{ padding: 14px 12px; gap: 8px; }}
  .score {{ font-size: 22px; }}
  .tab-layout {{ grid-template-columns: minmax(0, 1fr); gap: 0; }}
  .tab-layout .upcoming-col {{ position: static; }}
  .next {{ grid-template-columns: 24px minmax(0, 1fr) 128px; }}
  .next .count {{ padding: 14px 12px; }}
  .next .rec {{ display: none; }}
  .next .body {{ padding: 14px 16px; gap: 14px; }}
  .next .team-logo {{ width: 44px; height: 44px; }}
  .next .opp {{ font-size: 24px; }}
  .game .rec {{ display: none; }}
  .game .when {{ display: none; }}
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
  .brand {{ justify-content: center; }}
  .st-key-nav [data-testid="stVerticalBlock"] {{ align-items: center; }}
  .navtools {{ justify-content: center; padding-bottom: 6px; }}
  .ticker {{ height: 58px; }}
  .tk {{ flex-basis: 168px; padding: 6px 10px; }}
}}
/* small phones */
@media (max-width: 440px) {{
  .ticker .upd {{ display: none; }}
  [data-testid="stTabs"] [role="tablist"] {{ gap: 12px; }}
  [data-testid="stTab"] {{ padding: 12px 0; }}
  [data-testid="stTab"]:hover {{ background: transparent; }}
  [data-testid="stTab"] p {{ font-size: 13px; }}
}}
@media (max-width: 360px) {{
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
    # a football tilted 45 degrees, with a seam and laces
    "football": _SVG.format('<ellipse cx="12" cy="12" rx="10" ry="6" transform="rotate(-45 12 12)"/>'
                            '<path d="M9.5 14.5l5-5M9.5 12l2.5 2.5M11 10.5l2.5 2.5M12.5 9l2.5 2.5"/>'),
    "basketball": _SVG.format('<circle cx="12" cy="12" r="9"/><path d="M12 3v18M3 12h18"/>'
                              '<path d="M5.6 5.6c3.3 3.5 3.3 9.3 0 12.8M18.4 5.6c-3.3 3.5-3.3 9.3 0 12.8"/>'),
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


def record_card(name, record, icon="", pct="", streak="", last5=(), played=0, total=0):
    """Season summary card for one sport.

    icon: key of ICONS. pct: winning percentage as text, e.g. '.909'. streak: e.g. 'W3' ('' hides it).
    last5: up to five results, oldest first ('W', 'L' or 'T'). played/total: games played and scheduled.
    """
    icon_html = f'<div class="icon">{ICONS[icon]}</div>' if icon else ""
    streak_html = f'<div class="streak {streak[0]}">{escape(streak)}</div>' if streak else ""
    pct_html = f'<div class="pct"><b>{escape(pct)}</b><span>Win pct</span></div>' if pct else ""
    dots = "".join(f'<i class="{r}">{r}</i>' for r in last5) + '<i class="none"></i>' * (5 - len(last5))
    left = total - played
    status = "Season complete" if total and not left else f"{left} to play"
    width = round(100 * played / total) if total else 0
    return (f'<div class="record"><div class="head">{icon_html}<div class="name">{escape(name)}</div>{streak_html}</div>'
            f'<div class="mid"><div class="wl">{escape(record)}</div>{pct_html}</div>'
            f'<div class="form"><span class="lbl">Last 5</span>{dots}</div>'
            f'<div class="prog"><div class="bar"><div style="width:{width}%"></div></div>'
            f'<div class="cap"><span><b>{played}</b> of {total} played</span><span>{status}</span></div></div></div>')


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


def game_row(dow, day, site, opponent, tag, opp_record, result, score, logo="", href=""):
    side = {"Home": ("home", "Home"), "Away": ("away", "Away")}.get(site, ("neutral", "Neutral"))
    if result:
        res = f'<span class="badge {result}">{escape(result)}</span><span class="score">{escape(score)}</span>'
    else:
        res = '<span class="upcoming">Upcoming</span>'
    rec = escape(opp_record) if opp_record else "—"
    color = record_color(opp_record)
    rec_style = f' style="background:{color}"' if color else ""
    tag_html = f'<div class="tag">{escape(tag)}</div>' if tag else ""
    return _box("game", f'<div class="side {side[0]}">{side[1]}</div>'
                f'<div class="when"><div class="dow">{escape(dow)}</div><div class="day">{escape(day)}</div></div>'
                f'<div class="who">{logo}<div class="names"><div class="opp">{escape(opponent)}</div>{tag_html}</div></div>'
                f'<div class="rec"{rec_style}><div class="k">Opp. record</div><div class="v">{rec}</div></div>'
                f'<div class="res">{res}</div>', href, opponent)


SITES = {"Home": ("home", "Home"), "Away": ("away", "Away")}
SITE_SHORT = {"Home": "vs", "Away": "at"}


def next_game(when, site, opponent, opp_record, countdown, logo="", href=""):
    """Featured card for the next unplayed game. when is a preformatted date and time,
    countdown a short phrase such as 'In 3 days'."""
    cls, label = SITES.get(site, ("neutral", "Neutral"))
    rec = escape(opp_record) if opp_record else "—"
    color = record_color(opp_record)
    rec_style = f' style="background:{color}"' if color else ""
    return _box("next", f'<div class="side {cls}">{label}</div>'
                f'<div class="body">{logo}<div><div class="k">Next game</div>'
                f'<div class="opp">{SITE_SHORT.get(site, "vs")} {escape(opponent)}</div>'
                f'<div class="when">{escape(when)}</div></div></div>'
                f'<div class="rec"{rec_style}><div class="k2">Opp. record</div><div class="v">{rec}</div></div>'
                f'<div class="count"><div class="k2">Game day</div><div class="v">{escape(countdown)}</div></div>',
                href, opponent)


def upcoming_row(dow, day, site, opponent, logo="", href=""):
    """One compact row in the upcoming list. The left border color marks home, away or neutral."""
    cls = SITES.get(site, ("neutral", ""))[0]
    short = {"Home": "Home", "Away": "Away"}.get(site, "Neut.")
    return _box(f"up {cls}", f'<div class="d"><div class="dow">{escape(dow)}</div><div class="day">{escape(day)}</div></div>'
                f'<div class="o">{logo}<span>{escape(opponent)}</span></div><div class="s">{short}</div>', href, opponent)


def upcoming_list(rows):
    """Narrow column of later games. rows is a list of upcoming_row() strings."""
    n = len(rows)
    return (f'<div class="up-head"><div class="section-label" style="margin:0">Upcoming</div>'
            f'<div class="n">{n} game{"s" if n != 1 else ""}</div></div>'
            f'<div class="up-list">{"".join(rows)}</div>')


def tab_layout(main, side=""):
    """Results column, plus the upcoming column when there is one."""
    if not side:
        return f'<div class="tab-layout solo"><div class="main">{main}</div></div>'
    return f'<div class="tab-layout"><div class="main">{main}</div><aside class="upcoming-col">{side}</aside></div>'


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
