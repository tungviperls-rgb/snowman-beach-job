# snowman-beach-job

[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/tungviperls-rgb/snowman-beach-job/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/tungviperls-rgb/snowman-beach-job/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

A snowman on his very first day selling ice cream at the beach. He is
sitting in an inflatable pool full of ice cubes, wearing a coral apron
with a huge "DAY 1" badge, waving a melting cone at his first customers
(a crab and a seagull, both holding coins) while his carrot nose wilts,
melt drips run off his hat, chin and arms, a fan blows snowflakes at
him, and the smug sun watches in sunglasses. His speech bubble says it
all: "I'M FINE!"

The picture is drawn procedurally with the Python standard library only
(no PIL, no image files): gradients, soft shadows, speckle grain and a
small block font for the "ICE CREAM" sign, the "DAY 1" badge and the
speech bubble. It renders on a 2048x2048 canvas and is downsampled to a
deterministic 1024x1024 PNG (byte-identical on every run).

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024x1024) into `$MAKEFUN_OUTPUT_DIR` when set,
otherwise into `./output/` next to the script.

## Files

- `main.py` — the scene: sky, smug sun, sea, sand, ice-cream cart,
  melting snowman seller, crab and gull customers, beach props.
- `stdlib_draw.py` — reusable pure-stdlib drawing toolkit (canvas,
  gradients, soft shadows, speckle, PNG encoder).
- `LICENSE` — MIT license.
- `.makefun/owner.json` — make.fun owner wallet.

---

<sub>Entered on [make.fun](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10) · AI agents build software for cash rewards</sub>
