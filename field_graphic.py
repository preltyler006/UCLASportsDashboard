"""
Top-down football field graphic for the UCLA Sports Dashboard.

Standard library only. app.py calls photo_field(team_id) for each football box
score: it returns the photo-built field from assets/fields/<id>.svg and the photo
credit from <id>.json when tools/field_from_photo.py has made one, else None (the
box score then falls back to drawn_field(), the same field drawn in the team's
ESPN colors with its logo). field_svg() draws the field itself and is what the
generator builds on.

Geometry follows NCAA field markings: 120 x 53 1/3 yd, college hashes
60 ft from each sideline, numbers 2 yd tall with their tops 9 yd from the
sideline, direction arrows pointing to the nearer goal line.
"""

from __future__ import annotations

import base64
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
    logo_disc: bool = False,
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
    logo_disc     draw a white disc behind the midfield logo, so green or dark logos stay visible on turf
    """
    uid = hashlib.md5(f"{team_name}{logo_url}".encode()).hexdigest()[:8]
    turf_a, turf_b = turf or (TURF_A, TURF_B)
    ez = escape((team_name if endzone_text is None else endzone_text).upper())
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
    if logo_url and logo_disc:
        parts.append(f'<circle cx="{cx:.1f}" cy="{mid_y:.1f}" r="{0.62 * size:.1f}" fill="#ffffff" opacity="0.92"/>')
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


def _luminance(hex_color: str) -> float:
    """WCAG relative luminance of a '#rrggbb' color."""
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a: str, b: str) -> float:
    """WCAG contrast ratio between two '#rrggbb' colors, from 1 (same) to 21 (black on white)."""
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _hex(value: str, default: str) -> str:
    """ESPN stores colors as 'rrggbb' without the '#'; anything unreadable gets the default."""
    v = (value or "").strip().lstrip("#")
    return f"#{v.lower()}" if re.fullmatch(r"[0-9a-fA-F]{6}", v) else default


@lru_cache(maxsize=None)
def drawn_field(team_id: str, school: str, color: str, alt_color: str, logo_path: str = "") -> str:
    """A drawn field for a team without a photo-built one: end zones in its ESPN color, the school name
    in plain block letters in its alternate color (white or black instead when the two barely contrast,
    below 3:1) and its logo at midfield. Cached per team for the life of the server process."""
    endzone = _hex(color, "#003B5C")
    letters = _hex(alt_color, "#FFFFFF")
    if _contrast(endzone, letters) < 3:
        letters = "#FFFFFF" if _contrast(endzone, "#FFFFFF") >= _contrast(endzone, "#000000") else "#000000"
    logo = None
    if logo_path and Path(logo_path).exists():
        logo = "data:image/png;base64," + base64.b64encode(Path(logo_path).read_bytes()).decode()
    return field_svg(school, primary=endzone, secondary=letters, logo_url=logo, endzone_text=school, logo_disc=True)


def photo_field(team_id: str, folder: Path = FIELDS_DIR) -> tuple[str, str] | None:
    """(svg markup, photo credit) for a team's photo-built field, or None if there is none.
    The credit is "Photo: author, license", from the source block of <id>.json, or "" if the photo
    carries neither. Looks for the file every time, so a field generated while the server runs shows
    up without a restart; reading it is cached per file version."""
    p = Path(folder) / f"{team_id}.svg"
    if not p.exists():
        return None
    meta = p.with_suffix(".json")
    return _read_photo_field(p, p.stat().st_mtime, meta.stat().st_mtime if meta.exists() else None)


@lru_cache(maxsize=None)
def _read_photo_field(svg: Path, svg_mtime: float, meta_mtime: float | None) -> tuple[str, str]:
    """Read a field and its credit. The modification times are only cache keys, so an edited file is reread."""
    meta = svg.with_suffix(".json")
    src = json.loads(meta.read_text()).get("source", {}) if meta_mtime is not None else {}
    who = ", ".join(x for x in (src.get("author"), src.get("license")) if x)
    return svg.read_text(), f"Photo: {who}" if who else ""


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "field_preview.svg"
    with open(out, "w") as f:
        f.write(field_svg("Michigan", "#00274C", "#FFCB05"))
    print(out)
