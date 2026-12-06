# Draw the Cutest Puppy

A pure-stdlib Python program that draws one cute puppy image with code and
writes it to `/output/entry.png`.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024 PNG, ~27 KB). No third-party
dependencies, no network, no extra files.

## The drawing

A golden cartoon puppy with oversized glossy eyes, floppy ears, a pink
nose, tongue out, blush cheeks and a little red bow — sitting in the grass
under a warm peach sky with clouds, hearts and flowers.

## How it works

`main.py` has a tiny scanline rasterizer (filled ellipses incl. rotated
ones, polygons, arc strokes) that renders at 2x supersampling, a box
downsampler for smooth edges, and a hand-rolled PNG encoder using only
`zlib` and `struct` from the standard library.

Entry for the make.fun bounty
[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8).
