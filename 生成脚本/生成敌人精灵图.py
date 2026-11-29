# -*- coding: utf-8 -*-
"""
末日逃生 · 首关敌人精灵生成器
沿用主角包（实验样本001）的配色、块面与存储模式：
  图集 PNG + JSON（cellSize / pivotPx / frames / animations）+ 逐帧 PNG

输出目录：游戏图片/敌人动作/<包名>/
运行：python 生成敌人精灵图.py
"""

import os
import json
import zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "游戏图片", "敌人动作")
FONT = "C:/Windows/Fonts/msyh.ttc"

# ---------------------------------------------------------------- 调色板
DARK = (19, 39, 24)          # 主角发色，统一用作最深色
SKIN = (252, 181, 130)

# 变异人：病态绿皮 + 破布外套（4 色 + 1 光）
M_SKIN = (150, 168, 120)
M_SKIN_D = (108, 126, 88)
M_COAT = (58, 72, 54)
M_LEG = (34, 46, 34)
GLOW = (156, 244, 212)

# 藻类兽：藻绿 + 荧光
ALG = (82, 126, 72)
ALG_L = (128, 172, 96)
ALG_D = (44, 72, 50)
ALG_GLOW = (176, 240, 188)

# 卖场巨植：树皮褐 + 叶绿
BARK = (78, 62, 44)
BARK_D = (48, 37, 26)
LEAF = (74, 118, 66)
LEAF_L = (126, 168, 96)
POD = (128, 100, 62)

ANIMS = [("idle", 2), ("walk", 4), ("attack", 4), ("death", 7)]
DIRS = ["down", "left", "right", "up"]
DUR = {"idle": 480, "walk": 110, "attack": 90, "death": 100}


def new(cell):
    return Image.new("RGBA", (cell, cell), (0, 0, 0, 0))


def R(im, x, y, w, h, c):
    if w <= 0 or h <= 0:
        return
    ImageDraw.Draw(im).rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def E(im, cx, cy, rx, ry, c):
    if rx <= 0 or ry <= 0:
        return
    ImageDraw.Draw(im).ellipse([cx - rx, cy - ry, cx + rx - 1, cy + ry - 1], fill=c)


def P(im, pts, c):
    ImageDraw.Draw(im).polygon(pts, fill=c)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)


# ---------------------------------------------------------------- 变异人 32x32
def mutant(dirname, anim, i):
    if dirname == "right":
        return mutant("left", anim, i).transpose(Image.FLIP_LEFT_RIGHT)
    if anim == "death":
        return mut_death(i)
    if dirname == "left":
        return mut_left(anim, i)
    return mut_front(anim, i, back=(dirname == "up"))


MUT_POSE = {
    "idle": [dict(bob=0), dict(bob=-1)],
    "walk": [dict(bob=0, lL=0, lR=0, ax=0), dict(bob=-1, lL=1, lR=0, ax=-1),
             dict(bob=0, lL=0, lR=0, ax=0), dict(bob=-1, lL=0, lR=1, ax=1)],
    "attack": [dict(bob=1, arm="side"), dict(bob=-1, arm="up"),
               dict(bob=0, arm="slam"), dict(bob=0, arm="half")],
}


def mut_front(anim, i, back=False):
    im = new(32)
    p = MUT_POSE[anim][i]
    dy = p.get("bob", 0)
    lL, lR = p.get("lL", 0), p.get("lR", 0)
    ax = p.get("ax", 0)
    arm = p.get("arm", "side")

    # 腿
    R(im, 11, 19, 4, 6 - lL, M_LEG)
    R(im, 17, 19, 4, 6 - lR, M_LEG)
    # 长臂（画面左，提前画以便被躯干压住一部分）
    if arm == "side":
        R(im, 6 + ax, 13 + dy, 3, 4, M_SKIN)
        R(im, 5 + ax, 17 + dy, 3, 5, M_SKIN)
        R(im, 5 + ax, 22 + dy, 3, 2, M_SKIN_D)
    elif arm == "up":
        R(im, 6 + ax, 5 + dy, 3, 9, M_SKIN)
        R(im, 6 + ax, 5 + dy, 1, 9, M_SKIN_D)
        R(im, 5 + ax, 4 + dy, 4, 2, M_SKIN_D)
    # 躯干
    R(im, 9, 12 + dy, 13, 7, M_COAT)
    R(im, 9, 12 + dy, 13, 1, shade(M_COAT, 1.3))
    R(im, 9, 18 + dy, 3, 2, M_LEG)          # 破布下摆
    R(im, 19, 18 + dy, 3, 1, M_LEG)
    R(im, 15, 15 + dy, 3, 3, M_LEG)          # 胸口破洞
    # 短臂（画面右）
    R(im, 22, 13 + dy, 3, 4, M_SKIN)
    R(im, 23, 17 + dy, 2, 3, M_SKIN)
    R(im, 23, 20 + dy, 2, 2, M_SKIN_D)
    # 肩骨刺
    R(im, 7, 11 + dy, 2, 3, M_SKIN_D)
    # 头
    hy = 3 + dy
    R(im, 10, hy, 11, 9, M_SKIN)
    R(im, 10, hy, 11, 3, DARK)               # 短发帽
    if back:
        R(im, 10, hy, 11, 6, DARK)               # 后脑整片暗发
        R(im, 11, hy + 6, 9, 2, M_SKIN_D)
    else:
        R(im, 12, hy + 4, 3, 2, GLOW)        # 发光眼
        R(im, 17, hy + 4, 3, 2, DARK)        # 空洞眼
        R(im, 10, hy + 4, 1, 2, M_SKIN_D)
        R(im, 14, hy + 7, 5, 1, M_SKIN_D)
        R(im, 15, hy + 7, 1, 1, DARK)
    # 脖颈
    R(im, 12, hy + 8, 7, 1, M_SKIN_D)
    # 攻击vung
    if arm == "slam":
        R(im, 8, 12 + dy, 4, 15, M_SKIN)
        R(im, 8, 12 + dy, 1, 15, M_SKIN_D)
        R(im, 7, 26 + dy, 6, 3, M_SKIN_D)
        R(im, 9, 29 + dy, 2, 2, M_SKIN)
    elif arm == "half":
        R(im, 8, 12 + dy, 4, 9, M_SKIN)
        R(im, 7, 20 + dy, 6, 3, M_SKIN_D)
    return im

def mut_left(anim, i):
    im = new(32)
    p = MUT_POSE[anim][i]
    dy = p.get("bob", 0)
    stride = [0, -1, 0, 1][i] if anim == "walk" else 0
    arm = p.get("arm", "side")

    # 后腿 / 前腿
    R(im, 14 - stride, 19, 4, 6, shade(M_LEG, 0.8))
    R(im, 16 + stride, 19, 4, 6, M_LEG)
    # 后臂
    R(im, 19, 12 + dy, 3, 8, M_SKIN_D)
    # 躯干
    R(im, 11, 11 + dy, 10, 8, M_COAT)
    R(im, 11, 11 + dy, 10, 1, shade(M_COAT, 1.3))
    R(im, 16, 15 + dy, 3, 3, M_LEG)
    # 前臂（朝左）
    if arm == "side":
        R(im, 8, 12 + dy, 4, 10, M_SKIN)
        R(im, 8, 21 + dy, 4, 2, M_SKIN_D)
    elif arm == "up":
        R(im, 9, 9 + dy, 9, 3, M_SKIN)
        R(im, 9, 9 + dy, 9, 1, M_SKIN_D)
    elif arm in ("slam", "half"):
        ln = 14 if arm == "slam" else 8
        R(im, 8, 12 + dy, ln, 4, M_SKIN)
        R(im, 8, 15 + dy, ln, 1, M_SKIN_D)
        R(im, 8 - 0, 12 + dy, 3, 5, M_SKIN_D)
        if arm == "slam":
            R(im, 2, 11 + dy, 3, 6, M_SKIN_D)
    # 头（侧面）
    hy = 3 + dy
    R(im, 10, hy, 10, 9, M_SKIN)
    R(im, 10, hy, 10, 3, DARK)
    R(im, 9, hy + 6, 11, 3, M_SKIN)          # 前伸下颌
    R(im, 10, hy + 8, 6, 1, M_SKIN_D)
    R(im, 11, hy + 4, 3, 2, GLOW)
    R(im, 11, hy + 7, 5, 1, M_SKIN_D)
    R(im, 10, hy + 3, 4, 1, M_SKIN_D)
    return im


def mut_death(i):
    im = new(32)
    if i == 0:      # 受击后仰
        R(im, 11, 19, 4, 6, M_LEG)
        R(im, 17, 19, 4, 6, M_LEG)
        R(im, 11, 12, 13, 7, M_COAT)
        R(im, 8, 12, 3, 10, M_SKIN)
        R(im, 24, 12, 4, 6, M_SKIN_D)
        R(im, 12, 2, 11, 9, M_SKIN)
        R(im, 12, 2, 11, 3, DARK)
        R(im, 14, 6, 3, 2, GLOW)
    elif i == 1:    # 屈膝
        R(im, 11, 22, 4, 3, M_LEG)
        R(im, 17, 22, 4, 3, M_LEG)
        R(im, 9, 15, 13, 7, M_COAT)
        R(im, 6, 15, 3, 8, M_SKIN)
        R(im, 10, 7, 11, 8, M_SKIN)
        R(im, 10, 7, 11, 3, DARK)
        R(im, 12, 10, 3, 2, shade(GLOW, 0.9))
    elif i == 2:    # 跪倒
        R(im, 10, 23, 12, 2, M_LEG)
        R(im, 8, 18, 14, 6, M_COAT)
        R(im, 5, 18, 3, 6, M_SKIN)
        R(im, 8, 11, 11, 7, M_SKIN)
        R(im, 8, 11, 11, 2, DARK)
        R(im, 10, 14, 3, 2, shade(GLOW, 0.8))
    elif i == 3:    # 侧倒
        R(im, 4, 20, 22, 5, M_COAT)
        R(im, 3, 16, 10, 8, M_SKIN)
        R(im, 3, 16, 10, 2, DARK)
        R(im, 5, 19, 2, 2, shade(GLOW, 0.7))
    else:           # 完全倒地
        f = [1.0, 0.85, 0.7][min(i - 4, 2)]
        R(im, 2, 20, 26, 4, shade(M_COAT, f))     # 躯干横躺
        R(im, 1, 17, 10, 7, shade(M_SKIN, f))     # 头
        R(im, 1, 17, 10, 2, shade(DARK, f))
        R(im, 3, 19, 2, 2, shade(GLOW, f))
        R(im, 11, 23, 6, 2, shade(M_LEG, f))      # 腿
        R(im, 20, 17, 8, 2, shade(M_SKIN, f))     # 伸出的一条手臂
    return im


# ---------------------------------------------------------------- 藻类兽 32x32
def algae(dirname, anim, i):
    if dirname == "right":
        return algae("left", anim, i).transpose(Image.FLIP_LEFT_RIGHT)
    if anim == "death":
        return alg_death(i)
    if dirname == "left":
        return alg_left(anim, i)
    return alg_front(anim, i, back=(dirname == "up"))


ALG_POSE = {
    "idle": [(10, 6, 20), (11, 5, 21)],
    "walk": [(11, 6, 20), (9, 7, 19), (11, 5, 21), (9, 6, 20)],
    "attack": [(11, 4, 20), (12, 4, 20), (8, 5, 21), (10, 5, 20)],
}


def alg_front(anim, i, back=False):
    im = new(32)
    rx, ry, py = ALG_POSE[anim][i]
    reach = [0, 0, 4, 1][i] if anim == "attack" else 0

    # 伪足（攻击前伸）
    if reach:
        E(im, 16, py + ry + reach, 6, 3, ALG)
        E(im, 16, py + ry + reach, 4, 2, ALG_D)
    # 主体
    E(im, 16, py, rx, ry, ALG)
    R(im, 16 - rx + 2, py + ry - 3, 2 * rx - 4, 2, ALG_D)   # 底部压暗
    # 顶部藻团（不对称，避免像头发）
    E(im, 11, py - ry + 1, 4, 2, ALG_L)
    E(im, 17, py - ry - 1, 5, 3, ALG_L)
    E(im, 22, py - ry + 2, 3, 2, shade(ALG_L, 1.12))
    R(im, 13, py - ry + 1, 2, 1, shade(ALG_L, 1.15))
    # 触须脚（露在体外）
    R(im, 8, py + ry - 2, 3, 4, ALG_D)
    R(im, 15, py + ry - 2, 3, 4, ALG_D)
    R(im, 22, py + ry - 2, 3, 3, ALG_D)
    R(im, 8, py + ry + 2, 2, 1, shade(ALG_D, 0.8))
    R(im, 15, py + ry + 2, 2, 1, shade(ALG_D, 0.8))
    # 眼与口
    if not back:
        R(im, 11, py - 4, 3, 3, ALG_GLOW)
        R(im, 19, py - 4, 3, 3, ALG_GLOW)
        R(im, 11, py - 1, 3, 1, ALG_D)
        R(im, 19, py - 1, 3, 1, ALG_D)
        R(im, 13, py + 3, 7, 2, DARK)            # 裂口
        R(im, 14, py + 3, 1, 1, ALG_L)
        R(im, 17, py + 3, 1, 1, ALG_L)
    else:
        R(im, 15, py - 1, 6, 3, ALG_D)           # 背甲深色
        R(im, 9, py - ry + 2, 2, 1, ALG_GLOW)
        R(im, 21, py - ry + 1, 2, 1, ALG_GLOW)
        R(im, 12, py + 1, 1, 3, shade(ALG_L, 0.9))
        R(im, 20, py + 1, 1, 3, shade(ALG_L, 0.9))
    # 孢子点
    R(im, 6, py + 1, 1, 1, ALG_L)
    R(im, 25, py - 1, 1, 1, ALG_L)
    R(im, 24, py + 3, 1, 1, ALG_L)
    return im


def alg_left(anim, i):
    im = new(32)
    rx, ry, py = ALG_POSE[anim][i]
    if rx > 10:
        rx = 8
    py += 0
    reach = [0, 0, 3, 1][i] if anim == "attack" else 0

    if reach:
        E(im, 17 - rx - reach, py + 1, 5, 3, ALG)
    E(im, 17, py, rx, ry, ALG)
    R(im, 17 - rx + 2, py + ry - 3, 2 * rx - 4, 2, ALG_D)
    E(im, 14, py - ry + 1, 4, 2, ALG_L)
    E(im, 21, py - ry + 2, 3, 2, shade(ALG_L, 1.12))
    E(im, 25, py + 1, 4, 3, ALG_D)          # 拖尾
    E(im, 28, py + 2, 2, 2, ALG)
    R(im, 12, py - 3, 3, 3, ALG_GLOW)
    R(im, 12, py, 3, 1, ALG_D)
    R(im, 15, py + 3, 4, 2, DARK)
    R(im, 9, py + ry - 2, 3, 4, ALG_D)
    R(im, 15, py + ry - 2, 3, 3, ALG_D)
    R(im, 21, py + ry - 2, 2, 3, ALG_D)
    return im


def alg_death(i):
    im = new(32)
    rx = [11, 12, 13, 13, 13, 13, 13][i]
    ry = [5, 4, 3, 2, 2, 2, 2][i]
    py = [22, 22, 22, 23, 23, 23, 23][i]
    f = [1.0, 0.9, 0.82, 0.74, 0.66, 0.58, 0.52][i]
    E(im, 16, py, rx, ry, shade(ALG, f))
    E(im, 15, py, max(3, rx - 4), max(1, ry), shade(ALG_D, f))
    if i <= 2:
        R(im, 12, 18 - i, 2, 2, shade(ALG_GLOW, f))
        R(im, 19, 18 - i, 2, 2, shade(ALG_GLOW, f))
    for k, (x, y) in enumerate([(6, 15), (24, 14), (9, 10), (22, 9), (15, 7)]):
        if i >= k:
            R(im, x, y + max(0, i - 2) * 2, 1, 1, shade(ALG_L, f))
    return im


def py0(i):
    return 20 - i * 2

# ---------------------------------------------------------------- 卖场巨植 48x48
def giant(dirname, anim, i):
    if dirname == "right":
        return giant("left", anim, i).transpose(Image.FLIP_LEFT_RIGHT)
    if anim == "death":
        return giant_death(i)
    if dirname == "left":
        return giant_side(anim, i)
    return giant_front(anim, i, back=(dirname == "up"))


GIA_TOP = 22

def crown(im, top, f=1.0, flat=0):
    """巨植冠层：整片叶簇 + 两侧垂叶"""
    lf, lfl, lfd = shade(LEAF, f), shade(LEAF_L, f), shade(LEAF, f * 0.72)
    t = top - flat
    E(im, 24, t - 4, 14, 7, lf)
    E(im, 13, t - 6, 7, 5, lf)
    E(im, 35, t - 6, 7, 5, lf)
    E(im, 24, t - 10, 8, 6, lfl)
    E(im, 18, t - 9, 5, 4, lf)
    E(im, 30, t - 9, 5, 4, lf)
    # 两侧垂叶
    R(im, 6, t - 3, 4, 9, lf)
    R(im, 6, t - 3, 1, 9, lfd)
    R(im, 38, t - 3, 4, 9, lf)
    R(im, 41, t - 3, 1, 9, lfd)
    # 叶脉
    R(im, 17, t - 8, 1, 5, lfd)
    R(im, 30, t - 7, 1, 4, lfd)
    R(im, 12, t - 5, 1, 3, lfd)
    R(im, 36, t - 4, 1, 3, lfd)


GIA_POSE = {
    "idle": [dict(bob=0), dict(bob=-1)],
    "walk": [dict(bob=0, rd=0), dict(bob=-1, rd=-2), dict(bob=-1, rd=0), dict(bob=0, rd=2)],
    "attack": [dict(bob=2), dict(bob=1, whip=2), dict(bob=0, whip=6), dict(bob=1, whip=3)],
}


def giant_front(anim, i, back=False):
    im = new(48)
    p = GIA_POSE[anim][i]
    bob, rd, whip = p.get("bob", 0), p.get("rd", 0), p.get("whip")
    top = 22 + bob

    # 根系
    E(im, 14 + rd, 41, 5, 3, BARK_D)
    E(im, 34 + rd, 41, 5, 3, BARK_D)
    R(im, 14 + rd, 40, 21, 3, BARK_D)
    # 主干
    R(im, 20, top, 9, 42 - top, BARK)
    R(im, 20, top, 3, 42 - top, BARK_D)
    R(im, 26, top + 4, 2, 8, BARK_D)
    R(im, 23, top + 8, 3, 1, BARK_D)
    # 藤蔓
    if whip is None:
        R(im, 18, top + 2, 1, 7, LEAF)
        R(im, 17, top + 8, 3, 1, LEAF_L)
        R(im, 30, top + 2, 1, 6, LEAF)
        R(im, 28, top + 7, 3, 1, LEAF_L)
    else:
        ln = 8 + whip * 4
        R(im, 24, top + 2, 3, ln, LEAF)
        R(im, 24, top + 2, 1, ln, shade(LEAF, 0.75))
        R(im, 22, top + 1 + ln, 7, 3, LEAF_L)
        if whip >= 6:
            R(im, 23, top + 4 + ln, 1, 2, BARK_D)
            R(im, 26, top + 4 + ln, 1, 2, BARK_D)
    # 冠层
    crown(im, top, flat=0)
    # 荚果
    R(im, 14, top + 2, 1, 3, shade(LEAF, 0.7))
    E(im, 15, top + 6, 3, 4, shade(POD, 0.85))
    R(im, 14, top + 5, 1, 1, GLOW)
    R(im, 15, top + 5, 1, 4, BARK_D)
    R(im, 32, top + 2, 1, 3, shade(LEAF, 0.7))
    E(im, 33, top + 6, 3, 4, shade(POD, 0.85))
    R(im, 32, top + 5, 1, 1, GLOW)
    R(im, 33, top + 5, 1, 4, BARK_D)
    return im


def giant_side(anim, i):
    im = new(48)
    p = GIA_POSE[anim][i]
    bob, whip = p.get("bob", 0), p.get("whip")
    top = 22 + bob

    E(im, 17, 41, 6, 3, BARK_D)
    E(im, 31, 41, 5, 3, BARK_D)
    R(im, 17, 40, 18, 3, BARK_D)
    R(im, 22, top, 8, 42 - top, BARK)
    R(im, 22, top, 3, 42 - top, BARK_D)
    R(im, 28, top + 5, 1, 8, BARK_D)
    if whip is None:
        R(im, 21, top + 2, 1, 8, LEAF)
        R(im, 20, top + 8, 3, 1, LEAF_L)
    else:
        ln = 8 + whip * 4
        R(im, 20 - ln, top + 3, ln, 3, LEAF)
        R(im, 20 - ln, top + 5, ln, 1, shade(LEAF, 0.75))
        R(im, 17 - ln, top + 2, 4, 5, LEAF_L)
        if whip >= 6:
            R(im, 16 - ln, top + 1, 1, 2, BARK_D)
            R(im, 16 - ln, top + 5, 1, 2, BARK_D)
    crown(im, top, flat=0)
    R(im, 18, top + 2, 1, 3, shade(LEAF, 0.7))
    E(im, 18, top + 6, 3, 4, shade(POD, 0.85))
    R(im, 17, top + 5, 1, 1, GLOW)
    R(im, 18, top + 5, 1, 4, BARK_D)
    R(im, 31, top + 2, 1, 3, shade(LEAF, 0.7))
    E(im, 32, top + 6, 3, 4, shade(POD, 0.85))
    R(im, 31, top + 5, 1, 1, GLOW)
    R(im, 32, top + 5, 1, 4, BARK_D)
    return im


def giant_death(i):
    im = new(48)
    if i <= 3:
        bob = [0, 4, 9, 14][i]
        top = GIA_TOP + bob
        f = 1 - i * 0.1
        E(im, 14, 41, 5, 3, shade(BARK_D, f))
        E(im, 34, 41, 5, 3, shade(BARK_D, f))
        R(im, 14, 40, 21, 3, shade(BARK_D, f))
        R(im, 20, top, 9, 42 - top, shade(BARK, f))
        R(im, 20, top, 3, 42 - top, shade(BARK_D, f))
        crown(im, top, f, flat=i * 3)
        E(im, 15, top + 5, 3, 4, shade(POD, f))
        return im

    f = [0.9, 0.8, 0.7][i - 4]
    E(im, 14, 41, 5, 3, shade(BARK_D, f))
    E(im, 34, 41, 5, 3, shade(BARK_D, f))
    R(im, 14, 40, 21, 3, shade(BARK_D, f))
    R(im, 18, 36, 13, 7, shade(BARK, f))
    R(im, 18, 36, 4, 7, shade(BARK_D, f))
    R(im, 24, 35, 2, 4, shade(BARK_D, f))
    if i >= 5:
        R(im, 19, 34, 3, 2, shade(BARK_D, f))
    for k, (x, y) in enumerate([(7, 40), (37, 39), (11, 36), (41, 34), (5, 35)]):
        if i - 4 >= k % 3:
            R(im, x, y, 4, 1, shade(LEAF, f))
            R(im, x + 1, y - 1, 1, 1, shade(LEAF_L, f))
    return im


# ---------------------------------------------------------------- 打包
def build_frames(draw_fn, cell):
    out = {}
    for d in DIRS:
        for anim, n in ANIMS:
            out[(d, anim)] = [draw_fn(d, anim, i) for i in range(n)]
    return out


def pack(name, draw_fn, cell, pivot, cn_name, role):
    frames = build_frames(draw_fn, cell)
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)

    cols = sum(n for _, n in ANIMS)
    atlas = Image.new("RGBA", (cols * cell, len(DIRS) * cell), (0, 0, 0, 0))
    meta = {"image": name + ".png", "cellSize": [cell, cell], "pivotPx": list(pivot),
            "pivotOrigin": "top-left", "frames": {}, "animations": {},
            "meta": {"name": cn_name, "role": role, "cell": cell,
                     "atlasColumns": cols, "atlasRows": len(DIRS)}}

    for r, dr in enumerate(DIRS):
        x = 0
        for anim, n in ANIMS:
            keys = []
            for i, im in enumerate(frames[(dr, anim)]):
                key = "%s_%s_%02d" % (dr, anim, i)
                atlas.paste(im, (x * cell, r * cell), im)
                meta["frames"][key] = {"x": x * cell, "y": r * cell, "w": cell,
                                       "h": cell, "durationMs": DUR[anim]}
                keys.append(key)
                fdir = os.path.join(d, "逐帧", dr, anim)
                os.makedirs(fdir, exist_ok=True)
                im.save(os.path.join(fdir, key + ".png"))
                x += 1
            entry = {"frames": keys, "loop": anim in ("idle", "walk")}
            if anim == "attack":
                entry["impactFrame"] = 2
            if anim == "death":
                entry["holdLastFrame"] = True
            meta["animations"]["%s_%s" % (dr, anim)] = entry

    atlas.save(os.path.join(d, name + ".png"))
    with open(os.path.join(d, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    make_sheet(frames, cell, os.path.join(d, "动作表预览.png"), 3 if cell == 32 else 2)
    make_keyposes(frames, cell, os.path.join(d, "关键姿势.png"), 4 if cell == 32 else 3)
    make_gif(frames, cell, os.path.join(d, "动作预览.gif"))

    zpath = os.path.join(OUT, name + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for fdir, _, files in os.walk(d):
            for fn in files:
                fp = os.path.join(fdir, fn)
                z.write(fp, os.path.relpath(fp, d))
    return frames


# ---------------------------------------------------------------- 预览图
def load_font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except Exception:
        return ImageFont.load_default()


def make_sheet(frames, cell, path, scale):
    label_w, header_h, pad = 78, 36, 8
    cw = cell * scale
    cols = sum(n for _, n in ANIMS)
    W = label_w + cols * cw + pad * 2
    H = header_h + len(DIRS) * (cw + pad) + pad
    im = Image.new("RGB", (W, H), (240, 241, 236))
    dr = ImageDraw.Draw(im)
    f18 = load_font(19)
    f16 = load_font(17)

    x = label_w + pad
    for anim, n in ANIMS:
        cn = {"idle": "待机", "walk": "行走", "attack": "普通攻击", "death": "死亡倒地"}[anim]
        dr.text((x + n * cw // 2, 10), cn, font=f18, fill=(40, 46, 40), anchor="mt")
        x += n * cw

    labels = {"down": "朝下", "left": "朝左", "right": "朝右", "up": "朝上"}
    for r, d in enumerate(DIRS):
        y = header_h + r * (cw + pad)
        dr.text((8, y + cw // 2), labels[d], font=f16, fill=(60, 68, 60), anchor="lm")
        x = label_w + pad
        for anim, n in ANIMS:
            for i in range(n):
                dr.rectangle([x, y, x + cw - 1, y + cw - 1], fill=(232, 234, 226))
                s = frames[(d, anim)][i].resize((cw, cw), Image.NEAREST)
                im.paste(s, (x, y), s)
                x += cw
    im.save(path)


def make_keyposes(frames, cell, path, scale):
    picks = [("idle", 0, "待机"), ("walk", 1, "行走"), ("attack", 2, "攻击命中"), ("death", 6, "倒地")]
    cw = cell * scale
    label_w, header_h = 78, 36
    W = label_w + len(picks) * cw + 16
    H = header_h + len(DIRS) * cw + 16
    im = Image.new("RGB", (W, H), (240, 241, 236))
    dr = ImageDraw.Draw(im)
    f18 = load_font(19)
    f16 = load_font(17)
    for c, (_, _, cn) in enumerate(picks):
        dr.text((label_w + c * cw + cw // 2, 10), cn, font=f18, fill=(40, 46, 40), anchor="mt")
    labels = {"down": "朝下", "left": "朝左", "right": "朝右", "up": "朝上"}
    for r, d in enumerate(DIRS):
        y = header_h + r * cw
        dr.text((8, y + cw // 2), labels[d], font=f16, fill=(60, 68, 60), anchor="lm")
        for c, (anim, idx, _) in enumerate(picks):
            x = label_w + c * cw
            dr.rectangle([x, y, x + cw - 1, y + cw - 1], fill=(232, 234, 226))
            s = frames[(d, anim)][idx].resize((cw, cw), Image.NEAREST)
            im.paste(s, (x, y), s)
    im.save(path)


def make_gif(frames, cell, path):
    panel = 350
    panel_h = 330
    W, H = panel * 2, panel_h * 2
    order = ["down", "left", "right", "up"]
    seq = [("idle", 0), ("idle", 1), ("walk", 0), ("walk", 1), ("walk", 2),
           ("walk", 3), ("attack", 0), ("attack", 1), ("attack", 2), ("attack", 3),
           ("idle", 0), ("idle", 1)]
    gif_frames = []
    f20 = load_font(20)
    z = 6 if cell == 48 else 8
    for t in seq:
        im = Image.new("RGB", (W, H), (230, 233, 226))
        dr = ImageDraw.Draw(im)
        for k, d in enumerate(order):
            px = (k % 2) * panel
            py = (k // 2) * panel_h
            dr.rectangle([px + 6, py + 6, px + panel - 7, py + panel_h - 7],
                         outline=(196, 200, 190), width=2)
            cn = {"down": "朝下", "left": "朝左", "right": "朝右", "up": "朝上"}[d]
            dr.text((px + 18, py + 16), cn, font=f20, fill=(45, 52, 45))
            s = frames[(d, t[0])][t[1]].resize((cell * z, cell * z), Image.NEAREST)
            im.paste(s, (px + panel // 2 - cell * z // 2, py + panel_h - 20 - cell * z), s)
        gif_frames.append(im)
    gif_frames[0].save(path, save_all=True, append_images=gif_frames[1:],
                       duration=120, loop=0, optimize=True)


# ---------------------------------------------------------------- 在线预览页
def make_viewer(pack_names):
    packs = []
    for name in pack_names:
        with open(os.path.join(OUT, name, name + ".json"), encoding="utf-8") as f:
            m = json.load(f)
        packs.append({"cn": m["meta"]["name"], "cell": m["cellSize"][0],
                      "pivot": m["pivotPx"], "img": name + "/" + name + ".png",
                      "frames": m["frames"], "anims": m["animations"]})

    html = """<!DOCTYPE html>
<html lang="zh-CN">
<meta charset="utf-8">
<title>首关敌人动作预览</title>
<style>
  :root { --bg:#1b2119; --panel:#242b22; --line:#3a4436; --text:#e6ead9; --dim:#9aa48c; --tone:#8fd0b0; }
  body { margin:0; background:var(--bg); color:var(--text); font:15px/1.6 "Microsoft YaHei", sans-serif; }
  header { padding:26px 34px 10px; }
  h1 { font-size:26px; margin:0 0 6px; letter-spacing:1px; }
  .sub { color:var(--dim); font-size:13px; }
  .bar { position:sticky; top:0; z-index:8; background:rgba(27,33,25,.94); border-bottom:1px solid var(--line);
         padding:12px 34px; display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
  .bar span { color:var(--dim); font-size:13px; margin-right:4px; }
  button { background:#2e362b; color:var(--text); border:1px solid var(--line); border-radius:6px;
           padding:7px 15px; font-size:14px; cursor:pointer; font-family:inherit; }
  button:hover { border-color:var(--tone); }
  button.on { background:#39503f; border-color:var(--tone); color:#dff4e6; }
  .grid { display:grid; grid-template-columns:repeat(3, 1fr); gap:18px; padding:20px 34px 40px; }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px 16px 16px; }
  .card h2 { font-size:17px; margin:0 0 2px; font-weight:600; }
  .role { color:var(--dim); font-size:12px; margin-bottom:10px; }
  .panelbox { display:grid; grid-template-columns:repeat(2, 1fr); gap:8px; }
  .panel { background:#1e241c; border:1px solid #2c352a; border-radius:6px; padding:6px 6px 4px; position:relative; }
  .panel b { position:absolute; left:8px; top:6px; font-size:11px; color:var(--dim); font-weight:400; }
  canvas { display:block; margin:14px auto 0; image-rendering:pixelated; width:144px; height:144px; }
  .key { text-align:center; font-size:11px; color:#7f8a74; height:14px; }
  footer { padding:6px 34px 46px; color:var(--dim); font-size:12px; max-width:1000px; }
  code { background:#2a3327; padding:1px 5px; border-radius:3px; color:#c9e3cf; }
</style>
<header>
  <h1>首关敌人动作预览</h1>
  <div class="sub">直接读取 <code>图集 PNG + JSON</code>：cell 32px（巨植 48px）、pivot、每帧 durationMs 与 loop 规则全部来自存档文件，不做二次处理。</div>
</header>
<div class="bar">
  <span>播放</span>
  <button data-mode="idle" class="on">待机</button>
  <button data-mode="walk">行走</button>
  <button data-mode="attack">普通攻击</button>
  <button data-mode="death">死亡倒地</button>
  <button data-mode="cycle">全套循环</button>
</div>
<div class="grid" id="grid"></div>
<footer>
  存储：每个包 = 一张横排图集 PNG（行=朝下/朝左/朝右/朝上，列=待机2·行走4·攻击4·死亡7）+ 同名 JSON（frames 记录 x/y/w/h/durationMs，animations 记录帧序列、loop、impactFrame、holdLastFrame）+ 逐帧 PNG。<br>
  图集坐标原点为左上，角色脚底落在 pivot（32px 网格为 16,24；巨植为 24,42），因此换任何贴图都不用重算锚点。
</footer>
<script>
const PACKS = __DATA__;
const DIRS = [["down","朝下"],["left","朝左"],["right","朝右"],["up","朝上"]];
const SEQ = ["idle","walk","attack","death"];
const META = {idle:"待机", walk:"行走", attack:"普通攻击", death:"死亡倒地"};
let mode = "cycle";

PACKS.forEach(p => { p.imgRef = new Image(); p.imgRef.src = p.img; });

const cells = [];
const grid = document.getElementById("grid");

PACKS.forEach(p => {
  const card = document.createElement("div");
  card.className = "card";
  card.innerHTML = "<h2>" + p.cn + "</h2><div class=\\"role\\">" + p.cell + "×" + p.cell + " 网格 · pivot " + p.pivot.join(",") + "</div>";
  const box = document.createElement("div");
  box.className = "panelbox";
  DIRS.forEach(([d, cn]) => {
    const panel = document.createElement("div");
    panel.className = "panel";
    panel.innerHTML = "<b>" + cn + "</b>";
    const cv = document.createElement("canvas");
    cv.width = cv.height = 144;
    const key = document.createElement("div");
    key.className = "key";
    panel.appendChild(cv);
    panel.appendChild(key);
    box.appendChild(panel);
    cells.push({pack:p, dir:d, canvas:cv, ctx:cv.getContext("2d"), key, anim:"idle", i:0, acc:0, hold:0});
  });
  card.appendChild(box);
  grid.appendChild(card);
});

function animOf(c, a) {
  return c.pack.anims[c.dir + "_" + a];
}

function reset(a) {
  cells.forEach(c => {
    c.anim = (a === "cycle") ? "idle" : a;
    c.i = 0; c.acc = 0; c.hold = 0;
  });
}

document.querySelectorAll("button").forEach(b => {
  b.onclick = () => {
    document.querySelectorAll("button").forEach(x => x.classList.remove("on"));
    b.classList.add("on");
    mode = b.dataset.mode;
    reset(mode);
  };
});

function draw(c) {
  const p = c.pack, cell = p.cell;
  const sc = Math.floor(144 / cell);
  const ctx = c.ctx, size = cell * sc;
  const ox = (144 - size) / 2, oy = (144 - size) / 2;
  ctx.clearRect(0, 0, 144, 144);
  for (let y = 0; y < 144; y += 12)
    for (let x = 0; x < 144; x += 12) {
      ctx.fillStyle = ((x / 12 + y / 12) % 2) ? "#20271e" : "#232a20";
      ctx.fillRect(x, y, 12, 12);
    }
  const a = animOf(c, c.anim);
  if (!a) return;
  const f = p.frames[a.frames[c.i]];
  if (!f) return;
  if (p.imgRef.complete) {
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(p.imgRef, f.x, f.y, cell, cell, ox, oy, size, size);
  }
  ctx.fillStyle = "#8fd0b0";
  ctx.fillRect(ox + p.pivot[0] * sc - 2, oy + p.pivot[1] * sc, 5, 1);
  ctx.fillRect(ox + p.pivot[0] * sc, oy + p.pivot[1] * sc - 2, 1, 5);
  c.key.textContent = META[c.anim] + " " + (c.i + 1) + "/" + a.frames.length + "　" + f.durationMs + "ms";
}

let last = performance.now();
function tick(now) {
  const dt = Math.min(120, now - last); last = now;
  cells.forEach(c => {
    const a = animOf(c, c.anim);
    if (!a) { c.anim = "idle"; c.i = 0; return; }
    c.acc += dt;
    while (c.acc >= a.frames[c.i].durationMs || c.acc >= 1000) {
      const d = c.acc >= 1000 ? 1000 : a.frames[c.i].durationMs;
      c.acc -= d;
      if (c.i + 1 < a.frames.length) c.i++;
      else if (a.loop) c.i = 0;
      else if (mode === "cycle") {
        const nx = SEQ[(SEQ.indexOf(c.anim) + 1) % SEQ.length];
        c.anim = nx; c.i = 0;
        break;
      } else if (a.holdLastFrame) { c.acc = 0; break; }
      else { c.i = 0; c.acc = 0; break; }
    }
    draw(c);
  });
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
</script>
</html>
"""
    html = html.replace("__DATA__", json.dumps(packs, ensure_ascii=False))
    path = os.path.join(OUT, "敌人动作预览.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


# ---------------------------------------------------------------- 总览
def overview(packs):
    bg = (232, 235, 228)
    W, H = 1460, 640
    im = Image.new("RGB", (W, H), bg)
    dr = ImageDraw.Draw(im)
    f26 = load_font(26)
    f20 = load_font(20)
    dr.text((40, 24), "首关敌人精灵总览　6 倍放大　（32px 网格 / 巨植 48px，与主角同一存储格式）",
            font=f26, fill=(38, 45, 38))
    x = 40
    for frames, cell, cn, role in packs:
        top = 100 + (48 - cell) * 6
        s = frames[("down", "idle")][0].resize((cell * 6, cell * 6), Image.NEAREST)
        im.paste(s, (x, top), s)
        dr.text((x, 100 + 300), cn, font=f26, fill=(38, 45, 38))
        dr.text((x, 100 + 340), role, font=f20, fill=(84, 94, 84))
        x += cell * 6 + 70
    player = Image.open(os.path.join(ROOT, "游戏图片", "角色动作", "实验样本001",
                                     "逐帧", "down", "idle", "down_idle_00.png")).convert("RGBA")
    s = player.resize((32 * 6, 32 * 6), Image.NEAREST)
    im.paste(s, (x, 100), s)
    dr.text((x, 400), "主角 001", font=f26, fill=(38, 45, 38))
    dr.text((x, 440), "对照基准", font=f20, fill=(84, 94, 84))
    im.save(os.path.join(OUT, "敌人精灵总览.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    p1 = pack("变异人-巡逻者", mutant, 32, (16, 24), "变异人（巡逻者）",
              "首关商场卖场巡逻兵，正面路线威胁，可击退绕过")
    p2 = pack("藻类兽-扑击者", algae, 32, (16, 24), "藻类兽（扑击者）",
              "地铁藻类站台的扑击小怪，撤离高潮的追击单位")
    p3 = pack("卖场巨植-路障", giant, 48, (24, 42), "卖场巨植（路障）",
              "商场地标级巨型植物，封堵直路，需破坏或绕行")
    overview([(p1, 32, "变异人（巡逻者）", "卖场正面巡逻"),
              (p2, 32, "藻类兽（扑击者）", "地铁扑击"),
              (p3, 48, "卖场巨植（路障）", "封堵直路")])
    make_viewer(["变异人-巡逻者", "藻类兽-扑击者", "卖场巨植-路障"])
    print("done")


if __name__ == "__main__":
    main()
