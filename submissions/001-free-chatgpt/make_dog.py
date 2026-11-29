from PIL import Image, ImageDraw
import math

# Canvas and animation settings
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
    draw.line([P(x, y) for x, y in points],
              fill=fill, width=round(width * SCALE),
              joint="curve")


def ellipse(draw, box, fill, outline=None, width=2):
    draw.ellipse(
        tuple(round(v * SCALE) for v in box),
        fill=fill,
        outline=outline,
        width=round(width * SCALE)
    )


def polygon(draw, points, fill, outline=BLACK, width=3):
    pts = [P(x, y) for x, y in points]
    draw.polygon(pts, fill=fill)
    if outline:
        draw.line(
            pts + [pts[0]],
            fill=outline,
            width=round(width * SCALE),
            joint="curve"
        )


def bezier(p0, p1, p2, p3, steps=30):
    result = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        x = (u**3 * p0[0] +
             3*u*u*t * p1[0] +
             3*u*t*t * p2[0] +
             t**3 * p3[0])
        y = (u**3 * p0[1] +
             3*u*u*t * p1[1] +
             3*u*t*t * p2[1] +
             t**3 * p3[1])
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

        elif kind == "Q":
            control, end = command[1:]
            p0 = current
            for i in range(1, 25):
                t = i / 24
                u = 1 - t
                x = u*u*p0[0] + 2*u*t*control[0] + t*t*end[0]
                y = u*u*p0[1] + 2*u*t*control[1] + t*t*end[1]
                points.append((x, y))
            current = end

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


def draw_dog(draw):
    # Body
    draw_path(draw, [
        ("M", (70, 105)),
        ("C", (68, 94), (78, 83), (92, 81)),
        ("C", (106, 77), (120, 85), (124, 97)),
        ("C", (130, 108), (120, 120), (108, 121)),
        ("C", (92, 124), (76, 117), (70, 105)),
        ("Z",)
    ], width=3.5)

    # Fluffy tail
    draw_path(draw, [
        ("M", (74, 102)),
        ("C", (66, 97), (59, 91), (63, 87)),
        ("C", (69, 83), (77, 91), (80, 98)),
        ("Z",)
    ], width=3)

    # Back paw
    draw_path(draw, [
        ("M", (81, 112)),
        ("C", (77, 117), (78, 123), (85, 124)),
        ("L", (97, 124)),
        ("C", (101, 121), (96, 116), (91, 113)),
        ("Z",)
    ], width=3)

    # Head
    draw_path(draw, [
        ("M", (91, 82)),
        ("C", (87, 70), (95, 58), (107, 55)),
        ("C", (120, 50), (136, 58), (141, 70)),
        ("C", (147, 82), (140, 97), (132, 103)),
        ("C", (122, 111), (107, 107), (98, 100)),
        ("C", (90, 95), (87, 89), (91, 82)),
        ("Z",)
    ], width=3.5)

    # Left floppy ear
    draw_path(draw, [
        ("M", (101, 66)),
        ("C", (92, 57), (86, 61), (87, 73)),
        ("C", (87, 83), (92, 91), (98, 91)),
        ("C", (104, 88), (105, 77), (101, 66)),
        ("Z",)
    ], width=3)

    draw_path(draw, [
        ("M", (94, 70)),
        ("C", (91, 75), (94, 82), (98, 85))
    ], fill=None, outline=PINK, width=1.5)

    # Right floppy ear
    draw_path(draw, [
        ("M", (130, 64)),
        ("C", (143, 57), (151, 67), (149, 80)),
        ("C", (148, 91), (141, 98), (134, 94)),
        ("C", (129, 89), (132, 76), (130, 64)),
        ("Z",)
    ], width=3)

    draw_path(draw, [
        ("M", (138, 70)),
        ("C", (144, 75), (143, 84), (137, 89))
    ], fill=None, outline=PINK, width=1.5)

    # Muzzle
    draw_path(draw, [
        ("M", (119, 84)),
        ("C", (126, 78), (139, 81), (141, 89)),
        ("C", (141, 98), (132, 103), (122, 99)),
        ("C", (116, 96), (114, 89), (119, 84)),
        ("Z",)
    ], width=2.5)

    # Eye
    ellipse(draw, (113, 76, 119, 82), BLACK)

    # Nose
    ellipse(draw, (136, 86, 142, 92), BLACK)

    # Open smiling mouth
    draw_path(draw, [
        ("M", (123, 91)),
        ("C", (128, 88), (135, 90), (137, 95)),
        ("C", (134, 104), (125, 105), (121, 99)),
        ("C", (119, 96), (120, 93), (123, 91)),
        ("Z",)
    ], fill=BLACK, outline=None)

    # Tongue
    draw_path(draw, [
        ("M", (125, 98)),
        ("C", (128, 95), (133, 96), (134, 99)),
        ("C", (132, 103), (128, 103), (125, 101)),
        ("Z",)
    ], fill=PINK, outline=None)

    # Cheek
    draw_line(draw, [(117, 88), (120, 89)], BLACK, 1)

    # Front paw on left rope
    draw_path(draw, [
        ("M", (98, 94)),
        ("C", (92, 91), (86, 91), (82, 96)),
        ("C", (78, 100), (82, 105), (87, 105)),
        ("C", (92, 104), (94, 100), (97, 101)),
        ("Z",)
    ], width=3)

    # Front paw on right rope
    draw_path(draw, [
        ("M", (130, 98)),
        ("C", (137, 94), (143, 95), (146, 100)),
        ("C", (150, 105), (145, 109), (140, 108)),
        ("C", (136, 107), (133, 103), (129, 104)),
        ("Z",)
    ], width=3)

    # Toe details
    draw_line(draw, [(83, 100), (87, 102)], BLACK, 1)
    draw_line(draw, [(141, 102), (145, 104)], BLACK, 1)


def make_frame(frame_index):
    angle = AMPLITUDE * math.sin(
        2 * math.pi * frame_index / FRAMES
    )

    # Transparent canvas
    canvas = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Fixed horizontal beam
    draw_line(draw, [(43, 25), (165, 25)], BLACK, 5)
    draw_line(draw, [(49, 21), (159, 21)], BLACK, 2)
    ellipse(draw, (39, 21, 47, 29), BLACK)
    ellipse(draw, (161, 21, 169, 29), BLACK)

    # Swing assembly: ropes, seat and dog share one coordinate system.
    assembly = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(assembly)

    # Two parallel ropes
    draw_line(sd, [(75, 27), (75, 126)], BLACK, 3.5)
    draw_line(sd, [(133, 27), (133, 126)], BLACK, 3.5)

    # Rope highlights
    draw_line(sd, [(77, 31), (77, 119)], (115, 108, 113, 255), 0.8)
    draw_line(sd, [(135, 31), (135, 119)], (115, 108, 113, 255), 0.8)

    # Wooden seat
    draw_path(sd, [
        ("M", (62, 124)),
        ("C", (80, 121), (128, 121), (146, 124)),
        ("L", (145, 132)),
        ("C", (124, 135), (82, 135), (63, 131)),
        ("Z",)
    ], fill=WOOD, outline=BLACK, width=3)

    draw_line(sd, [(69, 128), (139, 128)], WOOD_LIGHT, 1.2)

    # Dog is drawn in the same assembly as the seat.
    draw_dog(sd)

    # Rotate the entire swing around the fixed beam center.
    # Positive PIL angle rotates counterclockwise.
    rotated = assembly.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        center=P(104, 25)
    )

    canvas.alpha_composite(rotated)

    # Downsample with antialiasing.
    return canvas.resize(
        (W, H),
        Image.Resampling.LANCZOS
    )


def main():
    frames = [
        make_frame(i)
        for i in range(FRAMES)
    ]

    # Palette-based GIF with transparent background.
    # Reserve palette index 255 for transparency.
    converted = []

    for frame in frames:
        rgba = frame.convert("RGBA")

        # Composite RGB values while preserving alpha mask.
        rgb = Image.new("RGB", rgba.size, (255, 255, 255))
        rgb.paste(rgba, mask=rgba.getchannel("A"))

        quantized = rgb.quantize(
            colors=255,
            method=Image.Quantize.MEDIANCUT
        )

        # Set transparent pixels to palette index 255.
        alpha = rgba.getchannel("A")
        pixels = quantized.load()
        alpha_pixels = alpha.load()

        for y in range(H):
            for x in range(W):
                if alpha_pixels[x, y] < 128:
                    pixels[x, y] = 255

        palette = quantized.getpalette()
        palette[255 * 3:255 * 3 + 3] = [255, 255, 255]
        quantized.putpalette(palette)
        quantized.info["transparency"] = 255
        quantized.info["duration"] = DURATION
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
