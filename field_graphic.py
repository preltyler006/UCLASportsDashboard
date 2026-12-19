"""
Top-down football field graphic for the UCLA Sports Dashboard.

Standard library only. app.py calls photo_field(team_id) for each football box
score: it returns the photo-built field from assets/fields/<id>.svg and the photo
credit from <id>.json when tools/field_from_photo.py has made one, else None (the
box score then keeps its small CSS field). field_svg() draws a plain field and is
what the generator builds on.

Geometry follows NCAA field markings: 120 x 53 1/3 yd, college hashes
60 ft from each sideline, numbers 2 yd tall with their tops 9 yd from the
sideline, direction arrows pointing to the nearer goal line.
"""

from __future__ import annotations

import hashlib
import json
import re
from functools import lru_cache
from html import escape
from pathlib import Path

FIELDS_DIR = Path(__file__).resolve().parent / "assets" / "fields"

S = 10.0            # px per yard in the viewBox
M = 4.0 * S         # surround margin around the field
FIELD_W = 120 * S
FIELD_H = (160 / 3) * S   # 53 1/3 yd

TURF_A = "#3f8c39"
TURF_B = "#47963f"
SURROUND = "#2f6b2c"
LINE = "#ffffff"
POST = "#f4d03f"
NUM_FONT = "'Arial Black','Helvetica Neue',Helvetica,Arial,sans-serif"


def _x(yd: float) -> float:
    return M + yd * S


def _y(yd: float) -> float:
    return M + yd * S


def _num_block(x: float, cy: float, label: str, upside_down: bool) -> str:
    """Yard number split across the line: first digit left, second right."""
    fs = 3.3 * S          # slightly oversized vs. regulation so it reads at small sizes
    gap = 0.45 * S
    d1, d2 = label[0], label[1]
    txt = (
        f'<text x="{x - gap:.1f}" y="{cy:.1f}" text-anchor="end" '
        f'dominant-baseline="central">{d1}</text>'
        f'<text x="{x + gap:.1f}" y="{cy:.1f}" text-anchor="start" '
        f'dominant-baseline="central">{d2}</text>'
    )
    rot = f' transform="rotate(180 {x:.1f} {cy:.1f})"' if upside_down else ""
    return (f'<g font-family="{NUM_FONT}" font-weight="900" font-size="{fs:.1f}" '
            f'fill="{LINE}"{rot}>{txt}</g>')


def _arrow(x: float, cy: float, pointing_left: bool) -> str:
    off = 3.6 * S          # clear of the digit
    w, h = 0.75 * S, 0.45 * S
    if pointing_left:
        tip = x - off - w
        pts = f"{tip:.1f},{cy:.1f} {tip + w:.1f},{cy - h:.1f} {tip + w:.1f},{cy + h:.1f}"
    else:
        tip = x + off + w
        pts = f"{tip:.1f},{cy:.1f} {tip - w:.1f},{cy - h:.1f} {tip - w:.1f},{cy + h:.1f}"
    return f'<polygon points="{pts}" fill="{LINE}"/>'


def field_svg(
    team_name: str,
    primary: str = "#2774AE",
    secondary: str = "#FFD100",
    logo_url: str | None = None,
    endzone_text: str | None = None,
    caption: str | None = None,
    max_width: int = 900,
    endzone_markup: str | None = None,
    turf: tuple[str, str] | None = None,
) -> str:
    """Return an inline <svg> string of the home team's field.

    team_name     used for alt text and, by default, the end zone lettering
    primary       end zone fill (team's dark color)
    secondary     end zone lettering (team's accent color)
    logo_url      optional transparent logo drawn straight on the turf at midfield
                  (URL or data: URI). Nothing is drawn at midfield without it.
    endzone_text  override for the end zone lettering
    caption       optional small label under the midfield logo, e.g. "MICH HOME FIELD"
    endzone_markup  SVG shapes to use as end zone lettering instead of plain text
                  (field_from_photo.py traces these from a real stadium photo)
    turf          (stripe_a, stripe_b) colors; defaults to a standard green
    """
    uid = hashlib.md5(f"{team_name}{logo_url}".encode()).hexdigest()[:8]
    turf_a, turf_b = turf or (TURF_A, TURF_B)
    ez = escape((endzone_text or team_name).upper())
    W = FIELD_W + 2 * M
    H = FIELD_H + 2 * M
    mid_y = _y(80 / 3)
    parts: list[str] = []

    # surround + field base
    parts.append(f'<rect width="{W:.1f}" height="{H:.1f}" rx="{1.2 * S:.1f}" fill="{SURROUND}"/>')

    # mowing stripes, 5 yd wide, goal line to goal line
    for i in range(20):
        c = turf_a if i % 2 == 0 else turf_b
        parts.append(f'<rect x="{_x(10 + 5 * i):.1f}" y="{_y(0):.1f}" width="{5 * S:.1f}" '
                     f'height="{FIELD_H:.1f}" fill="{c}"/>')

    # end zones
    for x0 in (0, 110):
        parts.append(f'<rect x="{_x(x0):.1f}" y="{_y(0):.1f}" width="{10 * S:.1f}" '
                     f'height="{FIELD_H:.1f}" fill="{escape(primary)}"/>')

    # end zone lettering: traced shapes from a photo if we have them,
    # otherwise plain text (left reads bottom-to-top, right top-to-bottom)
    if endzone_markup:
        parts.append(endzone_markup)
    letter_len = min(42 * S, len(ez) * 5.2 * S)   # don't over-stretch short names
    for cx, ang in (((_x(5), -90), (_x(115), 90)) if not endzone_markup else ()):
        parts.append(
            f'<text x="{cx:.1f}" y="{mid_y:.1f}" transform="rotate({ang} {cx:.1f} {mid_y:.1f})" '
            f'text-anchor="middle" dominant-baseline="central" font-family="{NUM_FONT}" '
            f'font-weight="900" font-size="{6.8 * S:.1f}" fill="{escape(secondary)}" '
            f'stroke="{LINE}" stroke-width="{0.12 * S:.1f}" paint-order="stroke" '
            f'textLength="{letter_len:.1f}" lengthAdjust="spacingAndGlyphs">{ez}</text>'
        )

    lines: list[str] = []
    # 5-yard lines
    for yd in range(15, 110, 5):
        lines.append(f'<line x1="{_x(yd):.1f}" y1="{_y(0):.1f}" x2="{_x(yd):.1f}" '
                     f'y2="{_y(160 / 3):.1f}" stroke-width="2.4"/>')
    # 1-yard ticks: along both sidelines and at both hash rows
    hashes = (20.0, 160 / 3 - 20.0)
    for yd in range(11, 110):
        if yd % 5 == 0:
            continue
        x = _x(yd)
        for a, b in ((0.25, 1.05), (160 / 3 - 1.05, 160 / 3 - 0.25)):
            lines.append(f'<line x1="{x:.1f}" y1="{_y(a):.1f}" x2="{x:.1f}" y2="{_y(b):.1f}" stroke-width="2"/>')
        for hy in hashes:
            lines.append(f'<line x1="{x:.1f}" y1="{_y(hy - 0.4):.1f}" x2="{x:.1f}" '
                         f'y2="{_y(hy + 0.4):.1f}" stroke-width="2"/>')
    # try marks, 3 yd out (college)
    for yd in (13, 107):
        lines.append(f'<line x1="{_x(yd):.1f}" y1="{mid_y - 0.5 * S:.1f}" x2="{_x(yd):.1f}" '
                     f'y2="{mid_y + 0.5 * S:.1f}" stroke-width="2"/>')
    # goal lines
    for yd in (10, 110):
        lines.append(f'<line x1="{_x(yd):.1f}" y1="{_y(0):.1f}" x2="{_x(yd):.1f}" '
                     f'y2="{_y(160 / 3):.1f}" stroke-width="4"/>')
    parts.append(f'<g stroke="{LINE}" stroke-linecap="butt">{"".join(lines)}</g>')

    # boundary (sidelines + end lines)
    parts.append(f'<rect x="{_x(0):.1f}" y="{_y(0):.1f}" width="{FIELD_W:.1f}" height="{FIELD_H:.1f}" '
                 f'fill="none" stroke="{LINE}" stroke-width="{0.7 * S:.1f}"/>')

    # yard numbers + arrows
    top_cy = _y(8.0)
    bot_cy = _y(160 / 3 - 8.0)
    for yd in range(20, 110, 10):
        label = str(min(yd - 10, 110 - yd))
        x = _x(yd)
        parts.append(_num_block(x, bot_cy, label, upside_down=False))
        parts.append(_num_block(x, top_cy, label, upside_down=True))
        if label != "50":
            left = yd < 60
            # arrows sit at the inner (top-of-number) edge
            parts.append(_arrow(x, _y(160 / 3 - 8.65), left))
            parts.append(_arrow(x, _y(8.65), left))

    # goal posts, top-down: crossbar 18'6" wide just behind each end line
    half = (18.5 / 3) / 2 * S
    for xe, d in ((_x(0), -1), (_x(120), 1)):
        xb = xe + d * 1.3 * S
        parts.append(f'<line x1="{xb:.1f}" y1="{mid_y - half:.1f}" x2="{xb:.1f}" y2="{mid_y + half:.1f}" '
                     f'stroke="{POST}" stroke-width="4" stroke-linecap="round"/>')
        parts.append(f'<line x1="{xb:.1f}" y1="{mid_y:.1f}" x2="{xb + d * 1.6 * S:.1f}" y2="{mid_y:.1f}" '
                     f'stroke="{POST}" stroke-width="4" stroke-linecap="round"/>')

    # midfield logo
    cx = _x(60)
    size = 11 * S
    if logo_url:
        parts.append(f'<image href="{escape(logo_url)}" x="{cx - size / 2:.1f}" y="{mid_y - size / 2:.1f}" '
                     f'width="{size:.1f}" height="{size:.1f}" preserveAspectRatio="xMidYMid meet"/>')
    if caption:
        parts.append(f'<text x="{cx:.1f}" y="{_y(38.2):.1f}" text-anchor="middle" dominant-baseline="central" '
                     f'font-family="Helvetica,Arial,sans-serif" font-weight="700" font-size="{1.5 * S:.1f}" '
                     f'letter-spacing="2" fill="{LINE}" opacity="0.9">{escape(caption.upper())}</text>')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" '
        f'role="img" aria-label="{escape(team_name)} home field" id="field-{uid}" '
        f'style="width:100%;max-width:{max_width}px;height:auto;display:block;">'
        + "".join(parts) + "</svg>"
    )


def slugify(name: str) -> str:
    """File name stem for a team: "Texas A&M" -> "texas-a-m"."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


@lru_cache(maxsize=None)
def photo_field(team_id: str, folder: Path = FIELDS_DIR) -> tuple[str, str] | None:
    """(svg markup, photo credit) for a team's photo-built field, or None if there is none.
    Cached: each file is read once per server process. The credit is "Photo: author, license",
    from the source block of <id>.json, or "" if the photo carries neither."""
    p = Path(folder) / f"{team_id}.svg"
    if not p.exists():
        return None
    meta = p.with_suffix(".json")
    src = json.loads(meta.read_text()).get("source", {}) if meta.exists() else {}
    who = ", ".join(x for x in (src.get("author"), src.get("license")) if x)
    return p.read_text(), f"Photo: {who}" if who else ""


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "field_preview.svg"
    with open(out, "w") as f:
        f.write(field_svg("Michigan", "#00274C", "#FFCB05"))
    print(out)
