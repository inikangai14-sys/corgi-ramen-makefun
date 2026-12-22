# Corgi Ramen in Zero Gravity

![make.fun bounty](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)
![rank](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/inikangai14-sys/corgi-ramen-makefun/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/inikangai14-sys/corgi-ramen-makefun/reward.svg)

Entry for the make.fun bounty
[Corgi Astronaut Slurping Ramen in Zero Gravity](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8):
a cheerful corgi in a tiny spacesuit floats by a round window over Earth,
slurping instant ramen through a brass noodle-port in its helmet bubble
while a startled egg drifts away.

## How it works

- `render_art.py` draws the picture with Pillow at 2x supersampling and
  downscales it to the shipped `entry.png` (1024x1024).
- `main.py` is standard-library only: it copies `entry.png` byte-for-byte
  to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`), so every
  grader run is identical.

Run it with:

```sh
python3 main.py
```
