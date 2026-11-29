# -*- coding: utf-8 -*-
"""
首关场景碰撞层生成器
底稿 = 按配色自动分割"地面"，再用人工矩形表修墙、修家具、补光斑。
输出：碰撞遮罩 PNG（红=不可走，透明=可走）+ collision.json（格点占用、出生点、出入口）
"""

import os
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "游戏图片", "场景背景")
OUT = os.path.join(ROOT, "首关关卡", "场景碰撞")
FONT = "C:/Windows/Fonts/msyh.ttc"
CELL = 32

# ---------------------------------------------------------------- 场景数据
# 坐标一律用百分比 (0-100)，渲染时换算；exits 的 rect 为可通行的门洞范围
SCENES = {
    "01-实验舱苏醒": dict(
        base="rect",
        floor=[[10, 7, 91, 93]],
        walk=[],
        block=[[5, 7, 20, 42], [20, 7, 41, 22], [43, 25, 60, 77], [57, 29, 63, 73],
               [29, 38, 40, 50], [65, 7, 76, 17], [82, 25, 96, 43], [77, 80, 93, 93],
               [10, 93, 93, 100], [10, 7, 91, 10]],
        spawn=[56, 84],
        exits=[dict(rect=[11, 82, 19, 93], to="02-实验室安全教学", label="走廊门")],
        note="出生关卡；治疗舱、器械台、洗手台为实体障碍",
    ),
    "02-实验室安全教学": dict(
        base="rect",
        floor=[[10, 26, 93, 80]],
        walk=[],
        block=[[26, 29, 50, 46], [54, 25, 69, 47], [89, 26, 99, 42], [3, 36, 13, 72],
               [10, 15, 93, 26], [10, 80, 93, 96]],
        spawn=[15, 62],
        exits=[dict(rect=[12, 54, 17, 68], to="01-实验舱苏醒", label="实验舱门"),
               dict(rect=[72, 17, 88, 46], to="03B-医院出口街道中景", label="双开安全门")],
        note="教学关；长椅与置物柜为实体障碍，右侧安全门通往地面",
    ),
    "03B-医院出口街道中景": dict(
        base="rect",
        floor=[[39, 38, 100, 64], [24, 57, 40, 79], [36, 49, 45, 69]],
        walk=[],
        block=[[27, 53, 36, 66], [28, 68, 32, 75], [24, 57, 26, 65], [37, 48, 39, 59]],
        spawn=[33, 69],
        exits=[dict(rect=[24, 64, 27, 72], to="02-实验室安全教学", label="医院侧门"),
               dict(rect=[96, 46, 100, 62], to="03C-废街与商场入口", label="街道尽头")],
        note="户外；道路可走，救护车、建筑与绿化带阻挡",
    ),
    "03C-废街与商场入口": dict(
        base="rect",
        floor=[[26, 28, 100, 62]],
        walk=[[0, 44, 26, 62]],
        block=[[0, 0, 26, 44], [50, 4, 88, 30], [88, 4, 100, 30], [0, 62, 100, 100],
               [92, 28, 100, 44], [26, 28, 30, 40], [27, 28, 78, 39],
               [26, 39, 42, 47], [54, 40, 60, 48]],
        spawn=[30, 55],
        exits=[dict(rect=[80, 30, 90, 42], to="04-商场补给与员工通道", label="商场玻璃门"),
               dict(rect=[0, 46, 4, 60], to="03B-医院出口街道中景", label="街口")],
        note="商场外广场；底部巨植根系与雨棚不可走",
    ),
    "04-商场补给与员工通道": dict(
        base="rect",
        floor=[[9, 8, 92, 93]],
        walk=[],
        block=[[27, 11, 51, 27], [35, 31, 70, 50], [34, 53, 70, 72], [82, 5, 92, 16],
               [0, 22, 9, 58], [91, 28, 100, 62], [9, 0, 92, 8], [9, 8, 26, 34],
               [78, 8, 92, 26], [9, 88, 30, 97], [30, 80, 45, 97], [57, 86, 92, 97]],
        spawn=[50, 84],
        exits=[dict(rect=[45, 84, 57, 97], to="03C-废街与商场入口", label="卖场入口"),
               dict(rect=[69, 6, 78, 26], to="05-商场机房恢复供电", label="员工通道门")],
        note="两层货架为实体障碍；右上员工通道门通往机房",
    ),
    "05-商场机房恢复供电": dict(
        floor=[[8, 52, 92, 80]],
        walk=[[8, 52, 92, 80]],
        block=[[10, 16, 34, 50], [33, 20, 55, 50], [54, 24, 72, 48], [73, 12, 96, 50],
               [12, 78, 22, 92], [86, 78, 96, 92], [6, 4, 96, 10], [6, 10, 8, 92],
               [92, 10, 96, 92]],
        spawn=[10, 62],
        exits=[dict(rect=[56, 78, 68, 97], to="06-地铁检修门与第三声", label="机房后门"),
               dict(rect=[6, 56, 9, 68], to="04-商场补给与员工通道", label="员工通道")],
        note="配电柜、控制台、线路图与卷帘门均为实体；送电后卷帘门可开",
    ),
    "06-地铁检修门与第三声": dict(
        floor=[[8, 38, 96, 88]],
        walk=[[8, 38, 96, 88]],
        block=[[62, 4, 90, 38], [10, 12, 18, 32], [23, 14, 31, 38], [37, 54, 67, 79],
               [88, 14, 97, 42], [6, 8, 8, 90], [92, 40, 96, 90], [8, 79, 92, 94],
               [36, 50, 38, 80]],
        spawn=[75, 44],
        exits=[dict(rect=[67, 55, 72, 78], to="07-藻类站台撤离", label="闸机通道"),
               dict(rect=[62, 30, 90, 38], to="05-商场机房恢复供电", label="检修门内侧")],
        note="闸机三座为实体；检修门内侧刻有「听见第三声，再走」",
    ),
    "07-藻类站台撤离": dict(
        base="rect",
        floor=[[0, 30, 96, 77]],
        walk=[],
        block=[[0, 0, 100, 36], [12, 35, 15, 45], [39, 35, 42, 45],
               [34, 67, 39, 74], [39, 65, 46, 72], [46, 62, 51, 70], [51, 58, 59, 69],
               [58, 51, 63, 58], [64, 44, 69, 53], [68, 37, 77, 43],
               [72, 61, 76, 68], [76, 57, 85, 64], [85, 49, 92, 58], [92, 44, 96, 52],
               [0, 65, 25, 100], [0, 77, 100, 100]],
        spawn=[11, 55],
        exits=[dict(rect=[80, 30, 94, 44], to="08A-安全区空椅", label="检票闸机"),
               dict(rect=[0, 38, 3, 60], to="06-地铁检修门与第三声", label="站台西端")],
        note="广告牌、护栏、碎石与列车不可走；闸机口通往安全区",
    ),
    "08A-安全区空椅": dict(
        floor=[[8, 12, 92, 78]],
        walk=[[8, 12, 92, 78]],
        block=[[4, 30, 17, 48], [33, 2, 63, 31], [84, 26, 96, 68], [47, 38, 55, 51],
               [6, 4, 96, 14], [6, 14, 8, 80], [92, 14, 96, 80], [8, 76, 92, 80],
               [8, 12, 33, 31], [63, 12, 92, 31], [13, 65, 18, 72]],
        spawn=[50, 72],
        exits=[dict(rect=[37, 76, 63, 87], to="07-藻类站台撤离", label="返回站台")],
        note="安全区；空椅与终端屏是结算镜头的取景位",
    ),
}

GRID_NAMES = {}


# ---------------------------------------------------------------- 工具
def pct_to_px(box, size):
    w, h = size
    x0, y0, x1, y1 = box
    return [int(x0 * w / 100), int(y0 * h / 100), int(x1 * w / 100), int(y1 * h / 100)]


def draw_box(mask, box, size, value):
    x0, y0, x1, y1 = pct_to_px(box, size)
    mask[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = value


def auto_floor(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(2)
    mn = a.min(2)
    d = mx - mn
    s = np.where(mx > 1e-6, d / (mx + 1e-6), 0)
    h = np.zeros_like(mx)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = d > 1e-6
        ri = (mx == r) & m
        gi = (mx == g) & m
        bi = (mx == b) & m
        h[ri] = ((g - b) / d)[ri] % 6
        h[gi] = ((b - r) / d + 2)[gi]
        h[bi] = ((r - g) / d + 4)[bi]
    h = h / 6.0
    floor = (h > 0.40) & (h < 0.60) & (s < 0.30) & (mx > 0.28) & (mx < 0.66)
    floor = ndimage.binary_closing(floor, np.ones((7, 7)))
    floor = ndimage.binary_opening(floor, np.ones((3, 3)))
    return floor


def build(name, spec):
    path = os.path.join(SRC, name + ".png")
    im = Image.open(path).convert("RGB")
    size = im.size
    w, h = size

    auto = auto_floor(im)
    zone = np.zeros((h, w), bool)
    for box in spec["floor"]:
        draw_box(zone, box, size, True)
    if spec.get("base") == "rect":
        # 暗色室内地面自动识别失效时，直接用人工地板矩形做底
        walk = zone.copy()
        # 边缘做一点像素级倒角，避免生硬方角
        edge = ndimage.binary_erosion(zone, np.ones((5, 5)))
        walk = zone & (edge | True)
    else:
        walk = auto & zone
    for box in spec.get("walk", []):
        draw_box(walk, box, size, True)
    walk = ndimage.binary_closing(walk, np.ones((9, 9)))
    walk = ndimage.binary_opening(walk, np.ones((3, 3)))
    # 3) 人工障碍
    for box in spec["block"]:
        draw_box(walk, box, size, False)
    # 4) 出口开口（把门洞切成可走，保证连通）
    for e in spec["exits"]:
        draw_box(walk, e["rect"], size, True)
    # 5) 只保留与出生点连通的部分
    lab, n = ndimage.label(walk)
    sx = int(spec["spawn"][0] * w / 100)
    sy = int(spec["spawn"][1] * h / 100)
    seed_label = lab[min(h - 1, sy), min(w - 1, sx)]
    if seed_label == 0:
        idx = np.argwhere(walk)
        if len(idx):
            d = ((idx[:, 1] - sx) ** 2 + (idx[:, 0] - sy) ** 2)
            near = idx[int(np.argmin(d))]
            seed_label = lab[near[0], near[1]]
            sy, sx = int(near[0]), int(near[1])
    main = (lab == seed_label) if seed_label > 0 else np.zeros_like(walk)

    # 出口连通性
    exit_status = []
    for e in spec["exits"]:
        x0, y0, x1, y1 = pct_to_px(e["rect"], size)
        patch = main[y0:y1, x0:x1]
        exit_status.append(dict(label=e["label"], to=e["to"],
                                connected=bool(patch.any()),
                                walkFrac=round(float(patch.mean()), 2)))

    # 遮罩 PNG：透明=可走，红=阻挡
    mask_rgba = np.zeros((h, w, 4), np.uint8)
    mask_rgba[~main] = (196, 46, 46, 255)
    Image.fromarray(mask_rgba, "RGBA").save(os.path.join(OUT, name + "_碰撞遮罩.png"))

    # 校验图：绿=可走，红=阻挡
    base = im.convert("RGBA")
    arr = np.zeros((h, w, 4), np.uint8)
    arr[main] = (60, 230, 140, 105)
    arr[~main] = (230, 50, 50, 160)
    ov = Image.alpha_composite(base, Image.fromarray(arr, "RGBA"))
    dr = ImageDraw.Draw(ov)
    f20 = ImageFont.truetype(FONT, 22)
    f16 = ImageFont.truetype(FONT, 17)
    for e in spec["exits"]:
        r = pct_to_px(e["rect"], size)
        dr.rectangle(r, outline=(90, 190, 255), width=4)
        dr.text((r[0] + 6, max(2, r[1] - 24)), "→ " + e["label"], font=f16, fill=(190, 235, 255))
    px, py = sx, sy
    dr.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(255, 214, 90), outline=(40, 30, 10))
    dr.text((px + 16, py - 10), "出生", font=f16, fill=(255, 232, 150))
    dr.text((24, h - 40), "绿=可行走　红=阻挡　蓝框=场景出口　%s·%dpx 网格" % (name, CELL),
            font=f20, fill=(240, 245, 230))
    ov.convert("RGB").save(os.path.join(OUT, name + "_校验.png"))

    # 格点占用
    cols = (w + CELL - 1) // CELL
    rows = (h + CELL - 1) // CELL
    grid = []
    for r in range(rows):
        line = []
        for c in range(cols):
            y0, y1 = r * CELL, min(h, (r + 1) * CELL)
            x0, x1 = c * CELL, min(w, (c + 1) * CELL)
            frac = main[y0:y1, x0:x1].mean()
            line.append("0" if frac >= 0.6 else "1")
        grid.append("".join(line))

    meta = dict(
        scene=name, size=[w, h], cell=CELL, cols=cols, rows=rows,
        pivotNote="格点 (col,row) 左上原点；1=不可走，0=可走",
        spawnPixel=[px, py], spawnTile=[sx // CELL, sy // CELL],
        exits=[dict(label=e["label"], to=e["to"], rectPx=pct_to_px(e["rect"], size),
                    tile=[pct_to_px(e["rect"], size)[0] // CELL,
                          pct_to_px(e["rect"], size)[1] // CELL]) for e in spec["exits"]],
        walkableRatio=round(float(main.mean()), 3),
        exitsOk=exit_status,
        note=spec.get("note", ""),
        grid=grid,
    )
    with open(os.path.join(OUT, name + "_collision.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return meta, main


def contact_sheet(metas):
    tw, th = 520, 293
    order = list(SCENES.keys())
    cols, rows = 3, 3
    W, H = cols * tw + 20, rows * (th + 34) + 20
    sheet = Image.new("RGB", (W, H), (28, 34, 28))
    dr = ImageDraw.Draw(sheet)
    f18 = ImageFont.truetype(FONT, 18)
    f14 = ImageFont.truetype(FONT, 14)
    for i, name in enumerate(order):
        r, c = divmod(i, cols)
        x, y = 10 + c * tw, 10 + r * (th + 34)
        im = Image.open(os.path.join(OUT, name + "_校验.png")).convert("RGB").resize((tw - 10, th), Image.LANCZOS)
        sheet.paste(im, (x, y))
        dr.text((x, y + th + 4), name, font=f18, fill=(226, 234, 214))
        m = metas[name]
        dr.text((x, y + th + 24), "可走 %.0f%%　出口 %d/%d 连通" % (
            m["walkableRatio"] * 100,
            sum(1 for e in m["exitsOk"] if e["connected"]), len(m["exitsOk"])),
            font=f14, fill=(150, 165, 140))
    sheet.save(os.path.join(OUT, "碰撞层总览.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    metas = {}
    for name, spec in SCENES.items():
        metas[name], _ = build(name, spec)
    contact_sheet(metas)
    bad = [n for n, m in metas.items() if not all(e["connected"] for e in m["exitsOk"])]
    print("done; 出口未连通:", bad if bad else "无")


if __name__ == "__main__":
    main()
