# -*- coding: utf-8 -*-
"""首关平面图 + 线索位置图（基于场景背景图缩略 + 标记）"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "游戏图片", "场景背景")
OUT = os.path.join(ROOT, "首关关卡")
FONTB = "C:/Windows/Fonts/msyhbd.ttc"
FONTR = "C:/Windows/Fonts/msyh.ttc"
BG = (16, 22, 17)
CARD = (26, 34, 28)

TW, TH = 500, 281
GAP = 56
PAD = 60
CH = TH + 54

# (name, row, col, 标题, 副标题, 标记)  标记= (kind, code, label, x%, y%)
MARKS = {
    "01-实验舱苏醒": ("① 01 实验舱苏醒", "起始 · 教学 · 交互", [
        ("S", "", "出生", 56, 84), ("M", "M1", "治疗舱唤醒", 52, 50)]),
    "02-实验室安全教学": ("② 02 实验室安全教学", "教学 · 开门", [
        ("S", "", "入口", 14, 62), ("I", "", "钢管", 28, 59),
        ("E", "E2", "教学巡逻者", 49, 63), ("M", "M2", "双开安全门", 80, 32)]),
    "03B-医院出口街道中景": ("③ 03B 医院出口街道", "地面 · 视野建立", [
        ("S", "", "安全点", 33, 69), ("I", "", "救护车旁急救包", 30, 73)]),
    "03C-废街与商场入口": ("④ 03C 废街与商场入口", "巨植封路", [
        ("S", "", "入口", 30, 55), ("E", "E1", "卖场巨植", 51, 52)]),
    "04-商场补给与员工通道": ("⑤ 04 商场补给", "补给 · 线索1", [
        ("S", "", "入口", 50, 84), ("I", "", "瓶装水", 43, 66),
        ("I", "", "罐头", 59, 66), ("C", "C1", "货架背面回钩箭头", 69, 42),
        ("E", "E2", "变异人", 81, 59), ("E", "E2", "变异人", 28, 59),
        ("M", "M3", "员工通道门", 74, 16)]),
    "05-商场机房恢复供电": ("⑥ 05 机房恢复供电", "机关1 · 线索2", [
        ("S", "", "入口", 10, 62), ("C", "C2", "线路图", 62, 46),
        ("M", "M4", "配电柜", 47, 45), ("M", "M5", "机房后门", 62, 85)]),
    "06-地铁检修门与第三声": ("⑦ 06 地铁检修门", "机关2 · 线索3", [
        ("S", "", "入口", 76, 45), ("C", "C3", "门内刻字·第三声", 75, 36),
        ("M", "M6", "闸机", 69, 66)]),
    "07-藻类站台撤离": ("⑧ 07 藻类站台撤离", "追逐高潮", [
        ("S", "", "入口", 11, 55), ("E", "E3", "藻类兽", 49, 52),
        ("E", "E3", "藻类兽", 76, 52), ("M", "M8", "检票闸", 88, 37),
        ("I", "", "物资箱·档案", 27, 60)]),
    "08A-安全区空椅": ("⑨ 08A 安全区空椅", "结算", [
        ("S", "", "入口", 50, 72), ("C", "C4", "终端记录", 51, 55),
        ("M", "M9", "空椅", 51, 45)]),
}

POS = {
    "01-实验舱苏醒": (0, 0), "02-实验室安全教学": (0, 1), "03B-医院出口街道中景": (0, 2),
    "03C-废街与商场入口": (1, 2), "04-商场补给与员工通道": (1, 1), "05-商场机房恢复供电": (1, 0),
    "06-地铁检修门与第三声": (2, 0), "07-藻类站台撤离": (2, 1), "08A-安全区空椅": (2, 2),
}

LINKS = [  # (from, to, 方向, 说明)
    ("01-实验舱苏醒", "02-实验室安全教学", "h", "走廊门"),
    ("02-实验室安全教学", "03B-医院出口街道中景", "h", "安全门"),
    ("03B-医院出口街道中景", "03C-废街与商场入口", "v", "街尾"),
    ("03C-废街与商场入口", "04-商场补给与员工通道", "h", "玻璃门"),
    ("04-商场补给与员工通道", "05-商场机房恢复供电", "h", "通道"),
    ("05-商场机房恢复供电", "06-地铁检修门与第三声", "v", "后门"),
    ("06-地铁检修门与第三声", "07-藻类站台撤离", "h", "闸机"),
    ("07-藻类站台撤离", "08A-安全区空椅", "h", "检票"),
]

COLORS = {"S": (240, 170, 60), "C": (250, 210, 90), "I": (90, 200, 220),
          "E": (220, 80, 70), "M": (170, 130, 230), "X": (90, 175, 250)}
NAMES = {"S": "S 出生/存档", "C": "C 线索", "I": "I 物资", "E": "E 威胁",
         "M": "M 机关", "X": "X 出口"}


def cell_xy(r, c):
    return PAD + c * (TW + GAP), 116 + r * (CH + GAP)


def draw_marker(d, x, y, kind, code, label, scale=1.0, right_limit=None):
    col = COLORS[kind]
    r = int(11 * scale)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(20, 16, 10), width=2)
    f = ImageFont.truetype(FONTB, int(14 * scale))
    d.text((x, y), kind, font=f, fill=(24, 18, 10), anchor="mm")
    if label:
        f2 = ImageFont.truetype(FONTR, int(15 * scale))
        w = d.textlength(label, font=f2)
        lim = right_limit if right_limit is not None else x + 400
        if x + r + 5 + w > lim:
            tx, anchor = x - r - 5, "rm"
        else:
            tx, anchor = x + r + 5, "lm"
        d.text((tx, y + 1), label, font=f2, fill=(245, 245, 232),
               anchor=anchor, stroke_width=3, stroke_fill=(18, 22, 18))


def chip(d, x, y, text, size=13, anchor="mm", fg=(150, 218, 176)):
    f = ImageFont.truetype(FONTR, size)
    w = d.textlength(text, font=f)
    h = size + 8
    if anchor == "mm":
        box = [x - w / 2 - 5, y - h / 2, x + w / 2 + 5, y + h / 2]
    elif anchor == "lm":
        box = [x, y - h / 2, x + w + 10, y + h / 2]
    else:
        box = [x - w - 10, y - h / 2, x, y + h / 2]
    d.rounded_rectangle(box, radius=4, fill=(22, 34, 26), outline=(64, 96, 72))
    d.text((x, y), text, font=f, fill=fg, anchor=anchor)


def draw_link(d, a, b, direction, label):
    ax, ay = cell_xy(*a)
    bx, by = cell_xy(*b)
    if direction == "h":
        y = ay + TH / 2
        if bx > ax:
            x1, x2 = ax + TW + 6, ax + TW + GAP - 14
            tip = 1
        else:
            x1, x2 = ax - 6, ax - GAP + 14
            tip = -1
        d.line([x1, y, x2, y], fill=(120, 200, 150), width=4)
        d.polygon([(x2, y), (x2 - 12 * tip, y - 8), (x2 - 12 * tip, y + 8)],
                  fill=(120, 200, 150))
        chip(d, (x1 + x2) / 2, y - 26, label)
    else:
        x = ax + TW / 2
        y1 = ay + TH + 12
        y2 = by - 16
        d.line([x, y1, x, y2], fill=(120, 200, 150), width=4)
        d.polygon([(x, y2), (x - 8, y2 - 12), (x + 8, y2 - 12)], fill=(120, 200, 150))
        chip(d, x + 12, (y1 + y2) / 2, label, anchor="lm")


def build_map(clue_mode=False):
    cols, rows = 3, 3
    top = 108
    bot_h = 150 if not clue_mode else 262
    W = PAD * 2 + cols * TW + (cols - 1) * GAP
    H = top + rows * CH + (rows - 1) * GAP + bot_h
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    d.text((PAD, 30), "首关平面图 · 补给回收" if not clue_mode else "首关线索位置图",
           font=ImageFont.truetype(FONTB, 38), fill=(230, 240, 220))
    sub = ("实验室苏醒 → 安全教学 → 街道 → 商场补给 → 机房供电 → 地铁撤离 → 安全区结算"
           if not clue_mode else
           "C1 指引绕行，C2 记录供电顺序，C3 提示闸机时机，C4 回看撤离记录")
    d.text((PAD, 76), sub, font=ImageFont.truetype(FONTR, 19), fill=(150, 168, 145))

    for a, b, dr, lb in LINKS:
        draw_link(d, POS[a], POS[b], dr, lb)

    for name, (r, c) in POS.items():
        x, y = cell_xy(r, c)
        title, sub_t, marks = MARKS[name]
        src = Image.open(os.path.join(SRC, name + ".png")).convert("RGB").resize((TW, TH), Image.LANCZOS)
        if clue_mode:
            src = Image.blend(src, Image.new("RGB", (TW, TH), (10, 14, 12)), 0.62)
        im.paste(src, (x, y))
        d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(96, 116, 98), width=2)

        for kind, code, label, mx, my in marks:
            if clue_mode and kind != "C":
                continue
            px, py = x + int(mx * TW / 100), y + int(my * TH / 100)
            if clue_mode:
                rr = 20
                d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(250, 210, 90),
                          outline=(40, 30, 10), width=3)
                d.text((px, py), code, font=ImageFont.truetype(FONTB, 20), fill=(30, 22, 8), anchor="mm")
            else:
                draw_marker(d, px, py, kind, code, label, right_limit=x + TW - 8)

        d.text((x, y + TH + 8), title, font=ImageFont.truetype(FONTB, 22), fill=(226, 236, 214))
        d.text((x, y + TH + 34), sub_t, font=ImageFont.truetype(FONTR, 16), fill=(138, 158, 136))

    ly = top + rows * CH + (rows - 1) * GAP + 18
    if not clue_mode:
        d.text((PAD, ly), "图例", font=ImageFont.truetype(FONTB, 19), fill=(200, 214, 196))
        x = PAD + 76
        for k in ["S", "C", "I", "E", "M"]:
            draw_marker(d, x, ly + 10, k, "", NAMES[k].split(" ")[1], scale=0.8, right_limit=x + 150)
            x += 208
        d.text((PAD, ly + 44),
               "碰撞网格：每张场景图 32px 一格，逐格占用见 场景碰撞/ *_collision.json；本图缩略图未叠加碰撞层。",
               font=ImageFont.truetype(FONTR, 16), fill=(122, 140, 122))
        d.text((PAD, ly + 70),
               "威胁分布：E1 卖场巨植（可绕行）· E2 变异人（实验室与商场）· E3 藻类兽（站台追击）",
               font=ImageFont.truetype(FONTR, 16), fill=(122, 140, 122))
        d.text((PAD, ly + 96),
               "每次进入新区域、拾取道具、读档案、通电、重构和结算都会保存进度。",
               font=ImageFont.truetype(FONTR, 16), fill=(122, 140, 122))
    else:
        d.text((PAD, ly), "线索与解法", font=ImageFont.truetype(FONTB, 19), fill=(220, 228, 206))
        rows_txt = [
            ("C1", "04 商场 · 货架背面回钩箭头", "箭头指向员工通道：转入后侧绕开变异人正面巡逻；正面路线也可用击退硬过"),
            ("C2", "05 机房 · 被划掉的错误支路", "依次隔离旧支路、接通主供电、合上检修门；误拨后等待保护复位"),
            ("C3", "06 地铁 · 门内侧刻字「听见第三声，再走」", "听到第三声或看到三灯同时亮时，在闸机旁按 E"),
            ("C4", "08A 安全区 · 终端记录", "在空椅旁按 E，回看重构次数及配电柜操作记录，进入首次撤离结算"),
        ]
        yy = ly + 30
        for code, where, how in rows_txt:
            d.rounded_rectangle([PAD, yy + 2, PAD + 40, yy + 28], radius=5,
                                fill=(250, 210, 90), outline=(40, 30, 10), width=2)
            d.text((PAD + 20, yy + 15), code, font=ImageFont.truetype(FONTB, 15),
                   fill=(30, 22, 8), anchor="mm")
            d.text((PAD + 52, yy + 2), where, font=ImageFont.truetype(FONTB, 17), fill=(238, 232, 208))
            d.text((PAD + 52, yy + 24), "→ " + how, font=ImageFont.truetype(FONTR, 16), fill=(150, 166, 148))
            yy += 40
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    build_map(False).save(os.path.join(OUT, "首关平面图.png"))
    build_map(True).save(os.path.join(OUT, "首关线索位置图.png"))
    print("ok")


if __name__ == "__main__":
    main()
