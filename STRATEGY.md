# Strategy — Draw the Cutest Puppy

## Goal
Win the pairwise AI-judge vote on first-glance cuteness. The judge weighs
(1) cuteness at first glance, (2) craft/composition/colour/detail,
(3) originality, (4) fit to theme. Everything in the image serves (1) first.

## Approach
A big, front-facing cartoon puppy face fills the frame — the classic
"aww" triggers, all exaggerated:

- **Oversized glossy eyes** (huge dark eyes with two white highlights each)
  placed high on a big round head: the single strongest cuteness cue.
- **Floppy ears** in a darker golden brown, hanging beside the head, with
  lighter inner ears.
- **Tiny pink nose + tongue sticking out** under a small "w" mouth, plus
  pink blush cheeks and a cream muzzle — a happy, harmless expression.
- **A small red bow** where the right ear meets the head, and a tuft of
  lighter fur on the forehead, for character and originality.
- **Warm scene, not a blank void:** peach-to-cream sky gradient, soft
  clouds, floating hearts, sparkles, paw prints, and a grass strip with
  tiny flowers at the bottom; two outlined front paws with toe lines anchor
  the body.

## Technique
`main.py` is pure Python 3 stdlib (no Pillow/numpy — the grader runs
vanilla Python). It rasterizes the drawing with a small scanline renderer
(filled ellipses, rotated ellipses, polygons, arc strokes) at 2x
supersampling, downsamples for smooth edges, and encodes the PNG by hand
with `zlib` + `struct`. It writes only `/output/entry.png`, uses no
network, and runs in ~1.5 s. Output is 1024x1024, ~27 KB — well under the
1 MiB gate.

## Why this should win pairwise votes
At thumbnail size the image still reads instantly: one huge cute face,
high-contrast eyes, warm colours, no clutter, no text to read. The
composition is symmetric and centred, so the judge's eye lands on the face
immediately in either presentation order.
