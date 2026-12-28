#!/bin/bash
# Daily data refresh: run every scraper, test, and push the new data to main if anything changed.
# Run it from a home network (ESPN blocks cloud IPs). Scheduled on macOS by
# tools/com.uclasportsdashboard.refresh.plist; on Linux, a crontab line works the same:
#   0 9 * * * /path/to/UCLASportsDashboard/tools/daily_refresh.sh >> ~/ucla-refresh.log 2>&1
set -euo pipefail

cd "$(dirname "$0")/.."
echo "=== $(date '+%Y-%m-%d %H:%M:%S') refresh start"

# never touch work in progress: only run on a clean main
if [ "$(git branch --show-current)" != "main" ] || [ -n "$(git status --porcelain)" ]; then
    echo "skipped: not on a clean main branch"
    exit 0
fi
git pull --quiet --ff-only origin main

source .venv/bin/activate
year=$(date +%Y)
[ "$(date +%-m)" -lt 7 ] && year=$((year - 1))     # academic year starts in July

python scrapers/scrape_ucla.py
python scrapers/scrape_logos.py
python scrapers/scrape_news.py
python scrapers/scrape_boxscores.py
python scrapers/scrape_league.py "$year"           # current season only; earlier seasons are kept

# last_updated.txt changes on every run; commit only when real data changed
if [ -z "$(git status --porcelain -- data assets ':!data/last_updated.txt')" ]; then
    git checkout -- data
    echo "no new data"
    exit 0
fi

if ! pytest; then
    git checkout -- data assets
    git clean -fdq -- assets
    echo "tests failed: data discarded, nothing pushed"
    exit 1
fi

git add data assets
git commit --quiet -m "Refresh data"
git push --quiet origin main
echo "pushed $(git log -1 --format=%h)"
