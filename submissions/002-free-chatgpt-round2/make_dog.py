from PIL import Image, ImageDraw
import math

# ============================================================
# Line Dog Swing
# 208 x 172 | 24 frames | 2.4 seconds | transparent GIF
# 4x supersampling
# ============================================================

W, H = 208, 172
SCALE = 4
SW, SH = W * SCALE, H * SCALE

FRAMES = 24
DURATION = 100
AMPLITUDE = 13

BLACK = (35, 32, 36, 255)
WHITE = (255, 253, 250, 255)
PINK = (232, 145, 157, 255)
WOOD = (166, 112, 70, 255)
WOOD_LIGHT = (213, 168, 119, 255)


def P(x, y):
    return (round(x * SCALE), round(y * SCALE))


def draw_line(draw, points, fill=BLACK, width=3):
    draw.line(
        [P(x, y) for x, y in points],
        fill=fill,
        width=max(1, round(width * SCALE)),
        joint="curve"
    )


def ellipse(draw, box, fill, outline=None, width=2):
    draw.ellipse(
        tuple(round(v * SCALE) for v in box),
        fill=fill,
        outline=outline,
        width=round(width * SCALE)
    )


def bezier(p0, p1, p2, p3, steps=32):
    result = []

    for i in range(steps + 1):
        t = i / steps
        u = 1 - t

        x = (
            u**3 * p0[0]
            + 3 * u*u*t * p1[0]
            + 3 * u*t*t * p2[0]
            + t**3 * p3[0]
        )

        y = (
            u**3 * p0[1]
            + 3 * u*u*t * p1[1]
            + 3 * u*t*t * p2[1]
            + t**3 * p3[1]
        )

        result.append((x, y))

    return result


def draw_path(draw, segments, fill=WHITE, outline=BLACK, width=3):
    points = []
    current = None

    for command in segments:
        kind = command[0]

        if kind == "M":
            current = command[1]
            points.append(current)

        elif kind == "L":
            current = command[1]
            points.append(current)

        elif kind == "C":
            p1, p2, p3 = command[1:]
            curve = bezier(current, p1, p2, p3)
            points.extend(curve[1:])
            current = p3

        elif kind == "Z":
            if points:
                points.append(points[0])

    pts = [P(x, y) for x, y in points]

    if fill:
        draw.polygon(pts, fill=fill)

    if outline and len(pts) > 1:
        draw.line(
            pts,
            fill=outline,
            width=round(width * SCALE),
            joint="curve"
        )


# ============================================================
# Dog: side-facing Maltese
# Nose points to the right.
# Only one large visible floppy ear.
# ============================================================

def draw_dog(draw):

    # Body
    draw_path(draw, [
        ("M", (73, 105)),
        ("C", (71, 94), (80, 84), (94, 82)),
        ("C", (107, 79), (119, 86), (124, 98)),
        ("C", (129, 108), (121, 119), (109, 121)),
        ("C", (94, 124), (78, 117), (73, 105)),
        ("Z",)
    ], width=3.5)

    # Tail
    draw_path(draw, [
        ("M", (76, 103)),
        ("C", (68, 98), (61, 92), (64, 88)),
        ("C", (69, 84), (76, 92), (81, 99)),
        ("Z",)
    ], width=3)

    # Hind paw
    draw_path(draw, [
        ("M", (83, 113)),
        ("C", (79, 118), (80, 123), (87, 124)),
        ("L", (98, 124)),
        ("C", (101, 121), (97, 116), (92, 114)),
        ("Z",)
    ], width=3)

    # Side-profile head silhouette
    draw_path(draw, [
        ("M", (91, 83)),
        ("C", (88, 72), (94, 59), (106, 55)),
        ("C", (118, 50), (131, 56), (137, 66)),
        ("C", (142, 73), (143, 83), (139, 91)),
        ("C", (135, 101), (124, 107), (111, 105)),
        ("C", (99, 103), (91, 95), (91, 83)),
        ("Z",)
    ], width=3.5)

    # One large visible floppy ear on the far-right side.
    # It hangs down along the side the face is pointing toward.
    draw_path(draw, [
        ("M", (125, 62)),
        ("C", (137, 55), (148, 62), (149, 75)),
        ("C", (151, 88), (145, 100), (137, 101)),
        ("C", (130, 101), (126, 94), (128, 84)),
        ("C", (130, 76), (127, 68), (125, 62)),
        ("Z",)
    ], width=3)

    # Ear inner fold
    draw_path(draw, [
        ("M", (135, 69)),
        ("C", (142, 76), (142, 88), (136, 94))
    ], fill=None, outline=PINK, width=1.8)

    # Muzzle projecting forward
    draw_path(draw, [
        ("M", (122, 79)),
        ("C", (132, 76), (143, 81), (146, 88)),
        ("C", (149, 96), (142, 102), (132, 102)),
        ("C", (125, 101), (119, 94), (120, 87)),
        ("Z",)
    ], width=2.8)

    # Single visible eye
    ellipse(draw, (119, 76, 125, 82), BLACK)

    # Nose at the front
    ellipse(draw, (143, 85, 149, 91), BLACK)

    # Open happy mouth
    draw_path(draw, [
        ("M", (129, 91)),
        ("C", (134, 88), (142, 90), (144, 95)),
        ("C", (142, 103), (134, 106), (128, 100)),
        ("C", (125, 97), (126, 93), (129, 91)),
        ("Z",)
    ], fill=BLACK, outline=None)

    # Tongue
    draw_path(draw, [
        ("M", (131, 99)),
        ("C", (135, 96), (140, 97), (141, 100)),
        ("C", (138, 104), (134, 104), (131, 102)),
        ("Z",)
    ], fill=PINK, outline=None)

    # Forelegs behind the paws
    draw_path(draw, [
        ("M", (99, 91)),
        ("C", (92, 92), (85, 96), (81, 102)),
        ("L", (86, 106)),
        ("C", (92, 101), (98, 99), (103, 99)),
        ("Z",)
    ], width=2.8)

    draw_path(draw, [
        ("M", (124, 94)),
        ("C", (131, 95), (139, 98), (143, 104)),
        ("L", (138, 108)),
        ("C", (134, 103), (128, 101), (123, 101)),
        ("Z",)
    ], width=2.8)


# ============================================================
# Paws: drawn AFTER the ropes so the paws visibly wrap them.
# Paw centers are exactly x=75 and x=133.
# ============================================================

def draw_paws(draw):

    # Left paw, centered on rope x=75.
    # The rope passes behind the white paw.
    draw_path(draw, [
        ("M", (68, 94)),
        ("C", (65, 91), (65, 87), (69, 86)),
        ("C", (72, 85), (74, 88), (75, 91)),
        ("C", (77, 87), (80, 86), (83, 89)),
        ("C", (86, 93), (82, 99), (78, 101)),
        ("C", (73, 102), (68, 99), (68, 94)),
        ("Z",)
    ], width=3)

    # Left paw toe lines follow the paw shape.
    draw_path(draw, [
        ("M", (70, 94)),
        ("C", (71, 96), (73, 97), (75, 97))
    ], fill=None, outline=BLACK, width=1.5)

    draw_path(draw, [
        ("M", (78, 96)),
        ("C", (80, 94), (81, 92), (81, 90))
    ], fill=None, outline=BLACK, width=1.5)

    # Right paw, centered on rope x=133.
    draw_path(draw, [
        ("M", (126, 94)),
        ("C", (123, 91), (124, 87), (128, 86)),
        ("C", (131, 85), (132, 88), (133, 91)),
        ("C", (135, 87), (139, 87), (141, 90)),
        ("C", (145, 94), (141, 100), (136, 101)),
        ("C", (131, 102), (126, 99), (126, 94)),
        ("Z",)
    ], width=3)

    # Right paw toe lines
    draw_path(draw, [
        ("M", (128, 94)),
        ("C", (129, 96), (131, 97), (133, 97))
    ], fill=None, outline=BLACK, width=1.5)

    draw_path(draw, [
        ("M", (136, 96)),
        ("C", (138, 94), (139, 92), (139, 90))
    ], fill=None, outline=BLACK, width=1.5)


# ============================================================
# One animation frame
# ============================================================

def make_frame(frame_index):

    angle = AMPLITUDE * math.sin(
        2 * math.pi * frame_index / FRAMES
    )

    canvas = Image.new(
        "RGBA",
        (SW, SH),
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(canvas)

    # Fixed horizontal beam
    draw_line(draw, [(43, 25), (165, 25)], BLACK, 5)
    draw_line(draw, [(49, 21), (159, 21)], BLACK, 2)

    ellipse(draw, (39, 21, 47, 29), BLACK)
    ellipse(draw, (161, 21, 169, 29), BLACK)

    # Entire swing assembly shares one coordinate system.
    assembly = Image.new(
        "RGBA",
        (SW, SH),
        (0, 0, 0, 0)
    )

    sd = ImageDraw.Draw(assembly)

    # Two parallel ropes, fixed in the swing's local coordinates.
    draw_line(sd, [(75, 27), (75, 126)], BLACK, 3.5)
    draw_line(sd, [(133, 27), (133, 126)], BLACK, 3.5)

    # Rope highlights
    draw_line(
        sd,
        [(77, 31), (77, 119)],
        (115, 108, 113, 255),
        0.8
    )

    draw_line(
        sd,
        [(135, 31), (135, 119)],
        (115, 108, 113, 255),
        0.8
    )

    # Seat
    draw_path(sd, [
        ("M", (62, 124)),
        ("C", (80, 121), (128, 121), (146, 124)),
        ("L", (145, 132)),
        ("C", (124, 135), (82, 135), (63, 131)),
        ("Z",)
    ], fill=WOOD, outline=BLACK, width=3)

    draw_line(
        sd,
        [(69, 128), (139, 128)],
        WOOD_LIGHT,
        1.2
    )

    # Dog body and side-profile head.
    draw_dog(sd)

    # Paws are deliberately drawn last, covering the ropes.
    draw_paws(sd)

    # Rotate the whole assembly around the fixed beam center.
    rotated = assembly.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        center=P(104, 25)
    )

    canvas.alpha_composite(rotated)

    # Downsample from 4x resolution.
    return canvas.resize(
        (W, H),
        Image.Resampling.LANCZOS
    )


# ============================================================
# GIF output
# ============================================================

def main():

    frames = [
        make_frame(i)
        for i in range(FRAMES)
    ]

    converted = []

    for frame in frames:

        rgba = frame.convert("RGBA")

        rgb = Image.new(
            "RGB",
            rgba.size,
            (255, 255, 255)
        )

        rgb.paste(
            rgba,
            mask=rgba.getchannel("A")
        )

        quantized = rgb.quantize(
            colors=255,
            method=Image.Quantize.MEDIANCUT
        )

        alpha = rgba.getchannel("A")

        pixels = quantized.load()
        alpha_pixels = alpha.load()

        for y in range(H):
            for x in range(W):
                if alpha_pixels[x, y] < 128:
                    pixels[x, y] = 255

        palette = quantized.getpalette()
        palette[255 * 3:255 * 3 + 3] = [
            255, 255, 255
        ]

        quantized.putpalette(palette)
        quantized.info["transparency"] = 255

        converted.append(quantized)

    converted[0].save(
        "dog_swing.gif",
        save_all=True,
        append_images=converted[1:],
        duration=DURATION,
        loop=0,
        disposal=2,
        transparency=255,
        optimize=False
    )


if __name__ == "__main__":
    main()
