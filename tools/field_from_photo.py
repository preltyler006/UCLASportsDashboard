"""
Build a team's field graphic from a real photo of their stadium.

What it does, per team:
  1. Finds candidate photos of the stadium on Wikimedia Commons (free API, no key,
     every image is openly licensed and comes with attribution info).
     You can skip the search and pass your own photo with --photo.
  2. Tries to find the field in each photo: straightens it, locates the evenly
     spaced 5-yard lines, the goal lines and the sidelines. Photos that are
     too angled to measure are skipped automatically.
  3. Cuts out both end zones, traces the lettering into vector shapes (so it
     keeps the stadium's real end zone font), and samples the end zone, letter
     and turf colors.
  4. Rebuilds a clean top-down field with field_graphic.field_svg(), drops the
     traced end zones in, and places the team's transparent logo at midfield.

Output (default folder <repo root>/assets/fields/, whatever the working directory),
named by ESPN team id so the dashboard can find it the way it finds assets/logos/<id>.png:
  <id>.svg           the finished graphic, shown in that team's home football box scores
  <id>.json          colors, source photo, author and license (keep this: the dashboard
                     prints the credit in the corner of the field, as the licenses require)
  <id>_debug.jpg     the straightened photo with the detected lines drawn on (not committed)

Examples:
  python tools/field_from_photo.py --team "Michigan" --stadium "Michigan Stadium" --espn-id 130
  python tools/field_from_photo.py --team "Michigan" --photo ~/Downloads/michigan_aerial.png --espn-id 130
  python tools/field_from_photo.py --batch tools/teams.json
      teams.json = [{"team": "Michigan", "stadium": "Michigan Stadium", "espn_id": 130}, ...]
      (optional per entry: "photo", "logo", "primary", "secondary", "flip": true)

Optional offline tool, not part of the app. Its extra dependency, OpenCV, is listed
in tools/requirements.txt: pip install -r tools/requirements.txt. Downloads use the standard library. Run it from a home network,
like the scrapers (ESPN blocks many cloud IPs).

Brand rule: it refuses to build a UCLA field. Tracing UCLA's end zone lettering
would imitate UCLA marks.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent  # repo root; this file lives in tools/
sys.path.insert(0, str(ROOT))
from field_graphic import FIELD_H, FIELD_W, M, S, field_svg, slugify  # noqa: E402

# Wikimedia throttles (HTTP 429) generic user agents hardest; its policy asks for a
# contact URL or email here if you run large batches.
UA = {"User-Agent": "field-graphic-generator/1.0 (Python urllib)"}
PAUSE = 2.0  # seconds between photo downloads, to stay under Wikimedia's rate limit
TEAM_PAUSE = 10.0  # seconds between teams in a batch, for the same reason
THUMB_WIDTH = 1920  # one of Wikimedia's standard thumbnail widths; others get rounded up or refused
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
ESPN_LOGO = "https://a.espncdn.com/i/teamlogos/ncaa/500/{id}.png"

# canonical rectified field: 1 px = 0.1 yd at scale 1; we work at 2x for tracing
CANON = 2
CW, CH = int(FIELD_W * CANON), int(FIELD_H * CANON)


# --------------------------------------------------------------------------- #
# 1. Finding photos
# --------------------------------------------------------------------------- #
@dataclass
class Photo:
    url: str
    title: str = ""
    page: str = ""
    author: str = ""
    license: str = ""


def _strip_html(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def fetch(url: str, timeout: int = 30, retries: int = 4) -> tuple[bytes, str]:
    """GET a URL, returning (body, content type). On HTTP 429 (Wikimedia rate limiting) it waits and retries,
    for as long as the Retry-After header asks or else 10, 20, 40 seconds."""
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(), r.headers.get_content_type()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == retries:
                raise
            wait = e.headers.get("Retry-After", "")
            wait = int(wait) if wait.isdigit() else 10 * 2 ** attempt
            print(f"    rate limited, waiting {wait}s")
            time.sleep(wait)
    raise AssertionError("unreachable")


def search_commons(stadium: str, limit: int = 10) -> list[Photo]:
    """Search Wikimedia Commons for photos of a stadium, aerial shots first. The name
    is quoted so "Michigan Stadium" doesn't match every stadium in Michigan."""
    seen, out = set(), []
    name = f'"{stadium}"'
    for q in (f"{name} aerial", f"{name} from above", f"{name} field", name):
        params = {
            "action": "query", "format": "json", "generator": "search",
            "gsrnamespace": 6, "gsrsearch": f"{q} filetype:bitmap", "gsrlimit": limit,
            "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": THUMB_WIDTH,
        }
        body, _ = fetch(f"{COMMONS_API}?{urllib.parse.urlencode(params)}", timeout=20)
        pages = json.loads(body).get("query", {}).get("pages", {})
        for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
            info = (p.get("imageinfo") or [{}])[0]
            if info.get("width", 0) < 1000 or p["title"] in seen:
                continue
            seen.add(p["title"])
            meta = info.get("extmetadata", {})
            out.append(Photo(
                url=info.get("thumburl") or info["url"],
                title=p["title"],
                page=info.get("descriptionurl", ""),
                author=_strip_html(meta.get("Artist", {}).get("value", "")),
                license=meta.get("LicenseShortName", {}).get("value", ""),
            ))
    return out


def load_image(src: str) -> np.ndarray | None:
    """Read a photo from a path or URL; None if it can't be decoded."""
    if re.match(r"^https?://", src):
        body, _ = fetch(src)
        return cv2.imdecode(np.frombuffer(body, np.uint8), cv2.IMREAD_COLOR)
    return cv2.imread(str(Path(src).expanduser()), cv2.IMREAD_COLOR)


# --------------------------------------------------------------------------- #
# 2. Finding the field in a photo
# --------------------------------------------------------------------------- #
class NoField(Exception):
    pass


def _green_mask(img: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv, (33, 50, 45), (90, 255, 255))


def _white_mask(img: np.ndarray) -> np.ndarray:
    """White paint that sits on or next to turf (ignores white seats, signs, sky)."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 1] < 60) & (hsv[..., 2] > 180)).astype(np.uint8) * 255
    near_turf = cv2.dilate(_green_mask(img), np.ones((9, 9), np.uint8))
    return cv2.bitwise_and(white, near_turf)


def _dominant_angle(white: np.ndarray) -> float:
    h, w = white.shape
    lines = cv2.HoughLinesP(white, 1, np.pi / 360, 80, minLineLength=min(h, w) // 6, maxLineGap=8)
    if lines is None or len(lines) < 10:
        raise NoField("not enough straight white lines")
    l = lines.reshape(-1, 4).astype(float)
    ang = np.degrees(np.arctan2(l[:, 3] - l[:, 1], l[:, 2] - l[:, 0])) % 90
    wts = np.hypot(l[:, 2] - l[:, 0], l[:, 3] - l[:, 1])
    hist, edges = np.histogram(ang, bins=180, range=(0, 90), weights=wts)
    a = edges[np.argmax(hist)] + 0.25
    return a - 90 if a > 45 else a


def _rotate(img: np.ndarray, deg: float) -> np.ndarray:
    h, w = img.shape[:2]
    R = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    return cv2.warpAffine(img, R, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def _peaks(profile: np.ndarray, min_frac: float, min_gap: int) -> list[int]:
    if profile.max() <= 0:             # no paint at all
        return []
    thr = profile.max() * min_frac
    idx = np.where(profile >= thr)[0]
    if len(idx) == 0:
        return []
    groups, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 2:
            cur.append(i)
        else:
            groups.append(cur)
            cur = [i]
    groups.append(cur)
    pk = [int(round(np.average(g, weights=profile[g]))) for g in groups]
    merged = []
    for p in pk:
        if merged and p - merged[-1] < min_gap:
            continue
        merged.append(p)
    return merged


def _yard_line_run(peaks: list[int]) -> tuple[list[float], float]:
    """Longest run of evenly spaced peaks (the 5-yard lines). Allows the odd
    missing line, since numbers and logos can interrupt a yard line."""
    best, best_hits, best_d = [], 0, 0.0
    n = len(peaks)
    arr = np.array(peaks, float)
    for i in range(n):
        for j in range(i + 1, min(n, i + 5)):
            d = arr[j] - arr[i]
            if d < 8:
                continue
            tol = max(2.0, 0.07 * d)
            run, hits, last, misses = [arr[i], arr[j]], 2, arr[j], 0
            while misses < 2 and len(run) < 21:
                exp = last + d
                near = arr[np.abs(arr - exp) <= tol]
                if len(near):
                    last = float(near[0]); hits += 1; misses = 0
                else:
                    last = exp; misses += 1
                run.append(last)
            while misses and len(run) > 2:     # drop trailing guesses
                run.pop(); misses -= 1
            if hits > best_hits:
                best, best_hits = run, hits
                best_d = (run[-1] - run[0]) / (len(run) - 1)
    return best, best_d


@dataclass
class Detection:
    rectified: np.ndarray        # CW x CH, end line to end line, sideline to sideline
    debug: np.ndarray


def find_field(img: np.ndarray) -> Detection:
    h0, w0 = img.shape[:2]
    if max(h0, w0) > 2400:
        s = 2400 / max(h0, w0)
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)

    rot = _rotate(img, _dominant_angle(_white_mask(img)))
    white = _white_mask(rot)

    # Try both orientations: yard lines vertical, or rotated 90 degrees.
    for k in (0, 1):
        im = np.ascontiguousarray(np.rot90(rot, k)) if k else rot
        wm = np.ascontiguousarray(np.rot90(white, k)) if k else white
        H, W = wm.shape
        vert = cv2.morphologyEx(wm, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(15, H // 12))))
        col = vert.sum(axis=0).astype(float)
        col = np.convolve(col, np.ones(3) / 3, mode="same")
        run, d = _yard_line_run(_peaks(col, 0.15, 6))
        if len(run) < 13:          # need most of the field visible
            continue

        # Sidelines: long horizontal white runs, ~10.67 spacings apart.
        r0, r1 = int(run[0]), int(run[-1])
        horz = cv2.morphologyEx(wm, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(15, int(4 * d)), 1)))
        row = horz[:, r0:r1].sum(axis=1).astype(float)
        rpk = _peaks(row, 0.3, 4)
        want = (160 / 3) / 5 * d
        pair = None
        for a in rpk:
            for b in rpk:
                if b <= a:
                    continue
                err = abs((b - a) - want) / want
                if err < 0.12 and (pair is None or err < pair[0]):
                    pair = (err, a, b)
        if pair is None:
            ys = np.where(vert[:, int(round((r0 + r1) / 2))] > 0)[0]
            if len(ys) == 0:
                continue
            mid = (ys.min() + ys.max()) / 2
            pair = (0, mid - want / 2, mid + want / 2)
        _, y0, y1 = pair

        # The run may be missing lines at either end, so try every way of
        # fitting it into the 21 lines from goal line to goal line. The right
        # fit has turf between the goal lines and painted end zones outside.
        py = CANON * S
        best = None
        for left_extra in range(0, 21 - len(run) + 1):
            g0 = run[0] - left_extra * d
            x0, x1 = g0 - 2 * d, g0 + 22 * d
            src = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
            dst = np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]])
            P = cv2.getPerspectiveTransform(src, dst)
            rect = cv2.warpPerspective(im, P, (CW, CH), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0))
            play = _green_mask(rect[:, int(11 * py):int(109 * py)]).mean() / 255
            ez = (_green_mask(rect[:, int(1 * py):int(9 * py)]).mean()
                  + _green_mask(rect[:, int(111 * py):int(119 * py)]).mean()) / 2 / 255
            score = play - ez
            if play > 0.6 and ez < 0.35 and (best is None or score > best[0]):
                best = (score, rect, g0, x0, x1)
        if best is None:
            continue
        _, rect, g0, x0, x1 = best

        dbg = im.copy()
        for i in range(21):
            x = int(round(g0 + i * d))
            cv2.line(dbg, (x, int(y0)), (x, int(y1)), (0, 0, 255), 1)
        cv2.rectangle(dbg, (int(x0), int(y0)), (int(x1), int(y1)), (255, 0, 255), 2)
        return Detection(rect, dbg)

    raise NoField("couldn't find 5-yard lines (photo probably isn't top-down)")


# --------------------------------------------------------------------------- #
# 3. End zones, lettering and colors
# --------------------------------------------------------------------------- #
def _hex(bgr) -> str:
    b, g, r = (int(np.clip(c, 0, 255)) for c in bgr)
    return f"#{r:02x}{g:02x}{b:02x}"


def _boost(bgr, sat=1.25, val=1.08):
    hsv = cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2HSV).astype(float)[0, 0]
    hsv[1] = min(255, hsv[1] * sat)
    hsv[2] = min(255, hsv[2] * val)
    return cv2.cvtColor(np.uint8([[hsv]]), cv2.COLOR_HSV2BGR)[0, 0]


@dataclass
class EndZone:
    bg: np.ndarray
    fg: np.ndarray
    mask: np.ndarray                  # letters, in canonical px, full end zone size
    x_yd: float                       # left edge of the end zone in yards


def extract_endzone(rect: np.ndarray, left: bool) -> EndZone:
    py = CANON * S                     # px per yard in the rectified image
    pad = int(0.55 * py)               # stay inside the painted boundary / goal line
    x0 = 0 if left else int(110 * py)
    crop = rect[pad:CH - pad, x0 + pad:x0 + int(10 * py) - pad]
    lab = cv2.cvtColor(crop, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)

    _, labels, centers = cv2.kmeans(lab, 3, None,
                                    (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5),
                                    4, cv2.KMEANS_PP_CENTERS)
    labels = labels.ravel()
    counts = np.bincount(labels, minlength=3)
    bg_i = int(np.argmax(counts))
    dist = np.linalg.norm(centers - centers[bg_i], axis=1)
    order = [i for i in np.argsort(-dist) if i != bg_i]
    # letters: the cluster most different from the background that isn't a sliver
    fg_i = next((i for i in order if counts[i] > 0.04 * counts.sum()), order[0])

    pix = crop.reshape(-1, 3)
    bg = np.median(pix[labels == bg_i], axis=0)
    fg = np.median(pix[labels == fg_i], axis=0)

    m = (labels == fg_i).reshape(crop.shape[:2]).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # Heal thin dark streaks across the paint (goal post / cable shadows, seams).
    # Only gaps under ~0.35 yd close; real letter spacing is ~1 yd, so letters
    # stay separate.
    heal = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(0.35 * CANON * S) | 1,) * 2)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, heal)
    # drop specks (players, shadows, stray paint)
    n, lab_cc, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    min_area = 0.002 * m.size
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_area:
            keep[lab_cc == i] = 255

    full = np.zeros((CH, int(10 * py)), np.uint8)
    full[pad:CH - pad, pad:int(10 * py) - pad] = keep
    if keep.sum() < 0.03 * 255 * keep.size:
        raise NoField("end zone has no readable lettering")
    return EndZone(bg=bg, fg=fg, mask=full, x_yd=0.0 if left else 110.0)


def trace_mask(mask: np.ndarray, x_yd: float, color: str) -> str:
    """Vectorize a binary mask into one SVG path in field_graphic's viewBox."""
    up = 4
    big = cv2.resize(mask, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), up * 1.2)
    _, big = cv2.threshold(big, 127, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(big, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    k = 1.0 / (CANON * up)                     # canonical px -> viewBox units
    ox, oy = M + x_yd * S, M
    d = []
    for c in contours:
        if cv2.contourArea(c) < (up * 2) ** 2:
            continue
        c = cv2.approxPolyDP(c, up * 0.7, True).reshape(-1, 2)
        pts = " ".join(f"{ox + x * k:.1f},{oy + y * k:.1f}" for x, y in c)
        d.append(f"M{pts}Z")
    return f'<path d="{"".join(d)}" fill="{color}" fill-rule="evenodd"/>'


def turf_colors(rect: np.ndarray) -> tuple[str, str]:
    py = CANON * S
    mid = rect[int(2 * py):CH - int(2 * py), int(12 * py):int(108 * py)]
    hsv = cv2.cvtColor(mid, cv2.COLOR_BGR2HSV).reshape(-1, 3)
    green = mid.reshape(-1, 3)[(hsv[:, 0] > 30) & (hsv[:, 0] < 90) & (hsv[:, 1] > 50)]
    base = np.median(green, axis=0) if len(green) else np.array([57, 140, 63])
    a = _boost(base, 1.08, 1.06)
    b = _boost(base, 1.08, 1.16)
    return _hex(a), _hex(b)


# --------------------------------------------------------------------------- #
# 4. Logo + assembly
# --------------------------------------------------------------------------- #
def logo_data_uri(src: str | None) -> str | None:
    """Embed the logo so the SVG works offline and in exports. Keeps transparency."""
    if not src:
        return None
    if re.match(r"^https?://", src):
        data, ctype = fetch(src, timeout=20)
    else:
        p = Path(src).expanduser()
        data = p.read_bytes()
        ctype = "image/svg+xml" if p.suffix.lower() == ".svg" else "image/png"
    return f"data:{ctype};base64,{base64.b64encode(data).decode()}"


def logo_from_photo(rect: np.ndarray) -> str | None:
    """Cut the painted midfield logo out of the photo with a transparent background."""
    py = CANON * S
    cx, cy = int(60 * py), CH // 2
    hw, hh = int(10 * py), int(9 * py)
    crop = rect[cy - hh:cy + hh, cx - hw:cx + hw]
    paint = cv2.bitwise_not(_green_mask(crop))
    paint = cv2.morphologyEx(paint, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))   # drop yard/hash lines
    n, lab, st, cen = cv2.connectedComponentsWithStats(paint)
    if n < 2:
        return None
    # keep blobs that are big and near the middle
    keep = np.zeros_like(paint)
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a > 0.01 * paint.size and abs(cen[i][0] - hw) < hw * 0.6 and abs(cen[i][1] - hh) < hh * 0.6:
            keep[lab == i] = 255
    if keep.sum() == 0:
        return None
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    ys, xs = np.where(keep > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    alpha = cv2.GaussianBlur(keep, (0, 0), 0.8)[y0:y1, x0:x1]
    rgba = cv2.cvtColor(crop[y0:y1, x0:x1], cv2.COLOR_BGR2BGRA)
    rgba[..., 3] = alpha
    rgba = cv2.resize(rgba, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    ok, buf = cv2.imencode(".png", rgba)
    return f"data:image/png;base64,{base64.b64encode(buf.tobytes()).decode()}" if ok else None


def build_from_detection(team: str, det: Detection, logo: str | None,
                         primary: str | None, secondary: str | None) -> tuple[str, dict]:
    zones = [extract_endzone(det.rectified, True), extract_endzone(det.rectified, False)]
    ez_bg = primary or _hex(_boost(np.mean([z.bg for z in zones], axis=0)))
    ez_fg = secondary or _hex(_boost(np.mean([z.fg for z in zones], axis=0)))
    paths = "".join(trace_mask(z.mask, z.x_yd, ez_fg) for z in zones)
    t1, t2 = turf_colors(det.rectified)
    if not logo:
        logo = logo_from_photo(det.rectified)
    svg = field_svg(team, primary=ez_bg, secondary=ez_fg, logo_url=logo,
                    endzone_markup=paths, turf=(t1, t2))
    return svg, {"endzone": ez_bg, "lettering": ez_fg, "turf": [t1, t2]}


def run_team(team: str, stadium: str | None, photo: str | None, espn_id: int | None,
             logo: str | None, primary: str | None, secondary: str | None,
             out_dir: Path, flip: bool = False) -> bool:
    out_dir.mkdir(parents=True, exist_ok=True)
    # the dashboard finds fields by ESPN team id, like assets/logos/<id>.png; without one, fall back to the name
    slug = str(espn_id) if espn_id else slugify(team)
    if not espn_id:
        print("  ! no --espn-id: the file is named by team, and the dashboard will not pick it up")
    logo_src = logo or (ESPN_LOGO.format(id=espn_id) if espn_id else None)
    try:
        logo_uri = logo_data_uri(logo_src)
    except OSError as e:
        print(f"  ! couldn't load logo ({e}); continuing without it")
        logo_uri = None

    try:
        candidates = [Photo(url=photo, title=Path(photo).name)] if photo else search_commons(stadium or team)
    except OSError as e:
        print(f"  ! photo search failed ({e})")
        return False
    if not candidates:
        print(f"  ! no photos found for {stadium or team}")
        return False

    for i, c in enumerate(candidates):
        print(f"  trying {c.title or c.url}")
        if i and not photo:
            time.sleep(PAUSE)
        try:
            img = load_image(c.url)
            if img is None:
                raise NoField("couldn't read image")
            det = find_field(img)
            if flip:
                det.rectified = cv2.rotate(det.rectified, cv2.ROTATE_180)
            svg, colors = build_from_detection(team, det, logo_uri, primary, secondary)
        except (NoField, cv2.error, OSError) as e:
            print(f"    skipped: {e}")
            continue
        (out_dir / f"{slug}.svg").write_text(svg)
        cv2.imwrite(str(out_dir / f"{slug}_debug.jpg"), det.debug)
        meta = {"team": team, "stadium": stadium, "colors": colors,
                "source": {"title": c.title, "url": c.url, "page": c.page,
                           "author": c.author, "license": c.license}}
        (out_dir / f"{slug}.json").write_text(json.dumps(meta, indent=2))
        print(f"  ✓ wrote {out_dir / (slug + '.svg')}")
        return True

    print("  ✗ none of the photos were top-down enough. Find an aerial shot and pass it with --photo.")
    return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--team")
    ap.add_argument("--stadium", help="stadium name to search for, e.g. 'Michigan Stadium'")
    ap.add_argument("--photo", help="use this photo (path or URL) instead of searching")
    ap.add_argument("--espn-id", type=int, help="ESPN team id, used to fetch the transparent logo")
    ap.add_argument("--logo", help="logo path or URL (overrides --espn-id). With neither, "
                                   "the midfield logo is cut out of the photo itself")
    ap.add_argument("--primary", help="force end zone color, e.g. '#00274C'")
    ap.add_argument("--secondary", help="force lettering color, e.g. '#FFCB05'")
    ap.add_argument("--flip", action="store_true", help="turn the result 180 degrees (if it came out upside down)")
    ap.add_argument("--batch", help="JSON list of {team, stadium, espn_id, photo?, primary?, secondary?}")
    ap.add_argument("--out", default=str(ROOT / "assets" / "fields"), help="output folder (default: assets/fields)")
    a = ap.parse_args(argv)
    out = Path(a.out)

    jobs = json.loads(Path(a.batch).read_text()) if a.batch else [{
        "team": a.team, "stadium": a.stadium, "photo": a.photo, "espn_id": a.espn_id,
        "logo": a.logo, "primary": a.primary, "secondary": a.secondary, "flip": a.flip}]
    if not all(j.get("team") for j in jobs):
        ap.error("--team (or 'team' in every batch entry) is required")
    if any(slugify(j["team"]).startswith("ucla") or str(j.get("espn_id")) == "26" for j in jobs):
        ap.error("no UCLA fields: tracing UCLA's end zone lettering would imitate UCLA marks")

    ok = 0
    for n, j in enumerate(jobs):
        if n:
            time.sleep(TEAM_PAUSE)
        print(f"{j['team']}:")
        ok += run_team(j["team"], j.get("stadium"), j.get("photo"), j.get("espn_id"),
                       j.get("logo"), j.get("primary"), j.get("secondary"), out, j.get("flip", False))
    print(f"\n{ok}/{len(jobs)} fields built")
    return 0 if ok == len(jobs) else 1


if __name__ == "__main__":
    sys.exit(main())
