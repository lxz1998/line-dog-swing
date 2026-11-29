#!/usr/bin/env python3
"""线条小狗 Maltese 荡秋千（前后荡）  ->  dog_swing.gif

只用 Pillow + 标准库。运行:  python make_dog_swing.py

摆动方式：前后荡 —— 狗和木板朝观众来回，用「近大远小 + 近低远高」表达，没有任何旋转。
  * 近：整体 1.12 倍、位置略低；远：整体 0.90 倍、位置略高（以画面上方一点为缩放锚点）
  * 绳、板、狗整组一起缩放；构图照官方图：
      - 两根绳近乎平行，整体倾斜 20°（下端偏右），板垂直于绳、随绳倾（右高左低）
      - 狗保持直立、不跟着板歪；因为绳斜，左爪略低、右爪略高（官方也是这样）
  * 头大身小、两只大垂耳、毛绒粗描边、圆手抓绳、深棕厚板，4x 超采样，1-bit 透明无白边
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

# ------------------------------------------------------------------ 参数
W, H = 208, 172            # 画布
SS = 4                     # 超采样倍数
NFRAMES = 48               # 48 帧 x 50ms = 2.4s，一个完整的 近->远->近
DURATION_MS = 50
TILT = 20.0                # 绳/板整体倾斜角（固定，不随时间变）
K0 = 0.87                  # 设计单位 -> 像素 的基准比例（狗宽≈84px）
S_MID, S_AMP = 1.01, 0.11  # 缩放 0.90(远) ~ 1.12(近)
PA = (0.0, 35.0)           # 缩放锚点（设计坐标，在狗头上方）
Q = (103.0, 38.0)          # 锚点在画布上的位置（调到整体居中、近景不出界）
STROKE = 3.4               # 描边厚度（设计单位；缩小后仍 >2.6px）

OUT = Path(__file__).with_name("dog_swing.gif")

INK = (20, 16, 16, 255)
WHITE = (255, 255, 255, 255)
PLANK_TOP = (122, 76, 58, 255)
PLANK_FRONT = (78, 47, 36, 255)
PLANK_STREAK = (112, 70, 54, 255)
MOUTH = (214, 96, 96, 255)
TONGUE = (247, 150, 150, 255)
BOW = (196, 92, 56, 255)
BOW_DARK = (150, 62, 38, 255)


# ------------------------------------------------------------------ 画笔
class Pen:
    """所有形状在设计坐标里定义（狗直立、x=0 为狗中轴），经 T() 做 缩放+平移 后画出。没有旋转。"""

    def __init__(self, k):
        self.k = k
        self.img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def T(self, x, y):
        return ((Q[0] + self.k * (x - PA[0])) * SS, (Q[1] + self.k * (y - PA[1])) * SS)

    def circle(self, x, y, r, fill):
        px, py = self.T(x, y)
        R = r * self.k * SS
        self.d.ellipse([px - R, py - R, px + R, py + R], fill=fill)

    def ellipse(self, x, y, a, b, fill, n=40):
        self.poly([(x + a * math.cos(2 * math.pi * i / n),
                    y + b * math.sin(2 * math.pi * i / n)) for i in range(n)], fill)

    def poly(self, pts, fill):
        self.d.polygon([self.T(*p) for p in pts], fill=fill)

    def stroke(self, pts, w, fill, closed=False):
        P = [self.T(*p) for p in pts]
        if closed:
            P = P + [P[0]]
        ww = w * self.k * SS
        self.d.line(P, fill=fill, width=max(1, int(round(ww))), joint="curve")
        R = ww / 2
        for px, py in (P[:-1] if closed else P):
            self.d.ellipse([px - R, py - R, px + R, py + R], fill=fill)
        if not closed:
            px, py = P[-1]
            self.d.ellipse([px - R, py - R, px + R, py + R], fill=fill)


# ------------------------------------------------------------------ 毛团形状
class Shape:
    def __init__(self, circles, poly=None):
        self.circles = circles      # [(x, y, r)]
        self.poly = poly            # 内部填充多边形（可无）

    def rotated(self, anchor, deg):
        t = math.radians(deg)
        c, s = math.cos(t), math.sin(t)
        ax, ay = anchor

        def rp(x, y):
            dx, dy = x - ax, y - ay
            return ax + dx * c - dy * s, ay + dx * s + dy * c

        circles = [(*rp(x, y), r) for x, y, r in self.circles]
        poly = [rp(x, y) for x, y in self.poly] if self.poly else None
        return Shape(circles, poly)


def fluffy_ellipse(cx, cy, a, b, rb=5.0, depth=1.6, seed=1, spacing=1.6):
    """椭圆 + 一圈小毛团圆，轮廓略有起伏（像手绘的蓬松边）。"""
    rng = random.Random(seed)          # 固定种子：每一帧毛边一致
    ins = rb - depth
    h = ((a - b) / (a + b)) ** 2
    per = math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))
    n = max(6, int(per / (rb * spacing)))
    circles = []
    for i in range(n):
        t = 2 * math.pi * (i + rng.uniform(-0.15, 0.15)) / n
        r = rb * rng.uniform(0.92, 1.08)
        circles.append((cx + (a - ins) * math.cos(t), cy + (b - ins) * math.sin(t), r))
    poly = [(cx + (a - ins) * math.cos(2 * math.pi * k / 80),
             cy + (b - ins) * math.sin(2 * math.pi * k / 80)) for k in range(80)]
    return Shape(circles, poly)


def capsule(p0, p1, r):
    n = 8
    return Shape([(p0[0] + (p1[0] - p0[0]) * i / n,
                   p0[1] + (p1[1] - p0[1]) * i / n, r) for i in range(n + 1)])


def draw_shape(pen, sh, fill=WHITE, s=STROKE):
    for x, y, r in sh.circles:
        pen.circle(x, y, r + s, INK)
    if sh.poly:
        pen.poly(sh.poly, INK)
        pen.stroke(sh.poly, 2 * s, INK, closed=True)
    for x, y, r in sh.circles:
        pen.circle(x, y, r, fill)
    if sh.poly:
        pen.poly(sh.poly, fill)


def draw_poly(pen, pts, fill, s=STROKE):
    """带粗描边、圆角的多边形（木板用）。描边只向外长 s。"""
    pen.poly(pts, INK)
    pen.stroke(pts, 2 * s, INK, closed=True)
    pen.poly(pts, fill)


# ------------------------------------------------------------------ 几何（设计坐标）
_T = math.tan(math.radians(TILT))
_A = math.radians(-TILT)                    # 负角：板右端抬高
_C, _S = math.cos(_A), math.sin(_A)
ROPE_DIR = (math.sin(math.radians(TILT)), math.cos(math.radians(TILT)))   # 绳向下的方向（偏右 20°）
HW = 40.4                                   # 绳挂点离板中心的距离（沿板）
SEAT_Y = 130.0                              # 板中心高度
CHEST_Y = 105.0                             # 两根绳在狗胸口高度关于狗中轴对称


def plank_rel(x, y):
    """板局部坐标（x 沿板、y 朝前/下）-> 相对板中心的设计坐标偏移，只含 TILT 旋转。"""
    return (x * _C - y * _S, x * _S + y * _C)


_mx, _my = plank_rel(0, -1)
OP = (-_mx - (CHEST_Y - (SEAT_Y + _my)) * _T, SEAT_Y)    # 板中心：使两绳在胸口高度对称于 x=0


def plank_pt(x, y):
    dx, dy = plank_rel(x, y)
    return (OP[0] + dx, OP[1] + dy)


ATTACH = {-1: plank_pt(-HW, -1.0), 1: plank_pt(HW, -1.0)}


def rope_x(y, side):
    """绳在高度 y 处的 x（绳沿 ROPE_DIR 过挂点）。"""
    ax, ay = ATTACH[side]
    return ax + (y - ay) * _T


# ------------------------------------------------------------------ 画一帧
def render(k, phase):
    pen = Pen(k)

    # ---- 1. 座板（随绳倾斜 TILT°）：先前侧厚边，再顶面
    front = [(-50, 7), (50, 7), (50, 16), (47, 18), (-47, 18), (-50, 16)]
    draw_poly(pen, [plank_pt(*p) for p in front], PLANK_FRONT)
    for x0, x1 in ((-32, -14), (12, 36)):                      # 木纹
        pen.stroke([plank_pt(x0, 12.5), plank_pt(x1, 12.5)], 1.8, PLANK_STREAK)
    top = [(-48, 7), (48, 7), (44, -7), (-44, -7)]
    draw_poly(pen, [plank_pt(*p) for p in top], PLANK_TOP)

    # ---- 2. 手臂（藏在身体后面）。绳是斜的 -> 左爪低、右爪高
    PAW_Y = {-1: 112.0, 1: 98.0}
    paw_x = {s: rope_x(PAW_Y[s], s) - s * 2.5 for s in (-1, 1)}
    for s in (-1, 1):
        draw_shape(pen, capsule((s * 20, 108), (paw_x[s], PAW_Y[s] + 1), 4.6))

    # ---- 3. 身体 + 后脚（狗始终直立）
    draw_shape(pen, fluffy_ellipse(0, 113, 27, 21, rb=5.0, seed=11))
    for s in (-1, 1):
        draw_shape(pen, fluffy_ellipse(s * 15.5, 131.5, 7.5, 5.5, rb=3.2, depth=1.0, seed=20 + s))

    # ---- 4. 头
    draw_shape(pen, fluffy_ellipse(0, 70, 31, 23.5, rb=5.2, seed=41))

    # ---- 5. 耳朵：挂在头顶两侧、盖在脸颊上垂下来；随前后荡轻轻外张/收拢
    flare = 3.5 + 3.0 * math.sin(phase - 0.8)
    for s in (-1, 1):
        ear = fluffy_ellipse(s * 25.0, 77, 7.2, 25.5, rb=4.4, depth=1.5, seed=30 + s)
        ear = ear.rotated((s * 22, 52), -s * flare)
        draw_shape(pen, ear)

    # ---- 6. 脸：两个黑点眼、小鼻、张嘴笑
    for s in (-1, 1):
        pen.circle(s * 9.6, 65.0, 2.7, INK)
    mouth = [(x, 73.2 + 2.0 * (1 - (x / 11.0) ** 2)) for x in [-11.0 + 22 * i / 12 for i in range(13)]]
    mouth += [(11.0 * math.cos(math.radians(a)), 73.6 + 10.4 * math.sin(math.radians(a)))
              for a in range(10, 171, 10)]
    pen.poly(mouth, MOUTH)
    pen.circle(0, 80.8, 4.6, TONGUE)
    pen.stroke(mouth, 2.3, INK, closed=True)
    pen.ellipse(0, 69.8, 3.4, 2.5, INK)
    pen.stroke([(0, 71.6), (0, 74.2)], 1.8, INK)

    # ---- 7. 蝴蝶结
    for s in (-1, 1):
        wing = [(s * 2.0, 98.0), (s * 11.5, 92.8), (s * 12.5, 103.0)]
        draw_poly(pen, wing, BOW, s=1.8)
    draw_poly(pen, [(-2.6, 95.0), (2.6, 95.0), (2.6, 101.0), (-2.6, 101.0)], BOW_DARK, s=1.5)

    # ---- 8. 绳：两根近乎平行、整体倾斜 TILT°，从画面上方斜下来连到板两端（无横梁）
    for s in (-1, 1):
        ax, ay = ATTACH[s]
        top_pt = (ax - ROPE_DIR[0] * 400, ay - ROPE_DIR[1] * 400)
        pen.stroke([top_pt, (ax, ay)], 3.6, INK)
        pen.circle(ax, ay, 3.8, INK)                          # 绳穿过板的孔

    # ---- 9. 前爪：圆手盖在绳上
    for s in (-1, 1):
        draw_shape(pen, fluffy_ellipse(paw_x[s], PAW_Y[s], 6.2, 6.5, rb=3.2, depth=1.0, seed=50 + s))

    return pen.img.resize((W, H), Image.BOX)


# ------------------------------------------------------------------ GIF 打包（1-bit 透明 + 全局调色板）
def to_gif(frames, path):
    opaque_rgb, masks = [], []
    for fr in frames:
        a = fr.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        masks.append(a)
        bg = Image.new("RGB", fr.size, (0, 0, 0))
        bg.paste(fr.convert("RGB"), mask=a)
        opaque_rgb.append(bg)

    sheet = Image.new("RGB", (W * 8, H * ((len(frames) + 7) // 8)), (0, 0, 0))
    for i, im in enumerate(opaque_rgb):
        sheet.paste(im, ((i % 8) * W, (i // 8) * H))
    pal = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    plist = (pal.getpalette() or [])[:765]
    plist += [0] * (765 - len(plist)) + [0, 255, 0]           # 第 255 号 = 透明占位
    pal.putpalette(plist)

    out = []
    for im, m in zip(opaque_rgb, masks):
        p = im.quantize(palette=pal, dither=Image.Dither.NONE)
        p.paste(255, mask=m.point(lambda v: 255 - v))
        out.append(p)
    out[0].save(path, save_all=True, append_images=out[1:], duration=DURATION_MS,
                loop=0, transparency=255, disposal=2, optimize=False)


def main():
    frames = []
    for i in range(NFRAMES):
        phase = 2 * math.pi * i / NFRAMES                    # 首尾相接：第 NFRAMES 帧 == 第 0 帧
        scale = S_MID + S_AMP * math.sin(phase)              # 0.90(远) ~ 1.12(近)
        frames.append(render(K0 * scale, phase))
    to_gif(frames, OUT)
    print("wrote", OUT, f"({NFRAMES} frames, {NFRAMES * DURATION_MS / 1000:.2f}s)")


if __name__ == "__main__":
    main()
