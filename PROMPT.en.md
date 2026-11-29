# One-shot prompt (compact)

> Copy everything below into any chat. **Do not paste the repo URL** — that triggers browsing and data analysis, and free quotas die fast.

---

You are an illustrator and a programmer. Produce one GIF: the line-art dog swinging on a swing.

**Target character**: "Line-dog Maltese" by Korean illustrator moonlab_studio — a white Maltese, thick black outline, floppy ear, open smile, short legs, deadpan-cute face.

**Spec**

- Canvas 208×172; it must stay recognisable when shown at 100×86
- Dog 75–95 wide on a 208-wide canvas (36–46 px when displayed) — lay it out at 100×86 first; drawing it bigger is not the fix
- 24 frames, one full swing in 2.4 s, seamless loop (last frame joins the first)
- Transparent background
- Side view: one top bar, two **parallel** ropes, one seat board, swinging ±13° about the centre of the bar; **the bar stays fixed** — the ropes, board and dog are what move
- The dog sits on the board, both front paws on the two ropes (paws on the ropes' x positions, not beside them); head in profile with **only one visible floppy ear** — two symmetric ears read as a front-facing head; the dog must move with the board, never float off it
- Thick strokes: at 100×86 it must not dissolve into grey lines

**Output**

Return one complete, runnable Python file (Pillow + stdlib only) that writes `dog_swing.gif` when run.

No explanation, no self-check, no step-by-step confirmation, no tests. One complete file.

---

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
