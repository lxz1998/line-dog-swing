#!/usr/bin/env python3
"""Pack a PNG frame sequence into a transparent, looping GIF.

For submissions that emit frames but never got to the packing step
(free model tiers run out of code-execution budget halfway).

    python tools/build_gif.py --frames frames --out dog_swing.gif --fps 10
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

TRANSPARENT_INDEX = 255


def to_gif_frame(img: Image.Image) -> Image.Image:
    """RGBA -> P with a reserved transparent index, so GIF keeps clean edges."""
    img = img.convert("RGBA")
    alpha = img.getchannel("A")
    p = img.convert("RGB").quantize(
        colors=TRANSPARENT_INDEX,
        method=Image.Quantize.FASTOCTREE,
        dither=Image.Dither.NONE,
    )
    p.putpalette(p.getpalette()[: TRANSPARENT_INDEX * 3] + [0, 0, 0])
    mask = alpha.point(lambda a: 255 if a < 128 else 0)
    p.paste(Image.new("P", p.size, TRANSPARENT_INDEX), (0, 0), mask)
    p.info["transparency"] = TRANSPARENT_INDEX
    return p


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True, help="directory of PNG frames, sorted by name")
    ap.add_argument("--out", default="dog_swing.gif")
    ap.add_argument("--fps", type=float, default=10.0)
    args = ap.parse_args()

    files = sorted(Path(args.frames).glob("*.png"))
    if not files:
        print(f"no PNG frames in {args.frames}")
        return 2

    images = [Image.open(f).convert("RGBA") for f in files]
    sizes = {im.size for im in images}
    if len(sizes) > 1:
        print(f"frames have different sizes: {sizes}")
        return 2

    frames = [to_gif_frame(im) for im in images]
    duration = round(1000 / args.fps)
    frames[0].save(
        args.out,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        disposal=2,
        transparency=TRANSPARENT_INDEX,
        optimize=False,
    )
    print(f"wrote {args.out}: {len(frames)} frames, {images[0].size[0]}x{images[0].size[1]}, {duration} ms/frame")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
