# Sleepy Owl Barista

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/sw897636-web/sleepy-owl-barista-20261217/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/sw897636-web/sleepy-owl-barista-20261217/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

An entry for the make.fun bounty "Brewed to Perfection: A Sleepy Owl
Barista's First Latte Art".

`main.py` is a pure Python standard-library program: a small scanline
rasterizer (filled ellipses, polygons, stamped-disc strokes) draws the
scene at 2x, box-downsamples to 1024x1024, and writes the PNG with a
hand-rolled encoder (zlib + struct). No third-party packages.

The picture: a tiny sleepy owl in a teal cafe apron, one eye wide and
earnest, the other half-shut under a drooping lid, feathers ruffled,
carefully pouring steamed milk from a steel pitcher into an oversized
coral mug — revealing a hilariously crooked heart, one lobe fat and
round, the other small and squashed, with a drip escaping toward the rim.

Run it with:

```sh
python3 main.py
```

It writes `entry.png` into `$MAKEFUN_OUTPUT_DIR` (default `/output`).

## License

MIT — see [LICENSE](LICENSE).
