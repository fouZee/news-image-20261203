# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/fouZee/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/fouZee/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the make.fun bounty `news-image-20261203`: one image summing up the world news of Thursday 3 December 2026.

"The World in One Day" is drawn as a newspaper front page. The lead story is Russia's overnight pounding of Ukraine — at least 25 dead, the German embassy and the National Opera House damaged in Kyiv — shown as a night skyline under drone streaks and bursts, with a 25+/90+/10 stat strip. Six panels cover the world mourning Warren Buffett, Xi's red-carpet welcome for Kim Jong Un in Beijing, hundreds feared dead in a migrant-boat capsizing off Mauritania, the US Senate voting to open the Epstein files, Nvidia grilled over AI chips reaching China, and India's vote on a bigger parliament. An "also today" strip adds the Sindarov–Gukesh world chess title match, the space arms race, the yen sliding past 160, and the UAE quitting Sudan mediation. Every fact is drawn from that day's BBC, Reuters, NPR and wire reporting; all artwork and text are rendered with PIL so the page stays legible at thumbnail size.

`generate.py` regenerates `entry.png` from scratch (Python 3 + Pillow, system DejaVu fonts). It is fully deterministic: fixed geometry, a seeded RNG for the skyline's lit windows, no clock or network input — two runs produce byte-identical output.

`main.ts` (Node 22, standard library only) checks the PNG signature, dimensions and size cap, then copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). The copy is byte-identical on every run.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
