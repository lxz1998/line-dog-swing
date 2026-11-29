# Task: the line-art dog on a swing

> Hand this whole file to any AI. It does not need extra explanation, and it does not need a scoring rubric.
>
> **Free tier / no code execution?** Use [PROMPT.en.md](PROMPT.en.md) instead: 1.5k characters of plain text that asks only for a script, which you run locally. This full task plus a repo URL will burn the free budget before anything gets drawn.

## Deliverable

One **GIF** that opens by itself: a line-art dog swinging back and forth, seamlessly looping.

Frame sequences (PNG) plus a frame rate also work, but a GIF is preferred.

## Where it will be used

It goes into the display strip at the top of a small desktop calculator: **100×86 pixels** on screen, light cream background.

So: transparent background, no backdrop colour, no white halo. It has to stay recognisable when scaled down to 100×86.

## Which dog, exactly

**Line-dog Maltese**, the cartoon IP by the Korean illustrator **moonlab_studio** (Instagram [@moonlab_studio](https://www.instagram.com/moonlab_studio/)).

- Only the **white Maltese** is in scope; the yellow golden retriever from the same IP is its friend and does not appear here
- Key shapes: white body, thick black outline, floppy ear, open smile, short legs, deadpan-cute face
- This repo does not host the original artwork. To compare, look at the artist's Instagram

## Hard requirements

- **Canvas**: 208×172, or any size with the same aspect ratio; it gets scaled to 100×86 for display
- **Loop**: the last frame joins the first; one full swing takes 2–3 s; no skipped frames, no one-off wind-up move
- **View**: side view. The whole assembly swings about the centre of the top bar, ±10°–15°
- **Structure**: one top bar, two **parallel** ropes, one seat board. The ropes are vertical parallels, not a V pulled from a single point
- **Dog**: sits on the board, both front paws on the two ropes; head in profile (**only one floppy ear visible** — two symmetric ears read as a front-facing head, and then head and body fight each other); the body rests on the board, nothing floats
- **Paws on the ropes**: the paws sit on the ropes (two fixed vertical x positions), not next to them
- **Line**: dark strokes, thick enough. At 100×86 it must not dissolve into grey mush
- **Scale (the one everybody gets wrong)**: the canvas is 208 wide, so draw the dog **75–95 wide**; shown at 100 wide the dog is only 36–46 px. Lay it out at 100×86 first — "just draw it bigger" is not the fix. Both attempts so far (ours and one free model's) drew it ≈40 wide, which collapses to 20 px and turns the face into mush
- **The top bar is fixed**: what swings is the ropes, the board, the dog. Rotating the bar with them is wrong (a real swing's bar does not move)
- **Character**: the Maltese above — white body, thick black outline, floppy ear (pale pink inside), open smile with a small pink tongue, short legs. Getting the shape right matters more than adding detail

## Not allowed

- Pasting a reference image, an official sticker, or a screenshot straight into the GIF
- Cropping an existing dog GIF or video
- Submitting only prose, code, or a prompt without the GIF

## Encouraged (not required)

- Ship the code that generates it, so your result is reproducible
- Write down the prompt you actually used, how many attempts you made, and what changed each time — the process has value

## Submission shape

```
dog_swing.gif        required
make_*.py            strongly encouraged: the generator
README.md            optional: your approach and what you tried
```

Whether it looks right is not for you to grade and not for any script to score. Submit it; a human looks.
