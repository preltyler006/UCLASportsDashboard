"""Visual theme for the UCLA Sports dashboard.

Colors come from the UCLA brand guide (brand.ucla.edu). Layout and hover
behavior are inspired by uclabruins.com, ucla.edu and uclaclubsports.com:
flat surfaces, hairline borders, a short gold accent bar, and color-only
hover transitions of about 0.2s.
"""
import base64
from html import escape
from pathlib import Path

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
[data-testid="stMainBlockContainer"] {{ max-width: 1080px; padding: 0 1.5rem 4rem !important; }}
.stApp {{ overflow-x: hidden; }}

/* nav bar: logo left, seasons as nav links */
.st-key-nav {{ position: relative; isolation: isolate; margin-top: -1rem; padding-top: 1rem; }}
.st-key-nav::before {{
  content: ""; position: absolute; z-index: -1; top: 0; bottom: 0; left: 50%; width: 100vw;
  transform: translateX(-50%); background: var(--blue); border-bottom: 4px solid var(--gold);
}}
.st-key-nav [data-testid="stHorizontalBlock"] {{ align-items: center; gap: 24px; min-height: 88px; }}
.brand {{ display: flex; align-items: center; min-width: 120px; }}
.brand img {{ max-width: none; }}
.brand img {{ height: 44px; width: auto; transition: transform .4s ease; }}
.brand img:hover {{ transform: scale(1.06); }}
.brand .label {{ color: #fff; font-weight: 700; font-size: 14px; letter-spacing: .1em; text-transform: uppercase; }}

/* hero */
.hero {{
  background: linear-gradient(180deg, var(--deep) 0%, var(--blue) 100%);
  margin: -1rem -9999px 0; padding: 40px 9999px 36px; color: #fff;
}}
.hero .eyebrow {{
  font-size: 13px; font-weight: 700; letter-spacing: .12em;
  text-transform: uppercase; color: var(--gold); margin-bottom: 8px;
}}
.hero .title {{
  font-family: var(--display) !important; font-size: 72px; line-height: .95; font-weight: 700; letter-spacing: .01em; text-transform: uppercase;
  margin: 0; color: #fff; padding: 0;
}}
.hero .sub {{ margin-top: 14px; font-size: 16px; font-weight: 400; color: var(--mist); }}

/* season picker, styled as nav links */
.st-key-nav [data-testid="stButtonGroup"] {{ gap: 4px; flex-wrap: nowrap; }}
.st-key-nav button[data-variant="pills"] {{
  position: relative; background: transparent; border: 0; border-radius: 2px; box-shadow: none;
  padding: 0 18px; height: 88px; min-height: 0;
  font-size: 16px; font-weight: 700; letter-spacing: .03em; text-transform: uppercase;
  transition: background-color .4s ease, color .4s ease;
}}
.st-key-nav button[data-variant="pills"], .st-key-nav button[data-variant="pills"]:hover, .st-key-nav button[data-variant="pills"]:focus,
.st-key-nav button[data-variant="pills"] * {{ color: #fff !important; font-weight: 700; text-transform: uppercase; }}
.st-key-nav button[data-variant="pills"]::after {{
  content: ""; position: absolute; left: 50%; bottom: 10px; transform: translateX(-50%);
  border-left: 7px solid transparent; border-right: 7px solid transparent; border-top: 8px solid #fff;
  opacity: 0; transition: opacity .4s ease;
}}
.st-key-nav button[data-variant="pills"]:hover {{ background: rgba(255,255,255,.12); }}
.st-key-nav button[data-variant="pills"]:hover::after {{ opacity: .6; }}
.st-key-nav button[data-variant="pills"][data-selected="true"], .st-key-nav button[data-variant="pills"][data-selected="false"] {{ background: transparent; }}
.st-key-nav button[data-variant="pills"]:hover {{ background: rgba(255,255,255,.12) !important; }}
.st-key-nav button[data-variant="pills"][data-selected="true"]::after {{ opacity: 1; }}
.st-key-nav button[data-variant="pills"]:focus-visible {{ outline: 2px dotted #fff; outline-offset: -4px; }}

/* record cards */
.records {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; margin: 20px 0 8px; }}
.record {{
  position: relative; background: #fff; border: 1px solid var(--line);
  border-radius: 6px; padding: 28px 24px 20px;
  transition: box-shadow .2s ease, transform .2s ease, border-color .2s ease;
}}
.record::before {{
  content: ""; position: absolute; top: 0; left: 24px; width: 64px; height: 4px; background: var(--gold);
}}
.record:hover {{ box-shadow: 0 2px 5px rgba(0,0,0,.2); transform: translateY(-2px); border-color: var(--sky); }}
.record .name {{ font-size: 12px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }}
.record .wl {{ font-family: var(--display) !important; font-size: 60px; font-weight: 700; color: var(--blue); line-height: 1.1; margin-top: 6px; }}
.record .note {{ font-size: 13px; color: var(--muted); margin-top: 4px; }}

/* tabs */
[data-baseweb="tab-list"] {{ gap: 8px; border-bottom: 1px solid var(--line); margin-top: 24px; }}
[data-baseweb="tab"] {{
  font-weight: 700; font-size: 15px; color: var(--muted);
  transition: color .2s ease, background-color .2s ease; padding: 12px 16px;
}}
[data-baseweb="tab"]:hover {{ color: var(--blue); background: var(--mist); }}
[data-baseweb="tab"][aria-selected="true"] {{ color: var(--blue); }}
[data-baseweb="tab-highlight"] {{ background-color: var(--gold); height: 4px; }}

/* game rows */
.game {{
  display: grid; grid-template-columns: 28px 96px 1fr 150px 170px;
  align-items: stretch; border: 1px solid var(--line); border-radius: 6px;
  overflow: hidden; margin: 12px 0; background: #fff;
  transition: background-color .2s ease, border-color .2s ease;
}}
.game:hover {{ background: var(--mist); border-color: var(--sky); }}
.game > div + div {{ border-left: 1px solid var(--line); }}
.game .side {{
  display: flex; align-items: center; justify-content: center;
  writing-mode: vertical-rl; transform: rotate(180deg);
  font-size: 10px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase;
  background: var(--blue); color: #fff; border: 0;
}}
.game .side.away {{ background: var(--gold); color: var(--navy); }}
.game .side.neutral {{ background: var(--navy); color: #fff; }}
.game .when {{ padding: 14px 16px; }}
.game .when .dow {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; }}
.game .when .day {{ font-family: var(--display) !important; font-size: 22px; font-weight: 700; letter-spacing: .02em; }}
.game .who {{ padding: 14px 20px; display: flex; flex-direction: column; justify-content: center; }}
.game .who .opp {{ font-family: var(--display) !important; font-size: 24px; font-weight: 600; letter-spacing: .01em; }}
.game .who .tag {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
.game .rec {{ padding: 14px 16px; display: flex; flex-direction: column; justify-content: center; }}
.game .rec .k {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }}
.game .rec .v {{ font-size: 16px; font-weight: 700; }}
.game .res {{ padding: 14px 16px; display: flex; align-items: center; gap: 12px; }}
.badge {{
  display: inline-grid; place-items: center; width: 30px; height: 30px; border-radius: 50%;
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
.source {{ margin-top: 48px; padding-top: 16px; border-top: 1px solid var(--line); font-size: 12px; color: var(--muted); }}

@media (max-width: 760px) {{
  .records {{ grid-template-columns: 1fr; }}
  .hero .title {{ font-size: 48px; }}
  .brand {{ height: 64px; }}
  .st-key-nav button[data-variant="pills"] {{ padding: 0 12px; height: 56px; font-size: 14px; }}
  .st-key-nav button[data-variant="pills"]::after {{ bottom: 4px; }}
  .game {{ grid-template-columns: 24px 1fr 110px; }}
  .game .rec {{ display: none; }}
  .game .when {{ display: none; }}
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


def hero(season, subtitle):
    return (f'<div class="hero"><div class="eyebrow">Season</div>'
            f'<div class="title">{escape(season)}</div><div class="sub">{escape(subtitle)}</div></div>')


def record_card(name, record, note):
    return (f'<div class="record"><div class="name">{escape(name)}</div>'
            f'<div class="wl">{escape(record)}</div><div class="note">{escape(note)}</div></div>')


def game_row(dow, day, site, opponent, tag, opp_record, result, score):
    side = {"Home": ("home", "Home"), "Away": ("away", "Away")}.get(site, ("neutral", "Neutral"))
    if result:
        res = f'<span class="badge {result}">{escape(result)}</span><span class="score">{escape(score)}</span>'
    else:
        res = '<span class="upcoming">Upcoming</span>'
    rec = escape(opp_record) if opp_record else "—"
    tag_html = f'<div class="tag">{escape(tag)}</div>' if tag else ""
    return (f'<div class="game"><div class="side {side[0]}">{side[1]}</div>'
            f'<div class="when"><div class="dow">{escape(dow)}</div><div class="day">{escape(day)}</div></div>'
            f'<div class="who"><div class="opp">{escape(opponent)}</div>{tag_html}</div>'
            f'<div class="rec"><div class="k">Opp. record</div><div class="v">{rec}</div></div>'
            f'<div class="res">{res}</div></div>')
