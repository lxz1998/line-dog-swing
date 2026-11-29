"""Baseline submission: side-view line dog on a swing, 24 frames, seamless loop.

Run:  python make_frames.py
Out:  dog_swing.gif + frames/f00.png ... f23.png  (208x172, transparent)

Drawing approach: everything is drawn in code with Pillow at 4x supersampling,
the whole swing assembly is rotated about the bar pivot, then downsampled.
No image assets, no network.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

# ---------------------------------------------------------------- config
W, H = 208, 172           # output size; the calculator displays it in a 100x86 bar
SS = 4                    # supersampling factor
S = 1.30                  # scene zoom, so the drawing fills the frame
FRAMES = 24
PERIOD = 2.6              # seconds for a full back-and-forth
AMPLITUDE = 13.0          # degrees
DOG_LEAN = 0.30           # dog tilts a little less than the rope

HERE = Path(__file__).resolve().parent
OUT_GIF = HERE / "dog_swing.gif"
OUT_DIR = HERE / "frames"

INK = (38, 34, 32, 255)
WHITE = (255, 255, 255, 255)
EAR_PINK = (255, 198, 205, 255)
TONGUE = (255, 120, 145, 255)
BOARD = (255, 196, 210, 255)
BOARD_INK = (168, 96, 120, 255)
ROPE = (128, 98, 74, 255)

PIVOT = (104, 20)         # bar centre, in output pixels
BAR_HALF = 62             # half length of the top bar
ROPE_DX = 30              # ropes hang this far from centre (parallel, not V)
BOARD_Y = 126
ROPE_W = 4.2
BAR_W = 6.0


def s(v: float) -> float:
    return v * SS * S


def pt(x: float, y: float) -> tuple[float, float]:
    return x * SS * S, y * SS * S


def px(v: float) -> int:
    return max(1, round(v * SS * S))


# ---------------------------------------------------------------- parts
def draw_beam() -> Image.Image:
    """The beam is the frame of the swing: it does NOT move."""
    layer = Image.new("RGBA", (round(W * SS * S), round(H * SS * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line(
        [pt(PIVOT[0] - BAR_HALF, PIVOT[1]), pt(PIVOT[0] + BAR_HALF, PIVOT[1])],
        fill=ROPE,
        width=px(BAR_W),
    )
    d.ellipse(
        [pt(PIVOT[0] - 5, PIVOT[1] - 5), pt(PIVOT[0] + 5, PIVOT[1] + 5)],
        fill=ROPE,
    )
    return layer


def draw_swing(angle: float) -> Image.Image:
    """Rigid assembly: two parallel ropes + board, rotated about the beam centre."""
    layer = Image.new("RGBA", (round(W * SS * S), round(H * SS * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # two parallel ropes
    for dx in (-ROPE_DX, ROPE_DX):
        d.line(
            [pt(PIVOT[0] + dx, PIVOT[1]), pt(PIVOT[0] + dx, BOARD_Y)],
            fill=ROPE,
            width=px(ROPE_W),
        )

    # board
    d.rounded_rectangle(
        [pt(PIVOT[0] - 38, BOARD_Y - 4), pt(PIVOT[0] + 38, BOARD_Y + 5)],
        radius=px(4),
        fill=BOARD,
        outline=BOARD_INK,
        width=px(2.2),
    )

    return layer.rotate(angle, resample=Image.Resampling.BICUBIC, center=pt(*PIVOT))


def draw_dog() -> Image.Image:
    """Dog in side view facing right, sitting on the board, paws on both ropes.

    Coordinates are absolute output pixels:
      board top y = 126, bar y = 20, ropes at x = 104 +/- 22
    """
    layer = Image.new("RGBA", (round(W * SS * S), round(H * SS * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, by = PIVOT[0], BOARD_Y - 2      # cx = swing centre, by = board top
    lw = px(3.4)

    # ---- far arm first: it sits behind the body and reaches the far rope
    d.line([pt(cx - 8, by - 28), pt(cx - ROPE_DX, by - 42)], fill=WHITE, width=px(6.0))
    d.line([pt(cx - 8, by - 28), pt(cx - ROPE_DX, by - 42)], fill=INK, width=px(1.4))

    # ---- tail, behind the body
    d.arc(
        [pt(cx - 40, by - 40), pt(cx - 24, by - 22)],
        start=200, end=20, fill=INK, width=px(3.2),
    )

    # ---- body
    d.ellipse([pt(cx - 23, by - 42), pt(cx + 17, by - 2)], fill=WHITE, outline=INK, width=lw)

    # ---- sitting legs, drawn in front of the body
    d.rounded_rectangle(
        [pt(cx - 22, by - 16), pt(cx - 9, by + 2)], radius=px(5),
        fill=WHITE, outline=INK, width=lw,
    )
    d.rounded_rectangle(
        [pt(cx + 2, by - 16), pt(cx + 14, by + 2)], radius=px(5),
        fill=WHITE, outline=INK, width=lw,
    )

    # ---- head + muzzle
    hx, hy, hr = cx + 4, by - 64, 14
    d.ellipse([pt(hx - hr, hy - hr), pt(hx + hr, hy + hr)], fill=WHITE, outline=INK, width=lw)
    d.ellipse([pt(hx + 5, hy + 4), pt(hx + 17, hy + 13)], fill=WHITE, outline=INK, width=lw)
    d.ellipse([pt(hx + 12, hy + 5), pt(hx + 17, hy + 10)], fill=INK)      # nose

    # ---- long floppy ear hanging behind the cheek
    d.ellipse(
        [pt(hx - 15, hy - 8), pt(hx - 3, hy + 20)],
        fill=EAR_PINK, outline=INK, width=lw,
    )

    # ---- eye, open smile, tongue
    d.ellipse([pt(hx + 2, hy - 5), pt(hx + 7, hy)], fill=INK)
    d.chord([pt(hx + 3, hy + 6), pt(hx + 16, hy + 17)], start=0, end=180, fill=INK)
    d.ellipse([pt(hx + 7, hy + 11), pt(hx + 13, hy + 17)], fill=TONGUE, outline=INK, width=px(0.9))

    # ---- near arm on top, paw wrapped around the near rope
    d.line([pt(cx + 9, by - 30), pt(cx + ROPE_DX, by - 36)], fill=WHITE, width=px(7.0))
    d.line([pt(cx + 9, by - 30), pt(cx + ROPE_DX, by - 36)], fill=INK, width=px(1.4))
    d.ellipse(
        [pt(cx + ROPE_DX - 6, by - 42), pt(cx + ROPE_DX + 4, by - 32)],
        fill=WHITE, outline=INK, width=px(1.8),
    )
    # two toe lines so the paw reads as a grip
    for dy in (-38.5, -35.5):
        d.line(
            [pt(cx + ROPE_DX - 5.0, by + dy), pt(cx + ROPE_DX + 3.0, by + dy)],
            fill=INK, width=px(0.9),
        )

    # paws for the far arm, on top of the far rope
    d.ellipse(
        [pt(cx - ROPE_DX - 4, by - 44), pt(cx - ROPE_DX + 5, by - 35)],
        fill=WHITE, outline=INK, width=px(1.6),
    )

    return layer


def rotate_about(x: float, y: float, deg: float, cx: float, cy: float) -> tuple[float, float]:
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = x - cx, y - cy
    return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca


def compose(frame_index: int) -> Image.Image:
    t = frame_index / FRAMES
    angle = AMPLITUDE * math.sin(2 * math.pi * t)

    canvas = Image.new("RGBA", (round(W * SS * S), round(H * SS * S)), (0, 0, 0, 0))
    canvas.alpha_composite(draw_beam())
    canvas.alpha_composite(draw_swing(angle))

    # the dog must ride the board: rotate it only a little (lean), but move its
    # seat to wherever the rotated board actually put it
    seat = (PIVOT[0], BOARD_Y - 2)
    seat_rot = rotate_about(seat[0], seat[1], -angle, *PIVOT)  # -angle: image y grows down
    dog = draw_dog().rotate(
        angle * DOG_LEAN,
        resample=Image.Resampling.BICUBIC,
        center=pt(*seat),
    )
    canvas.alpha_composite(
        dog,
        (round((seat_rot[0] - seat[0]) * SS * S), round((seat_rot[1] - seat[1]) * SS * S)),
    )

    return canvas.resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------- output
def to_gif_frame(img: Image.Image) -> Image.Image:
    """RGBA -> P with a reserved transparent index, so GIF keeps clean edges."""
    alpha = img.getchannel("A")
    p = img.convert("RGB").quantize(colors=255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    palette = p.getpalette()[: 255 * 3] + [0, 0, 0]
    p.putpalette(palette)
    mask = alpha.point(lambda a: 255 if a < 128 else 0)
    p.paste(Image.new("P", p.size, 255), (0, 0), mask)
    p.info["transparency"] = 255
    return p


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    images = [compose(i) for i in range(FRAMES)]

    for i, img in enumerate(images):
        img.save(OUT_DIR / f"f{i:02d}.png")

    gif_frames = [to_gif_frame(img) for img in images]
    duration = round(PERIOD * 1000 / FRAMES)
    gif_frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=gif_frames[1:],
        duration=duration,
        loop=0,
        disposal=2,
        transparency=255,
        optimize=False,
    )
    print(f"wrote {OUT_GIF} ({OUT_GIF.stat().st_size} bytes), {FRAMES} frames @ {duration} ms")


if __name__ == "__main__":
    main()
