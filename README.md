# The World in One Day — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b456-repo/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b456-repo/reward.svg)](https://make.fun/bounty/news-image-20261205)

A single 1024×1024 news sheet summarising Saturday 5 December 2026:
36 numbered stories, 13 illustrated scenes, a 7-number KPI strip, a
world map with numbered pins 1–13, an ALSO list (14–36) and a DATE
CHECK box. Every panel carries a status label — CONFIRMED, REPORTED
or CLAIM — so unverified claims are never presented as fact. Friday-night
events reported on Saturday are labelled with their Saturday status.

## How it works

- `gen.py` renders `entry.png` at build time with Pillow.
- `main.py` is standard-library only: it copies the committed
  `entry.png` into `$MAKEFUN_OUTPUT_DIR` (default `out/`).

## Run

```sh
python3 gen.py    # re-render entry.png (needs Pillow)
python3 main.py   # copy entry.png to the output directory
```
