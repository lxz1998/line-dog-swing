#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""线条小狗 Maltese 荡秋千（前后荡）—— 纯代码手绘版 -> dog_swing.gif

按官方图 refs/official-swing.jpg 的比例与姿态手绘：
  * 正面、左右对称的白色蓬松马尔济斯，粗黑描边、两只垂耳、两个黑点眼、张嘴笑+粉舌
  * 两只前爪举高、始终抓在绳上；深棕厚木板；两根绳近乎平行、整体向右倾约 20°、画面上方出画、无横梁
  * 摆动方式：前后荡（近大远小 + 近低远高），绝不整体旋转

摆动模型（透视钟摆）：
  画外汇聚点 PIVOT 在画面上方。整组（板+狗）绕 PIVOT 做透视缩放 k，
  绳的上端固定在画面顶端，只有绳的下端跟着板走 —— 绳头不飘，画面才像"朝观众荡过来"。
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 208, 172          # 画布
SS = 4                   # 超采样倍数
NFRAMES = 48             # 48 帧 x 50ms = 2.40s，正好一个完整周期
DURATION_MS = 50
AMP = 0.045              # 前后荡缩放振幅：远 0.955 / 近 1.045
PIVOT = (104.0, -120.0)  # 缩放锚点（画布上方，绳在画外的汇聚处）
RIG_Y = -5.0              # 整组垂直偏移：近端放大时木板仍不触画布下沿
STROKE = 3.2             # 描边厚度（画布像素），缩到 100 宽仍约 1.5px

INK = (26, 22, 22, 255)
WHITE = (255, 255, 255, 255)
MOUTH = (150, 82, 76, 255)
TONGUE = (214, 120, 112, 255)
PLANK_TOP = (116, 74, 54, 255)
PLANK_FRONT = (74, 46, 34, 255)
PLANK_GRAIN = (48, 30, 22, 255)

ROPE_TOP_L = (12.0, 0.0)
ROPE_TOP_R = (134.0, 0.0)
ATTACH_L = (68.0, 137.0)    # 左绳挂点（板左端内侧）
ATTACH_R = (166.0, 124.0)   # 右绳挂点（板右端）
PAW_T_L = 0.642              # 左爪在绳上的位置（自绳上端起算）
PAW_T_R = 0.710              # 右爪在绳上的位置（两爪等高）

OUT_DIR = Path(__file__).resolve().parent
OUT = OUT_DIR / "dog_swing.gif"


# ---------------------------------------------------------------- 画笔
class Pen:
    """设计坐标 -> 画布坐标；缩放锚点 PIVOT，整体缩放 k，无旋转。"""

    def __init__(self, k):
        self.k = k
        self.img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def T(self, x, y):
        # RIG_Y：整组（板+狗）比绳端再抬高一点，给"近端"留出下沿余量
        return ((PIVOT[0] + self.k * (x - PIVOT[0])) * SS,
                (PIVOT[1] + self.k * (y - PIVOT[1]) + RIG_Y) * SS)

    def F(self, x, y):
        return (x * SS, y * SS)

    def poly(self, pts, fill, ink=False, w=STROKE):
        P = [self.T(*p) for p in pts]
        if ink:
            self.d.line(P + [P[0]], fill=INK, width=max(1, int(round(w * 2 * self.k * SS))),
                        joint="curve")
        self.d.polygon(P, fill=fill)

    def line(self, p0, p1, fill=INK, w=STROKE):
        self.d.line([self.T(*p0), self.T(*p1)], fill=fill,
                    width=max(1, int(round(w * self.k * SS))), joint="curve")

    def fixed_line(self, p0, p1, fill=INK, w=STROKE):
        self.d.line([self.F(*p0), self.F(*p1)], fill=fill,
                    width=max(1, int(round(w * SS))), joint="curve")

    def circle(self, x, y, r, fill):
        px, py = self.T(x, y)
        R = r * self.k * SS
        self.d.ellipse([px - R, py - R, px + R, py + R], fill=fill)

    def ellipse(self, x, y, a, b, fill):
        px, py = self.T(x, y)
        A, B = a * self.k * SS, b * self.k * SS
        self.d.ellipse([px - A, py - B, px + A, py + B], fill=fill)

    def fluffy(self, cx, cy, a, b, rb, depth, ring, fill=WHITE):
        """毛团造型：墨内核+墨毛团 -> 白内核+白毛团，得到 STROKE 粗的蓬松描边。"""
        self.ellipse(cx, cy, a - rb + depth + STROKE, b - rb + depth + STROKE, INK)
        for x, y, r in ring:
            self.circle(x, y, r + STROKE, INK)
        self.ellipse(cx, cy, a - rb + depth, b - rb + depth, fill)
        for x, y, r in ring:
            self.circle(x, y, r, fill)

    def limb(self, p0, p1, r, fill=WHITE):
        """圆头肢体：先墨后白。"""
        pts = capsule(p0, p1, r)
        for x, y, rr in pts:
            self.circle(x, y, rr + STROKE * 0.5, INK)
        for x, y, rr in pts:
            self.circle(x, y, rr, fill)


# ---------------------------------------------------------------- 毛边
def scallop_ring(cx, cy, a, b, rb, depth=1.0, seed=1, spacing=1.45):
    rng = random.Random(seed)
    h = ((a - b) / (a + b)) ** 2
    per = math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))
    n = max(10, int(per / (rb * spacing)))
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        # 沿法线方向随机推拉一点，像手画��不是数学圆
        d = depth + rng.uniform(-0.45, 0.45)
        x = cx + (a - rb + d) * math.cos(t)
        y = cy + (b - rb + d) * math.sin(t)
        out.append((x, y, rb * rng.uniform(0.78, 1.22)))
    return out


def capsule(p0, p1, r, n=7):
    pts = []
    for i in range(n + 1):
        pts.append((p0[0] + (p1[0] - p0[0]) * i / n,
                     p0[1] + (p1[1] - p0[1]) * i / n, r))
    return pts


# ---------------------------------------------------------------- 帽子/领结
HAT_BROWN = (140, 92, 66, 255)
HAT_DARK = (104, 64, 46, 255)


def draw_hat(pen):
    """猎鹿帽：两个圆帽瓣 + 格纹圆顶 + 帽檐。"""
    for lx in (91, 117):
        pen.circle(lx, 24, 7.0 + STROKE, INK)
        pen.circle(lx, 24, 7.0, HAT_BROWN)

    pen.ellipse(104, 33, 25 + STROKE, 10 + STROKE, INK)
    pen.ellipse(104, 33, 25, 10, HAT_BROWN)
    for gx in range(78, 131, 8):
        for gy in range(22, 45, 8):
            if ((gx - 104) / 25.0) ** 2 + ((gy - 33) / 10.0) ** 2 < 0.9:
                if ((gx + gy) // 8) % 2 == 0:
                    pen.poly([(gx, gy), (gx + 8, gy), (gx + 8, gy + 8), (gx, gy + 8)], HAT_DARK)

    pen.poly([(75, 47), (133, 47), (133, 36), (75, 36)], HAT_BROWN, ink=True, w=STROKE)
    for gx in range(77, 132, 9):
        for gy in range(37, 46, 8):
            if ((gx + gy) // 8) % 2 == 0:
                pen.poly([(gx, gy), (gx + 9, gy), (gx + 9, gy + 8), (gx, gy + 8)], HAT_DARK)


def draw_bow(pen):
    """格纹领结（官图标志，装饰不计入判定）。"""
    for s in (-1, 1):
        pen.poly([(104 + s * 2, 92), (104 + s * 20, 88), (104 + s * 21, 103), (104 + s * 3, 100)],
                 HAT_BROWN, ink=True, w=STROKE * 0.8)
    pen.circle(104, 95, 5.0, INK)
    pen.circle(104, 95, 3.4, HAT_DARK)


# ---------------------------------------------------------------- 单帧
def render(k):
    pen = Pen(k)

    # --- 绳：上端固定在画布顶端，下端跟着挂点走 ---
    bl = pen.T(*ATTACH_L)
    br = pen.T(*ATTACH_R)
    pen.fixed_line(ROPE_TOP_L, (bl[0] / SS, bl[1] / SS), INK, STROKE * 0.85)
    pen.fixed_line(ROPE_TOP_R, (br[0] / SS, br[1] / SS), INK, STROKE * 0.85)

    paw_l = (ROPE_TOP_L[0] + (bl[0] / SS - ROPE_TOP_L[0]) * PAW_T_L,
             ROPE_TOP_L[1] + (bl[1] / SS - ROPE_TOP_L[1]) * PAW_T_L)
    paw_r = (ROPE_TOP_R[0] + (br[0] / SS - ROPE_TOP_R[0]) * PAW_T_R,
             ROPE_TOP_R[1] + (br[1] / SS - ROPE_TOP_R[1]) * PAW_T_R)

    # --- 座板（厚木板，右端随绳略高） ---
    A = (42.0, 141.0)
    B = (168.0, 123.0)
    pen.poly([(A[0] + 2, A[1] - 9), (B[0] + 2, B[1] - 9), B, A], PLANK_TOP, ink=True, w=STROKE * 0.9)
    pen.poly([A, B, (B[0], B[1] + 16), (A[0], A[1] + 16)], PLANK_FRONT, ink=True, w=STROKE)
    pen.line((A[0] + 8, A[1] + 9), (B[0] - 12, B[1] + 9), PLANK_GRAIN, STROKE * 0.7)
    for (hx, hy) in (ATTACH_L, ATTACH_R):
        pen.circle(hx, hy - 4.5, 2.2, PLANK_GRAIN)

    # --- 身体（蓬松） ---
    pen.fluffy(104, 106, 43, 29, 3.1, 1.0, scallop_ring(104, 106, 43, 29, 3.1, 1.0, 11, 1.25))

    # --- 手臂：从肩伸到爪（盖住绳，像抓着） ---
    pen.limb((82, 94), paw_l, 7.0)
    pen.limb((126, 94), paw_r, 7.0)

    # --- 头（圆润蓬松） ---
    pen.fluffy(104, 66, 26, 23, 2.3, 0.7,
               scallop_ring(104, 66, 26, 23, 2.3, 0.7, 23, 1.45))

    # --- 两只垂耳（从头两侧自然垂下，藏在帽檐下） ---
    pen.fluffy(80, 71, 7.4, 29, 2.4, 0.8, scallop_ring(80, 71, 7.4, 29, 2.4, 0.8, 31, 1.25))
    pen.fluffy(128, 71, 7.4, 29, 2.4, 0.8, scallop_ring(128, 71, 7.4, 29, 2.4, 0.8, 37, 1.25))

    # --- 猎鹿帽：两个圆帽瓣 + 格纹圆顶 + 帽檐（官图标志） ---
    draw_hat(pen)

    # --- 格纹领结 ---
    draw_bow(pen)

    # --- 脸：两个黑点眼、小鼻、张嘴笑 ---
    pen.circle(95, 62, 2.7, INK)
    pen.circle(113, 62, 2.7, INK)
    pen.ellipse(104, 68, 3.8, 2.7, INK)
    pen.line((104, 70.5), (104, 74.0), INK, 2.0)
    upper = [(90, 75.0), (95, 77.5), (100, 78.4), (104, 78.6), (108, 78.4), (113, 77.5), (118, 75.0)]
    lower = [(116, 79.6), (111, 82.4), (104, 83.4), (97, 82.4), (92, 79.6)]
    pen.poly(upper + lower, MOUTH, ink=True, w=STROKE * 0.8)
    pen.ellipse(104, 81.0, 5.4, 3.4, TONGUE)

    # --- 前爪：圆手按在绳上（最后画，压住绳） ---
    for p in (paw_l, paw_r):
        pen.circle(p[0], p[1], 7.0 + STROKE, INK)
        pen.circle(p[0], p[1], 7.0, WHITE)

    return pen.img.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- GIF
def to_gif(frames, path, duration=DURATION_MS):
    """全局调色板 + 1bit 透明（255 号索引透明），白毛不掉成灰。"""
    masks, opaques = [], []
    for fr in frames:
        a = fr.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        masks.append(a)
        bg = Image.new("RGB", fr.size, (0, 0, 0))
        bg.paste(fr.convert("RGB"), mask=a)
        opaques.append(bg)

    sheet = Image.new("RGB", (W * 8, H * ((len(frames) + 7) // 8)), (0, 0, 0))
    for i, im in enumerate(opaques):
        sheet.paste(im, ((i % 8) * W, (i // 8) * H))
    pal = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    plist = (pal.getpalette() or [])[:765]
    plist += [0] * (765 - len(plist)) + [0, 255, 0]
    pal.putpalette(plist)

    out = []
    for im, m in zip(opaques, masks):
        p = im.quantize(palette=pal, dither=Image.Dither.NONE)
        p.paste(255, mask=m.point(lambda v: 255 - v))
        out.append(p)
    out[0].save(path, save_all=True, append_images=out[1:], duration=duration,
                loop=0, transparency=255, disposal=2, optimize=False)


def main():
    frames = []
    for i in range(NFRAMES):
        phase = 2 * math.pi * i / NFRAMES
        k = 1.0 + AMP * math.sin(phase)
        frames.append(render(k))
    to_gif(frames, OUT)

    fr_dir = OUT_DIR / "frames"
    fr_dir.mkdir(exist_ok=True)
    for i, fr in enumerate(frames):
        fr.save(fr_dir / f"f{i:02d}.png")

    prev = frames[0].copy()
    prev.thumbnail((100, 86))
    prev.save(OUT_DIR / "preview100.png")
    print(f"wrote {OUT} ({NFRAMES} frames, {NFRAMES * DURATION_MS / 1000:.2f}s, {W}x{H})")


if __name__ == "__main__":
    main()
