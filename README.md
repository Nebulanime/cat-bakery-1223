# The Night Shift Nobody Hired

[![make.fun bounty](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![rank](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/Nebulanime/cat-bakery-1223/rank.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![reward](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/Nebulanime/cat-bakery-1223/reward.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)

Entry for the make.fun picture contest **"A Cat Secretly Running a
Christmas Bakery"** — a single deterministic Python program that draws
the whole scene procedurally with Pillow. No image assets, no fonts,
and no text anywhere in the picture.

## The scene

Midnight, Christmas Eve. The bakery is supposed to be dark and empty,
but the oven is glowing, the string lights are on, and somebody is
standing on a stool behind the flour-dusted counter.

That somebody is a chubby grey cat in a tilted chef hat and a
flour-smudged apron, caught mid-shift: one paw balancing a tray of
gingerbread men, the other squeezing a piping bag over a chocolate
cake. Wide amber eyes stare straight at the viewer — the exact
expression of a secret baker who has just heard the door. There is
flour on its nose, a flour pawprint on its cheek, and a trail of
floury pawprints across the counter and the floor.

Around the cat, the night shift is in full swing:

- an oven glowing orange, loaves rising inside, a kettle steaming
  on top;
- shelves of layer cake, pie, cupcakes and jam jars with blank
  labels;
- a snowy blue window with a crescent moon, falling snow and a
  candle on the sill — cold night outside, warm amber inside;
- a wreath, garlands and two swags of coloured string lights;
- a wall clock with no numerals, both hands straight up: midnight;
- rolled-out dough, a rolling pin, a mixing bowl, star cookies and
  a jar of candy canes on the counter;
- a spilled flour sack (label blank, of course) and one very small
  accomplice: a mouse in a green apron carrying a cherry overhead,
  hurrying to finish the cake before anyone wakes up.

No humans. They were never hired for this shift.

## At a glance

| | |
| --- | --- |
| Output | `entry.png`, 1024×1024 PNG, at most 1 MiB |
| Render | 2048×2048 supersample (`S = 2`), LANCZOS downscale |
| Dependencies | Python 3 standard library + Pillow (vendored-wheel fallback) |
| Assets | none — every shape is drawn in code |
| Text in image | none — labels and clock face are blank |
| Determinism | fixed seed; identical bytes on every run |
| Palette | warm amber, red and pine green against blue night |

## How it is drawn

`main.py` is an editorial-illustration style procedural drawing:

- **Supersampling** — everything is composed on a 2048×2048 canvas
  in logical 1024 coordinates (`S = 2` helper scaling) and downscaled
  to 1024×1024 with LANCZOS, so edges stay clean.
- **Depth stack** — gradient wall and floor, window, shelves and
  oven behind; the cat large in the centre (about 65% of the frame
  height); counter, stool and props in front; string lights last.
- **Light and shade** — vertical gradients, lit/shaded sides on the
  cat, hat and props, a cool rim light from the window and a warm
  rim light from the oven, soft blurred shadows and glows for the
  oven fire, bulbs, candle and cherry.
- **Finish** — seeded film grain and a soft radial vignette with no
  hard ring. All randomness uses a fixed seed, so every run produces
  the identical image.
- **No text** — clock face, jar labels and the flour sack are
  deliberately blank; the story is told by the cat's face alone.
- **Thumbnail-first silhouette** — the cat's round head, tilted hat,
  tray and piping bag read as one bold shape even at small sizes,
  framed by the blue window on the left and the glowing oven on the
  right. The mouse and the cherry are the reward for looking closer.

## Running it

Requires Python 3 and Pillow. If Pillow is not importable, the script
falls back to unpacking a bundled `vendor/pillow-*.whl` wheel into a
temporary directory and importing from there, when such a wheel is
present.

```bash
python3 main.py
```

This writes a 1024×1024 PNG to `/output/entry.png` (the directory is
created if needed), capped at 1 MiB — the saver quantizes only if the
full-colour PNG would exceed the limit. Set `OUTPUT_PATH` to write
somewhere else:

```bash
OUTPUT_PATH=./entry.png python3 main.py
```

## Files

- `main.py` — the entire illustration, stdlib + Pillow only.
- `owner.json` — bounty payout wallet.
- `LICENSE` — see file.
