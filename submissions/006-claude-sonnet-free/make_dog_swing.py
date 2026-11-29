#!/usr/bin/env python3
"""线条小狗 Maltese 荡秋千  ->  dog_swing.gif

只用 Pillow + 标准库。运行:  python make_dog_swing.py

设计要点（针对仓库里前 5 次失败的原因）:
  * 头大身小：头+耳约占整只狗六成高；两只大垂耳挂在头两侧
  * 蓬松轮廓：每个部件 = 一圈略有起伏的"毛团圆"，外面包一圈粗黑描边
  * 两根绳向上"收拢"到画面上方 95px 处的吊点；绳、板、狗整体绕这个点刚体摆动
    （吊点在画外，但绳在画面顶边的间距随摆动几乎不动 -> 读得出"挂在上面"）
  * 爪子是圆手，盖在绳上；耳朵带一点滞后的甩动（与摆动同周期，保证无缝循环）
  * 4x 超采样绘制 -> 缩到 208x172；描边外缘一律是黑色，所以 1-bit 透明没有白边
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

# ------------------------------------------------------------------ 参数
W, H = 208, 172            # 画布
SS = 4                     # 超采样倍数
NFRAMES = 48               # 48 帧 x 50ms = 2.4s，一个完整来回
DURATION_MS = 50
AMP = 11.0                 # 摆幅 ±11°（再大板的外端会被 208 宽的画布裁掉）
CX = 104                   # 画布水平中心；局部坐标 x=0 对应 CX
PIV = (0.0, -95.0)         # 吊点（局部坐标，画面上方）
STROKE = 3.0               # 描边厚度（208 尺度；缩到 100 宽约 1.5px）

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
    """所有形状先在"静止姿态"的局部坐标里定义，再经 T() 绕吊点转 theta 度后画出。"""

    def __init__(self, theta_deg):
        self.img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        t = math.radians(theta_deg)
        self.c, self.s = math.cos(t), math.sin(t)

    def T(self, x, y):
        dx, dy = x - PIV[0], y - PIV[1]
        rx = dx * self.c - dy * self.s
        ry = dx * self.s + dy * self.c
        return ((CX + PIV[0] + rx) * SS, (PIV[1] + ry) * SS)

    def circle(self, x, y, r, fill):
        px, py = self.T(x, y)
        R = r * SS
        self.d.ellipse([px - R, py - R, px + R, py + R], fill=fill)

    def ellipse(self, x, y, a, b, fill, n=40):
        self.poly([(x + a * math.cos(2 * math.pi * k / n),
                    y + b * math.sin(2 * math.pi * k / n)) for k in range(n)], fill)

    def poly(self, pts, fill):
        self.d.polygon([self.T(*p) for p in pts], fill=fill)

    def stroke(self, pts, w, fill, closed=False):
        P = [self.T(*p) for p in pts]
        if closed:
            P = P + [P[0]]
        self.d.line(P, fill=fill, width=max(1, int(round(w * SS))), joint="curve")
        R = w * SS / 2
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


# ------------------------------------------------------------------ 几何常量（局部坐标，x=0 为狗的中轴）
PLANK_Y_TOP_BACK = 123.0
PLANK_Y_TOP_FRONT = 137.0
PLANK_Y_BOTTOM = 148.0
ROPE_ATTACH = (46.0, 129.0)     # 绳在板上的挂点（右侧；左侧取负）


def rope_x(y, side):
    """绳在高度 y 处的 x：由吊点 PIV 指向挂点的直线。"""
    ax, ay = ROPE_ATTACH
    k = (y - PIV[1]) / (ay - PIV[1])
    return side * ax * k


# ------------------------------------------------------------------ 画一帧
def render(theta, phase):
    pen = Pen(theta)

    # ---- 1. 座板：先前侧厚边，再顶面
    front = [(-50, PLANK_Y_TOP_FRONT), (50, PLANK_Y_TOP_FRONT),
             (50, PLANK_Y_BOTTOM - 2), (47, PLANK_Y_BOTTOM), (-47, PLANK_Y_BOTTOM),
             (-50, PLANK_Y_BOTTOM - 2)]
    draw_poly(pen, front, PLANK_FRONT)
    for x0, x1 in ((-32, -14), (12, 36)):                      # 木纹
        pen.stroke([(x0, 142.5), (x1, 142.5)], 1.8, PLANK_STREAK)
    top = [(-48, PLANK_Y_TOP_FRONT), (48, PLANK_Y_TOP_FRONT),
           (44, PLANK_Y_TOP_BACK), (-44, PLANK_Y_TOP_BACK)]
    draw_poly(pen, top, PLANK_TOP)

    # ---- 2. 手臂（藏在身体后面，只露出向外上抬的那一截）
    PAW_Y = 100.5
    paw_x = {s: s * (abs(rope_x(PAW_Y, 1)) - 2.5) for s in (-1, 1)}
    for s in (-1, 1):
        draw_shape(pen, capsule((s * 20, 108), (paw_x[s], PAW_Y + 1), 4.6))

    # ---- 3. 身体 + 后脚
    draw_shape(pen, fluffy_ellipse(0, 113, 27, 21, rb=5.0, seed=11))
    for s in (-1, 1):
        draw_shape(pen, fluffy_ellipse(s * 15.5, 131.5, 7.5, 5.5, rb=3.2, depth=1.0, seed=20 + s))

    # ---- 4. 头（偏宽偏扁，头大身小）
    draw_shape(pen, fluffy_ellipse(0, 70, 31, 23.5, rb=5.2, seed=41))

    # ---- 5. 耳朵：挂在头顶两侧、盖在脸颊上垂下来；带滞后的甩动
    ear_sway = 6.0 * math.sin(phase - 0.9)
    for s in (-1, 1):
        ear = fluffy_ellipse(s * 25.0, 77, 7.2, 25.5, rb=4.4, depth=1.5, seed=30 + s)
        ear = ear.rotated((s * 22, 52), -s * 3.5 + ear_sway)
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

    # ---- 8. 绳（吊点 -> 板两端；画在耳朵之上、爪子之下）
    for s in (-1, 1):
        a = (s * ROPE_ATTACH[0], ROPE_ATTACH[1])
        pen.stroke([PIV, a], 3.2, INK)
        pen.circle(a[0], a[1], 3.6, INK)                      # 绳穿过板的孔

    # ---- 9. 前爪：圆手盖在绳上
    for s in (-1, 1):
        draw_shape(pen, fluffy_ellipse(paw_x[s], PAW_Y, 6.2, 6.5, rb=3.2, depth=1.0, seed=50 + s))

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
    for k in range(NFRAMES):
        phase = 2 * math.pi * k / NFRAMES                    # 首尾相接：第 NFRAMES 帧 == 第 0 帧
        frames.append(render(AMP * math.sin(phase), phase))
    to_gif(frames, OUT)
    print("wrote", OUT, f"({NFRAMES} frames, {NFRAMES * DURATION_MS / 1000:.2f}s)")


if __name__ == "__main__":
    main()
