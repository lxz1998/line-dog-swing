# One-shot prompt (compact)

Copy **everything inside the box below** — GitHub puts a copy button on the top-right corner of a code block, and that yields clean plain text.

Do not paste the repo URL: it triggers browsing, file reads and data analysis, and free quotas die before anything gets drawn.

```text
You are an illustrator and a programmer. Produce one GIF: the line-art dog swinging on a swing.

[Target character]
"Line-dog Maltese" by Korean illustrator moonlab_studio — a white Maltese, thick black outline, floppy ear, open smile, short legs, deadpan-cute face.

[Spec]
- Canvas 208x172; it must stay recognisable when shown at 100x86
- Dog 75-95 wide on a 208-wide canvas (36-46 px when displayed). Lay it out at 100x86 first; "just draw it bigger" is not the fix
- 24 frames, one full swing in 2.4 s, seamless loop (last frame joins the first)
- Transparent background
- Side view: one top bar, two parallel ropes, one seat board, swinging +-13 degrees about the centre of the bar. The bar stays fixed; the ropes, board and dog are what move
- The dog sits on the board, both front paws on the two ropes (paw centres on the ropes' x positions, not beside them). Head in profile with only ONE visible floppy ear — two symmetric ears read as a front-facing head
- When the board swings, the dog moves with it; nothing floats off the seat
- Thick strokes: at 100x86 it must not dissolve into grey lines

[Output]
Return one complete, runnable Python file (Pillow + stdlib only) that writes dog_swing.gif when run.

No explanation, no self-check, no step-by-step confirmation, no tests. One complete file.
```

## No code execution available

Let it return the code, save as `make_dog.py`, run locally:

```bash
pip install pillow
python make_dog.py
```

If it only emitted a PNG frame sequence, pack it with:

```bash
python tools/build_gif.py --frames frames --out dog_swing.gif --fps 10
```

Then follow [JUDGING.md](../JUDGING.md). The verdict is always human.
