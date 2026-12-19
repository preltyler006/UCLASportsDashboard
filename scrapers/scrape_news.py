"""
Scrape recent UCLA football, men's basketball and women's basketball headlines
from the uclabruins.com RSS feeds.

Usage:
    python scrapers/scrape_news.py

Writes data/news.csv (sport, published, title, link), newest first. Only the
headline, date and link are stored, never article text or images: the
dashboard links out to the full story. Standard library only. If a feed
fails, the previous rows for that sport are kept.
"""
import csv
import gzip
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

# dashboard sport key: (feed path on uclabruins.com, the feed's own sport label)
FEEDS = {
    "football": ("football", "Football"),
    "mbb": ("mens-basketball", "Men's Basketball"),
    "wbb": ("womens-basketball", "Women's Basketball"),
}
URL = "https://uclabruins.com/sports/{path}/rss"
PER_SPORT = 8
OUT = Path(__file__).resolve().parent.parent / "data" / "news.csv"
FIELDS = ["sport", "published", "title", "link"]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ucla-sports-mvp/0.1", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    return gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw


def headlines(key):
    """Latest articles for one sport. Videos, galleries and stories cross-posted from other sports are skipped."""
    path, label = FEEDS[key]
    rows = []
    for item in ET.fromstring(fetch(URL.format(path=path))).iter("item"):
        if (item.findtext("type") or "default") != "default" or (item.findtext("sports") or label) != label:
            continue
        title, link, date = (item.findtext(t, "").strip() for t in ("title", "link", "pubDate"))
        if not (title and link and date):
            continue
        published = parsedate_to_datetime(date).strftime("%Y-%m-%dT%H:%MZ")
        rows.append({"sport": key, "published": published, "title": title, "link": link})
        if len(rows) == PER_SPORT:
            break
    return rows


def main():
    old = list(csv.DictReader(OUT.open())) if OUT.exists() else []
    rows = []
    for key in FEEDS:
        try:
            rows += headlines(key)
        except Exception as e:
            print(f"warn: {key}: {e}; keeping previous headlines", file=sys.stderr)
            rows += [r for r in old if r["sport"] == key]
    rows.sort(key=lambda r: r["published"], reverse=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} headlines to {OUT}")


if __name__ == "__main__":
    main()
