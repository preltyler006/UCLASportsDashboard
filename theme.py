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
/* Side margins are 0.75x of the original 1080px cap with 24px padding, at every width:
   margin = 0.75 * ((100vw - 1080px) / 2 + 24px) solves to a width cap of 25vw + 810px with 18px padding. */
[data-testid="stMainBlockContainer"] {{ max-width: calc(25vw + 810px); padding: 0 18px 4rem !important; }}
/* 100vw counts the scrollbar on desktop, so the full-width layers can still poke out a few px.
   clip (unlike hidden) cuts that off without turning the element into a scroll container. */
.stApp, [data-testid="stMain"] {{ overflow-x: clip; }}

/* nav bar: logo left, seasons as nav links */
.st-key-nav {{ position: relative; isolation: isolate; margin-top: -1rem; }}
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
.record .icon {{
  position: absolute; top: 20px; right: 20px; width: 48px; height: 48px; border-radius: 50%;
  display: grid; place-items: center; background: var(--mist); color: var(--blue);
  transition: background-color .2s ease, color .2s ease;
}}
.record:hover .icon {{ background: var(--blue); color: #fff; }}
.record .icon svg {{ width: 26px; height: 26px; }}
.record .name {{ font-size: 12px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }}
.record .wl {{ font-family: var(--display) !important; font-size: 60px; font-weight: 700; color: var(--blue); line-height: 1.1; margin-top: 6px; }}
.record .note {{ font-size: 13px; color: var(--muted); margin-top: 4px; }}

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
  .hero .sub {{ flex-direction: column; align-items: flex-start; gap: 2px; font-size: 20px; }}
  .hero .sub .dot {{ display: none; }}
  .st-key-nav [data-testid="stHorizontalBlock"] {{ gap: 0; }}
  .brand {{ height: 76px; }}
  .st-key-nav button[data-variant="pills"] {{ padding: 0 12px; height: 56px; }}
  .st-key-nav button[data-variant="pills"] p {{ font-size: 14px; }}
  .st-key-nav button[data-variant="pills"]::after {{ bottom: 4px; }}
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
/* small phones: keep all four seasons on screen instead of letting the row scroll */
@media (max-width: 440px) {{
  .st-key-nav [data-testid="stButtonGroup"] {{ gap: 0; justify-content: space-between; width: 100%; }}
  .st-key-nav button[data-variant="pills"] {{ padding: 0 4px; letter-spacing: 0; }}
  .st-key-nav button[data-variant="pills"] p {{ font-size: 13px; }}
  [data-testid="stTabs"] [role="tablist"] {{ gap: 12px; }}
  [data-testid="stTab"] {{ padding: 12px 0; }}
  [data-testid="stTab"]:hover {{ background: transparent; }}
  [data-testid="stTab"] p {{ font-size: 13px; }}
}}
@media (max-width: 360px) {{
  .st-key-nav button[data-variant="pills"] p {{ font-size: 12px; }}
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


def hero(season, items):
    """Season banner. items is a list of short labels shown under the title, split by gold dots."""
    sub = '<span class="dot"></span>'.join(f'<span>{escape(i)}</span>' for i in items)
    return (f'<div class="hero"><div class="eyebrow">UCLA Bruins season</div>'
            f'<div class="title">{escape(season)}</div><div class="sub">{sub}</div></div>')


# Line icons drawn on a 24px grid. They use currentColor, so CSS sets their color.
_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>')
ICONS = {
    # a football tilted 45 degrees, with a seam and laces
    "football": _SVG.format('<ellipse cx="12" cy="12" rx="10" ry="6" transform="rotate(-45 12 12)"/>'
                            '<path d="M9.5 14.5l5-5M9.5 12l2.5 2.5M11 10.5l2.5 2.5M12.5 9l2.5 2.5"/>'),
    "basketball": _SVG.format('<circle cx="12" cy="12" r="9"/><path d="M12 3v18M3 12h18"/>'
                              '<path d="M5.6 5.6c3.3 3.5 3.3 9.3 0 12.8M18.4 5.6c-3.3 3.5-3.3 9.3 0 12.8"/>'),
}


def record_card(name, record, note, icon=""):
    """icon is a key of ICONS, or '' for none."""
    icon_html = f'<div class="icon">{ICONS[icon]}</div>' if icon else ""
    return (f'<div class="record">{icon_html}<div class="name">{escape(name)}</div>'
            f'<div class="wl">{escape(record)}</div><div class="note">{escape(note)}</div></div>')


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


def game_row(dow, day, site, opponent, tag, opp_record, result, score, logo=""):
    side = {"Home": ("home", "Home"), "Away": ("away", "Away")}.get(site, ("neutral", "Neutral"))
    if result:
        res = f'<span class="badge {result}">{escape(result)}</span><span class="score">{escape(score)}</span>'
    else:
        res = '<span class="upcoming">Upcoming</span>'
    rec = escape(opp_record) if opp_record else "—"
    color = record_color(opp_record)
    rec_style = f' style="background:{color}"' if color else ""
    tag_html = f'<div class="tag">{escape(tag)}</div>' if tag else ""
    return (f'<div class="game"><div class="side {side[0]}">{side[1]}</div>'
            f'<div class="when"><div class="dow">{escape(dow)}</div><div class="day">{escape(day)}</div></div>'
            f'<div class="who">{logo}<div class="names"><div class="opp">{escape(opponent)}</div>{tag_html}</div></div>'
            f'<div class="rec"{rec_style}><div class="k">Opp. record</div><div class="v">{rec}</div></div>'
            f'<div class="res">{res}</div></div>')


SITES = {"Home": ("home", "Home"), "Away": ("away", "Away")}
SITE_SHORT = {"Home": "vs", "Away": "at"}


def next_game(when, site, opponent, opp_record, countdown, logo=""):
    """Featured card for the next unplayed game. when is a preformatted date and time,
    countdown a short phrase such as 'In 3 days'."""
    cls, label = SITES.get(site, ("neutral", "Neutral"))
    rec = escape(opp_record) if opp_record else "—"
    color = record_color(opp_record)
    rec_style = f' style="background:{color}"' if color else ""
    return (f'<div class="next"><div class="side {cls}">{label}</div>'
            f'<div class="body">{logo}<div><div class="k">Next game</div>'
            f'<div class="opp">{SITE_SHORT.get(site, "vs")} {escape(opponent)}</div>'
            f'<div class="when">{escape(when)}</div></div></div>'
            f'<div class="rec"{rec_style}><div class="k2">Opp. record</div><div class="v">{rec}</div></div>'
            f'<div class="count"><div class="k2">Game day</div><div class="v">{escape(countdown)}</div></div></div>')


def upcoming_row(dow, day, site, opponent, logo=""):
    """One compact row in the upcoming list. The left border color marks home, away or neutral."""
    cls = SITES.get(site, ("neutral", ""))[0]
    short = {"Home": "Home", "Away": "Away"}.get(site, "Neut.")
    return (f'<div class="up {cls}"><div class="d"><div class="dow">{escape(dow)}</div><div class="day">{escape(day)}</div></div>'
            f'<div class="o">{logo}<span>{escape(opponent)}</span></div><div class="s">{short}</div></div>')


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
