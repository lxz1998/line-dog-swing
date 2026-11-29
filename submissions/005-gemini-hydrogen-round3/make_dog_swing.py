import math
import os
import numpy as np
from PIL import Image, ImageDraw

OUT_DIR = "/working_dir/c_9017af6f7372998e/artifacts/file_generation/ttl=63d/output"
INT_DIR = "/working_dir/c_9017af6f7372998e/artifacts/file_generation/ttl=63d/intermediate"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

W, H = 208, 172
SS = 4  # 4x supersampling
SW, SH = W * SS, H * SS

N_FRAMES = 24
DURATION_MS = 100  # 24 * 100ms = 2.40s
MAX_ANGLE_DEG = 13.0

# Pivot point above the top edge of the canvas
PIVOT_X = (W / 2.0) * SS
PIVOT_Y = -58.0 * SS

# Colors
INK = (28, 25, 23, 255)
WHITE = (255, 255, 255, 255)
TONGUE = (224, 108, 114, 255)
PLANK_DARK = (92, 56, 32, 255)
PLANK_EDGE = (72, 42, 22, 255)
ROPE_COLOR = (196, 154, 100, 255)


def rot_pt(x, y, cx, cy, angle_rad):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    dx, dy = x - cx, y - cy
    return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)


def draw_thick_polyline(draw, pts, fill, width, closed=False):
    if len(pts) < 2:
        return
    r = width / 2.0
    p_list = list(pts)
    if closed:
        p_list.append(pts[0])
    for i in range(len(p_list) - 1):
        draw.line([p_list[i], p_list[i + 1]], fill=fill, width=int(round(width)))
    for x, y in p_list:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def cubic_bezier(p0, p1, p2, p3, steps=16):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))
    return pts


def draw_round_rect_poly(x1, y1, x2, y2, r, steps=8):
    pts = []
    # Top-left, top-right, bottom-right, bottom-left corners
    corners = [
        (x1 + r, y1 + r, math.pi, 1.5 * math.pi),
        (x2 - r, y1 + r, 1.5 * math.pi, 2.0 * math.pi),
        (x2 - r, y2 - r, 0.0, 0.5 * math.pi),
        (x1 + r, y2 - r, 0.5 * math.pi, math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for k in range(steps + 1):
            a = a0 + (a1 - a0) * (k / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def render_frame(frame_idx):
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    phase = 2.0 * math.pi * (frame_idx / N_FRAMES)
    # Rigid pendulum angle around (PIVOT_X, PIVOT_Y): +-13 deg
    theta = math.radians(MAX_ANGLE_DEG) * math.sin(phase)

    # Helper: transform canonical (theta=0) 1x coordinates -> rotated 4x screen coordinates
    def xform(x1, y1):
        return rot_pt(x1 * SS, y1 * SS, PIVOT_X, PIVOT_Y, theta)

    cx = W / 2.0  # 104.0
    seat_top_y = 139.0
    seat_bot_y = 151.0  # 12px thick dark brown plank
    seat_half_w = 50.0

    # Ropes slant down from above the top edge (no crossbar)
    # Top rope anchor (above frame) -> plank rope hole
    rope_top_y = -65.0
    rope_top_dx = 22.0
    rope_bot_y = seat_top_y + 2.0
    rope_bot_dx = 41.0

    stroke_w = 4.2 * SS

    # 1. Draw the two slanted ropes FIRST (so raised paws overlap on top of them)
    for side in (-1, 1):
        p_top = xform(cx + side * rope_top_dx, rope_top_y)
        p_bot = xform(cx + side * rope_bot_dx, rope_bot_y)
        draw.line([p_top, p_bot], fill=INK, width=int(round(6.0 * SS)))
        draw.line([p_top, p_bot], fill=ROPE_COLOR, width=int(round(2.8 * SS)))

    # 2. Draw thick dark-brown wooden plank
    plank_local = draw_round_rect_poly(
        (cx - seat_half_w) * SS,
        seat_top_y * SS,
        (cx + seat_half_w) * SS,
        seat_bot_y * SS,
        3.5 * SS,
    )
    plank_pts = [rot_pt(px, py, PIVOT_X, PIVOT_Y, theta) for (px, py) in plank_local]
    draw.polygon(plank_pts, fill=PLANK_DARK)
    # Subtle darker bottom bevel on plank
    bevel_local = draw_round_rect_poly(
        (cx - seat_half_w + 1.5) * SS,
        (seat_bot_y - 4.0) * SS,
        (cx + seat_half_w - 1.5) * SS,
        (seat_bot_y - 0.8) * SS,
        1.5 * SS,
    )
    bevel_pts = [rot_pt(px, py, PIVOT_X, PIVOT_Y, theta) for (px, py) in bevel_local]
    draw.polygon(bevel_pts, fill=PLANK_EDGE)
    draw_thick_polyline(draw, plank_pts, INK, 2.8 * SS, closed=True)

    # 3. Draw front-facing symmetric 线条小狗 sitting on the plank
    # Dog width target: ~82-86px (between 75 and 95)
    # Center of dog bottom sits at y = seat_top_y + 1.5 (resting on plank)
    base_y = seat_top_y + 1.0

    # Compute exact rope x at raised-paw height (around y = base_y - 36 = 104)
    def rope_x_at_y(side, y_val):
        t = (y_val - rope_top_y) / (rope_bot_y - rope_top_y)
        return cx + side * (rope_top_dx + t * (rope_bot_dx - rope_top_dx))

    paw_y = base_y - 37.0  # Raised high! Around cheek / lower-ear level
    paw_rx = rope_x_at_y(1, paw_y)   # Right rope x at paw_y
    paw_lx = rope_x_at_y(-1, paw_y)  # Left rope x at paw_y

    # Continuous symmetric silhouette (head + ears + body + sitting feet)
    # Head top center at (cx, base_y - 72) -> total dog height ~73px, width ~82px
    top_head = (
        cubic_bezier((cx - 17, base_y - 68), (cx - 10, base_y - 74), (cx + 10, base_y - 74), (cx + 17, base_y - 68), 16)
    )
    # Right ear: droops symmetrically down along the right side of the head
    r_ear = cubic_bezier(
        (cx + 17, base_y - 68),
        (cx + 31, base_y - 67),
        (cx + 35, base_y - 48),
        (cx + 26, base_y - 43),
        16,
    )
    # Right cheek -> torso -> sitting right hip -> right foot on plank
    r_side = (
        cubic_bezier((cx + 23, base_y - 45), (cx + 24, base_y - 37), (cx + 22, base_y - 30), (cx + 20, base_y - 25), 10)
        + cubic_bezier((cx + 20, base_y - 25), (cx + 23, base_y - 14), (cx + 22, base_y - 3), (cx + 17, base_y + 1), 12)
        + cubic_bezier((cx + 17, base_y + 1), (cx + 14, base_y + 4), (cx + 6, base_y + 4), (cx + 5, base_y + 1), 8)
    )
    belly = cubic_bezier((cx + 5, base_y + 1), (cx + 2, base_y + 1.5), (cx - 2, base_y + 1.5), (cx - 5, base_y + 1), 6)
    # Left foot -> left hip -> left torso -> left cheek (mirror of right)
    l_side = (
        cubic_bezier((cx - 5, base_y + 1), (cx - 6, base_y + 4), (cx - 14, base_y + 4), (cx - 17, base_y + 1), 8)
        + cubic_bezier((cx - 17, base_y + 1), (cx - 22, base_y - 3), (cx - 23, base_y - 14), (cx - 20, base_y - 25), 12)
        + cubic_bezier((cx - 20, base_y - 25), (cx - 22, base_y - 30), (cx - 24, base_y - 37), (cx - 23, base_y - 45), 10)
    )
    # Left ear (mirror of right ear)
    l_ear = cubic_bezier(
        (cx - 26, base_y - 43),
        (cx - 35, base_y - 48),
        (cx - 31, base_y - 67),
        (cx - 17, base_y - 68),
        16,
    )

    body_poly = top_head + r_ear + r_side + belly + l_side + l_ear
    draw.polygon([xform(px, py) for (px, py) in body_poly], fill=WHITE)

    # Draw body & ear outlines (leaving subtle floppy-ear notch where ear meets cheek)
    for seg in [
        top_head + r_ear,
        r_side + belly + l_side,
        l_ear + [top_head[0]],
    ]:
        draw_thick_polyline(draw, [xform(px, py) for (px, py) in seg], INK, stroke_w, closed=False)

    # Subtle symmetric sitting leg creases
    for side in (-1, 1):
        draw_thick_polyline(
            draw,
            [xform(cx + side * 5.5, base_y - 3.5), xform(cx + side * 5.2, base_y + 1.0)],
            INK,
            stroke_w * 0.72,
        )

    # 4. Raised front paws gripping ON TOP OF both ropes!
    # Paws start from upper chest/shoulders and reach UP & OUT to press onto the ropes at paw_y
    for side, px_rope in [(-1, paw_lx), (1, paw_rx)]:
        # Arm curves up from upper torso to wrap around the rope
        arm_outer = cubic_bezier(
            (cx + side * 17, base_y - 22),
            (cx + side * 26, base_y - 24),
            (px_rope + side * 6.5, paw_y + 4),
            (px_rope + side * 4.5, paw_y - 3.5),
            12,
        )
        arm_tip = cubic_bezier(
            (px_rope + side * 4.5, paw_y - 3.5),
            (px_rope + side * 1.5, paw_y - 6.2),
            (px_rope - side * 4.2, paw_y - 5.5),
            (px_rope - side * 5.0, paw_y - 1.5),
            10,
        )
        arm_inner = cubic_bezier(
            (px_rope - side * 5.0, paw_y - 1.5),
            (px_rope - side * 4.0, paw_y + 4.0),
            (cx + side * 19, base_y - 30),
            (cx + side * 15, base_y - 31),
            10,
        )
        # Close back inside torso
        paw_poly = arm_outer + arm_tip + arm_inner + [(cx + side * 14, base_y - 24)]
        draw.polygon([xform(px, py) for (px, py) in paw_poly], fill=WHITE)
        # Outline only the outer/tip/inner edge (leave base open into white torso!)
        paw_outline = arm_outer + arm_tip + arm_inner
        draw_thick_polyline(draw, [xform(px, py) for (px, py) in paw_outline], INK, stroke_w * 0.92, closed=False)

    # 5. Symmetric front-facing 线条小狗 Face
    # Eyes (crisp black dots)
    eye_y = base_y - 55.5
    eye_r = 2.2 * SS
    for side in (-1, 1):
        ex, ey = xform(cx + side * 7.2, eye_y)
        draw.ellipse([ex - eye_r, ey - eye_r, ex + eye_r, ey + eye_r], fill=INK)

    # Nose (tiny black oval centered)
    nose_y = base_y - 52.0
    nose_pts = [
        xform(cx + 2.2 * math.cos(2 * math.pi * k / 12), nose_y + 1.6 * math.sin(2 * math.pi * k / 12))
        for k in range(12)
    ]
    draw.polygon(nose_pts, fill=INK)

    # Smiling open mouth centered below nose
    mouth_y = base_y - 49.0
    m_l = xform(cx - 3.8, mouth_y)
    m_r = xform(cx + 3.8, mouth_y)
    m_arc = [xform(cx + 3.8 * math.cos(math.pi * k / 10.0), mouth_y + 4.4 * math.sin(math.pi * k / 10.0)) for k in range(11)]
    m_poly = [m_l, m_r] + m_arc
    draw.polygon(m_poly, fill=TONGUE)
    draw_thick_polyline(draw, m_poly, INK, stroke_w * 0.62, closed=True)

    # Downsample 4x -> 1x
    small = img.resize((W, H), Image.Resampling.LANCZOS)

    # Clean 1-bit alpha for GIF
    arr = np.array(small)
    alpha = arr[:, :, 3]
    mask = alpha >= 110
    out_rgb = arr[:, :, :3].copy()
    partial = mask & (alpha < 245)
    scale = np.where(partial, 255.0 / np.maximum(alpha, 1), 1.0)
    for c in range(3):
        ch = np.clip(out_rgb[:, :, c].astype(np.float32) * scale, 0, 255).astype(np.uint8)
        out_rgb[:, :, c] = np.where(partial, ch, out_rgb[:, :, c])

    out_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    out_rgba[:, :, :3] = out_rgb
    out_rgba[:, :, 3] = np.where(mask, 255, 0)
    return Image.fromarray(out_rgba, "RGBA")


def rgba_to_gif_frame(rgba_img, palette_img=None):
    arr = np.array(rgba_img)
    alpha_mask = arr[:, :, 3] == 0
    rgb = Image.fromarray(arr[:, :, :3], "RGB")
    if palette_img is None:
        q = rgb.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    else:
        q = rgb.quantize(palette=palette_img, dither=Image.Dither.NONE)
    q_arr = np.array(q)
    pal = q.getpalette()
    if len(pal) < 768:
        pal = pal + [0] * (768 - len(pal))
    q_arr[alpha_mask] = 255
    res = Image.fromarray(q_arr, "P")
    res.putpalette(pal)
    res.info["transparency"] = 255
    return res, q


frames_rgba = [render_frame(i) for i in range(N_FRAMES)]

# Measure dog width in frame 0 (excluding ropes/plank below y=136)
f0_arr = np.array(frames_rgba[0])
dog_band = f0_arr[60:136, :, 3] > 0
xs = np.where(dog_band.any(axis=0))[0]
print("Frame 0 dog+rope width in upper band:", xs.max() - xs.min() + 1)

sheet_for_pal = Image.new("RGBA", (W * 4, H), (0, 0, 0, 0))
for idx, f_idx in enumerate([0, 6, 12, 18]):
    sheet_for_pal.paste(frames_rgba[f_idx], (idx * W, 0))
_, shared_pal = rgba_to_gif_frame(sheet_for_pal)

gif_frames = [rgba_to_gif_frame(f, palette_img=shared_pal)[0] for f in frames_rgba]

gif_path = os.path.join(OUT_DIR, "dog_swing.gif")
gif_frames[0].save(
    gif_path,
    save_all=True,
    append_images=gif_frames[1:],
    duration=DURATION_MS,
    loop=0,
    disposal=2,
    transparency=255,
    optimize=False,
)

# Preview sheet for visual verification
sample_ids = [0, 3, 6, 12, 18]
pad = 12
cw = len(sample_ids) * (W + pad) + pad
ch = (H + 20) + (86 + 20) * 2 + pad * 2
canvas = Image.new("RGB", (cw, ch), (245, 245, 245))

for i, fid in enumerate(sample_ids):
    x = pad + i * (W + pad)
    bg = Image.new("RGB", (W, H), (250, 250, 250))
    bg.paste(frames_rgba[fid], (0, 0), frames_rgba[fid])
    canvas.paste(bg, (x, pad))

y2 = pad + H + 20
for i, fid in enumerate(sample_ids):
    x = pad + i * (W + pad) + (W - 100) // 2
    bg = Image.new("RGB", (100, 86), (255, 255, 255))
    scaled = frames_rgba[fid].resize((100, 86), Image.Resampling.LANCZOS)
    bg.paste(scaled, (0, 0), scaled)
    canvas.paste(bg, (x, y2))

y3 = y2 + 86 + 20
for i, fid in enumerate(sample_ids):
    x = pad + i * (W + pad) + (W - 100) // 2
    bg = Image.new("RGB", (100, 86), (40, 44, 52))
    scaled = frames_rgba[fid].resize((100, 86), Image.Resampling.LANCZOS)
    bg.paste(scaled, (0, 0), scaled)
    canvas.paste(bg, (x, y3))

canvas.save(os.path.join(INT_DIR, "preview_sheet.png"))
print("Saved:", gif_path)