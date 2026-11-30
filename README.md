# The World in One Day — 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/sintaameliaa-mee/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/sintaameliaa-mee/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that draws one newspaper front page summing up 29 November 2026
world news — 46 verified stories on a single 1024×1024 page:

- **3 illustrated leads:** Spain turns right (PP wins, Sánchez concedes),
  Taiwan votes nuclear power back, Myanmar airstrikes kill 70+.
- **10 headline cards:** Netanyahu–Eisenkot talks, the drone war, the Iran
  blockade standoff, Pakistan troops to Saudi Arabia, OPEC+, Bitcoin ETFs,
  Crete arrivals, the LA quake, Italy's Davis Cup, Nvidia in Congress.
- **33 numbered briefs** and a world map with pins on the day's hotspots.

## How it works

`main.py` (Python 3.13, stdlib only, no network) draws everything with code:
a hand-built 5×7 bitmap font, a pure-Python PNG encoder, code-drawn
illustrations (ballot box, atom, house and flame), and simplified continent
polygons for the map. No external assets. Deterministic — two runs write
byte-identical PNGs.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

Output: one PNG, 1024×1024, well under the 1 MiB limit.
Peak memory measured locally: ~23 MB (limit 512 MB).

## Sources

Every story verified against a primary source (Reuters, AP, BBC, CNN, AFP,
Al Jazeera, France 24, NASA, ITLOS, WHO) on 29–30 Nov 2026. Full list with
sources: `news29-story-list.md` in the workspace.
