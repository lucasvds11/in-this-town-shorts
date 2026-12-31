#!/usr/bin/env python3
"""Render a WEIRD TOWN CRIMES short (1080x1920, 30 fps) from a case JSON.

usage: python3 render_case.py cases/001-x.json out.mp4
       python3 render_case.py cases/001-x.json --stills outdir   (one PNG per scene, no audio)
Same needs as render.py. The schema is documented in CASES.md.
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import W, H, FPS, HORIZON, FOOT, font

INK = (40, 40, 60)
YELLOW = (255, 210, 40)
SKIN = (255, 214, 170)
SWING = 2.2  # speed of a swinging sprite and of the eyes that follow it

# ---------------------------------------------------------------- sprites
PAL = {
    "K": (30, 30, 50), "W": (245, 245, 245), "Y": (255, 210, 40), "O": (236, 160, 30), "R": (214, 54, 54),
    "B": (70, 130, 220), "G": (84, 170, 90), "D": (44, 110, 60), "N": (130, 86, 50), "S": (160, 165, 185),
    "P": (240, 130, 180), "V": (130, 90, 190), "T": (222, 184, 130), "C": (120, 210, 220), "L": (200, 205, 220),
    "H": (206, 150, 96),
}
SPRITES = {
    "umbrella": ["......H......", "....YYYYY....", "..YYYOYOYYY..", ".YYYOYYYOYYY.", "YYYYOYYYOYYYY", "Y.YYO.H.OYY.Y",
                 "......H......", "......H......", "......H......", "......H......", "....H.H......", "....HHH......"],
    "umbrella_bitten": ["......H......", "....YYYYY....", "..YYYOYOYYY..", ".YYYOYYYOY...", "YYYYOYYYO..Y.", "Y.YYO.H.O....",
                        "......H......", "......H......", ".....H.......", "......H......", "....H........", "....HHH......"],
    "crown": ["Y....Y....Y", "YY..YYY..YY", "YYY.YYY.YYY", "YYYYYYYYYYY", "YRYYBYYRYYY", "OOOOOOOOOOO"],
    "vase": ["..BBBBB..", "...BBB...", "..BWBWB..", ".BBBBBBB.", "BWBWBWBWB", "BBBBBBBBB", ".BBBBBBB.", "..BBBBB.."],
    "teapot": ["....RR.....", "...RRRR....", ".RRRRRRR.R.", "R.RRRRRRRRR", "R.RRWRRRRR.", "R.RRRRRRR..", ".RRRRRRR...", "..RRRRR...."],
    "fish": ["...CCCCC...C", ".CCCCCCCC.CC", "CCKCCCCCCCCC", "CCCCCBCBCCCC", ".CCCCCCCC.CC", "...CCCCC...C"],
    "cactus": ["...GG....", "...GG..GG", "GG.GG..GG", "GG.GG..GG", "GGGGGGGGG", "...GG....", "...GG....", ".NNNNNN..", "..NNNN..."],
    "trumpet": [".........O", "YY......YY", "YYYYYYYYYY", "YYYYYYYYYY", "..Y.Y.Y.YY", "..YYYYY..Y"],
    "pickle": ["..GGGG..", ".GDGGGG.", "GGGGGDGG", "GGDGGGGG", "GGGGGGGG", "GGGDGGDG", "GGGGGGGG", ".GGDGGG.", "..GGGG.."],
    "donut": ["..PPPPPP..", ".PPWPPYPP.", "PPPPPPPPPP", "PYPP..PPWP", "PPPP..PPPP", "PPWPPPPBPP", ".TPPPPPPT.", "..TTTTTT.."],
    "napkin": ["WWWWWW", "WLWWLW", "WWWWWW", "WLWWLW", "WWWWW."],
    "shoe": ["RRRR.....", "RRRR.....", "RWRRRR...", "RRRRRRRRR", "WWWWWWWWW"],
    "book": ["RRRRRRRR", "RYYYYYYR", "RRRRRRRR", "RRRRRRRR", "RWWWWWWW", "RRRRRRRR"],
    "cat": ["O.....O....", "OO...OO....", "OOOOOOO...O", "OKOOKOO...O", "OOOPOOO..OO", ".OOOOOOOOO.", ".OOOOOOOOO.", ".O.O..O.O.."],
    "soup": ["..S.S.S...", ".S.S.S....", "RRRRRRRRRR", "RWWWWWWWWR", ".RRRRRRRR.", "..RRRRRR.."],
    "carrot": ["OOO......", "OOOOOO...", "OOOOOOOOO", "OOOOOO...", "OOO......"],
    "key": [".YYY.......", "Y...YYYYYYY", "Y...Y..Y.Y.", ".YYY......."],
    "cheese": ["......YY..", "....YYYYY.", "..YYYOYYYY", "YYYYYYYYYY", "YOYYYYOYYY", "YYYYOYYYYY"],
    "cake": ["..R.R.R..", "..W.W.W..", "PPPPPPPPP", "PWPPWPPWP", "TTTTTTTTT", "TTTTTTTTT", "NNNNNNNNN"],
    "magnifier": [".KKKK...", "KCCCCK..", "KCWCCK..", "KCCCCK..", ".KKKK...", "....NN..", ".....NN.", "......NN"],
    "egg": ["..WW..", ".WWWW.", "WWWWWW", "WWLWWW", "WWWWWW", ".WWWW."],
    "cherry": ["......D..", ".....D...", "....D....", "..RRRRR..", ".RRWRRRR.", ".RWRRRRR.", ".RRRRRRR.", ".RRRRRRR.", "..RRRRR.."],
    # potatoes: T skin, H shade, N eyes; only the nose has two nostrils side by side
    "potato1": ["..TTTT...", ".TTTTTTT.", "TTNTTTTTT", "TTTTTTTTT", "TTTTTTNTT", "HTTTTTTTT", ".HHTTTTT.", "..HHHH..."],
    "potato2": ["...TTTT..", "..TTTTTT.", "..TTTTTT.", ".TTTTTTTT", "TTNNTTTTT", "TTNNTTTTT", "HTTTTTTT.", ".HHHHTT.."],
    "potato3": [".TTTTT...", "TTTTTTT..", "TTTTTTTT.", "HTTTNTTTT", "HTTTTTTTT", ".HTTTTTTT", "..HTTTTT.", "...HHHH.."],
    "potato4": ["...TTT...", "..TTTTT..", "..NNTTT..", ".TNNTTTT.", "TTTTTTTTT", "TTTTTNNTT", "HHTTTNNTT", ".HHHHHHT."],
    "nose": ["...TTT...", "..TTTTT..", "..TTTTT..", ".TTTTTTT.", "TTTTTTTTT", "TTNNTNNTT", "HTNNTNNTT", ".HHH.HHH."],
    "apple": ["...N.D.", "...ND..", ".RRRRR.", "RWRRRRR", "RWRRRRR", "RRRRRRR", ".RRRRR."],
    "telephone": [".RRRRRRRRR.", "RRRRRRRRRRR", "RR..RRR..RR", "....RRR....", "..RRWWWRR..", ".RRWKWKWRR.", ".RRWWWWWRR.", "RRRWKWKWRRR", "RRRRWWWRRRR", "RRRRRRRRRRR"],
    # skeleton parts, used by the props dino and xray: B = bone colour, K = hole
    "dino_skull": ["...B...B......BB..", "...BB..BB....BBBB.", "....BB..BB..BBBBBB", "....BBB.BBB.BBBBBB", ".....BBB.BBBBBBBBB", ".B....BBBBBBBBBBBB",
                   ".BB...BBBBBBBBBBBB", ".BBB.BBBBKKBBBBBB.", "..BBBBBBBKKBBBBB..", ".BBBBBBBBBBBBBB...", "BBKBBBBBBBBBB.....", "BBBBBBBBBB........", "BB..BBBBBB........"],
    "dino_ribs": ["..BBBBBBBBBBBBBB..", "BBBBBBBBBBBBBBBBBB", ".BB.BB.BB.BB.BB.BB", ".BB.BB.BB.BB.BB.BB", ".BB.BB.BB.BB.BB.BB", "BB.BB.BB.BB.BB.BB.",
                  "BB.BB.BB.BB.BB.BB.", ".BB.BB.BB.BB.BB...", "..BB.BB.BB.BB....."],
    "dino_tail": ["BB............", "BBBBB.........", ".BBBBBBB......", "....BBBBBBB...", ".......BBBBBB.", "...........BBB"],
    "dino_leg": ["BBBB.", "BBBB.", ".BB..", ".BB..", ".BBB.", "..BB.", "..BB.", ".BBB.", "BBBBB"],
    "bone": ["BB......BB", "BBB....BBB", ".BBBBBBBB.", ".BBBBBBBB.", "BBB....BBB", "BB......BB"],
    "fishbone": ["......B.B.B.B.....", "..BBB.B.B.B.B...BB", ".BBBB.B.B.B.B..BB.", "BBKBBBBBBBBBBBBB..", "BBBBBBBBBBBBBBBB..", ".BBBB.B.B.B.B..BB.", "..BBB.B.B.B.B...BB", "......B.B.B.B....."],
    "exclamation": ["RRRR", "RRRR", "RRRR", "RRRR", "RRRR", ".RR.", ".RR.", "....", ".RR.", ".RR."],
    "question": [".VVVVV.", "VVVVVVV", "VV...VV", ".....VV", "...VVVV", "..VVVV.", "..VV...", ".......", "..VV...", "..VV..."],
    # white duck in the bath of case 049 is this one without yellow
    "duck": ["....YYYY......", "...YYYYYY.....", "...YYKYYY.....", "RRRYYYYYY.....", "RRRYYYYYY...Y.", "...YYYYY...YY.", "..YYYYYYYYYYYY", ".YYYYYYOOOOYYY", ".YYYYYYYOOYYYY", "..YYYYYYYYYYY.", "...YYYYYYYYY.."],
    "frog": ["..GGG....GGG..", "..GWK....GWK..", "..GKK....GKK..", ".GGGGGGGGGGGG.", "GGGGGGGGGGGGGG", "GGKGGGGGGGGKGG", "GGGKKKKKKKKGGG", ".GGGGGGGGGGGG.", "..DGGWWWWGGD..", ".DDGGWWWWGGDD.", "DDD.GGGGGG.DDD", "GGG.GG..GG.GGG"],
    "orange": ["....D..", "..OOO..", ".OWOOO.", "OWOOOOO", "OOOOOOO", ".OOOOO.", "..OOO.."],
    "sunflower": ["....YY.YY....", "..YYYYYYYYY..", ".YYYNNNNNYYY.", ".YYNNNNNNNYY.", "YYNNKNNNKNNYY", ".YNNNNNNNNNY.", "YYNNKNNNKNNYY", ".YYNNKKKNNYY.", ".YYYNNNNNYYY.", "..YYYYYYYYY..", "....YYGYY....",
                  "......G......", ".GG...G......", ".GGGG.G..GG..", "...GGGGGGGG..", "......GGG....", "......G......", "......G......", "......G......", "......G......"],
    "paint": ["SSSSSSS", "BBBBBBB", "SBSSSBS", "SBSSSSS", "SSSSSSS", "SSSSSSS"],
}


def sprite(d, cx, cy, name_or_grid, px=10, pal=None, ghost=False):
    """Pixel sprite centred on cx, cy."""
    grid = SPRITES[name_or_grid] if isinstance(name_or_grid, str) else name_or_grid
    p = dict(PAL)
    if pal:
        p.update({k: tuple(v) for k, v in pal.items()})
    w = max(len(r) for r in grid)
    x0, y0 = cx - w * px / 2, cy - len(grid) * px / 2
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if ch not in ". ":
                col = (120, 124, 150) if ghost else p.get(ch, (255, 0, 255))
                d.rectangle([x0 + i * px, y0 + j * px, x0 + (i + 1) * px - 1, y0 + (j + 1) * px - 1], fill=col)


# ---------------------------------------------------------------- backgrounds
_bg = {}


def background(bg, seed=3):
    key = (bg, seed)
    if key in _bg:
        return _bg[key]
    if bg in ("day", "dusk", "night"):
        img = R.base_image(bg, seed).copy()
    elif bg == "snow":
        img = R.base_image("day", seed).copy()
        a = np.array(img)
        sky = a[:HORIZON].astype(np.int16)
        a[:HORIZON] = np.clip(sky * 0.8 + 45, 0, 255).astype(np.uint8)
        a[HORIZON - 4:] = (232, 238, 250)
        img = Image.fromarray(a)
        d = ImageDraw.Draw(img)
        d.rectangle([0, HORIZON - 4, W, HORIZON + 26], fill=(250, 252, 255))
    else:
        img = Image.new("RGB", (W, H), (40, 40, 60))
        d = ImageDraw.Draw(img)
        if bg == "rainy":  # wet pasture under low grey clouds, ground from y 1090, use it with rain
            for i in range(12):
                d.rectangle([0, 1090 * i // 12, W, 1090], fill=(84 + 5 * i, 100 + 5 * i, 132 + 4 * i))
            for a, b, e, g, v in ((0, 0, W, 150, 66), (0, 150, 420, 210, 66), (560, 150, W, 236, 66), (90, 210, 330, 250, 74), (650, 236, 960, 276, 74)):
                d.rectangle([a, b, e, g], fill=(v, v + 12, v + 36))
            for i, v in enumerate((60, 84, 110, 96, 70, 52, 66, 90, 120, 134, 112, 84, 60, 48, 70, 88)):
                d.rectangle([i * W / 16, 1090 - v, (i + 1) * W / 16, 1090], fill=(84, 116, 116))
            d.rectangle([0, 1090, W, H], fill=(74, 124, 84))
            d.rectangle([0, 1090, W, 1100], fill=(98, 150, 104))
            rnd = random.Random(12)
            for _ in range(80):
                a, b = rnd.randint(0, W), rnd.randint(1110, 1900)
                d.rectangle([a, b, a + 8, b + 14], fill=rnd.choice(((60, 104, 72), (92, 142, 98))))
        elif bg in ("meadow", "meadow_close"):  # open field with low hills, close = the same field for people at scale 1.5 instead of 0.95
            h0, k = (1000, 1) if bg == "meadow" else (843, 1.58)
            for i in range(12):
                d.rectangle([0, h0 * i // 12, W, h0], fill=(126 + 7 * i, 200 + 3 * i, 246))
            for cx, cy, cw in ((190, 420, 190), (850, 520, 230), (300, 640, 130)):
                d.rectangle([cx - cw / 2, cy, cx + cw / 2, cy + 34], fill=(250, 252, 255))
                d.rectangle([cx - cw * .28, cy - 28, cx + cw * .3, cy], fill=(250, 252, 255))
            for i, v in enumerate((30, 46, 62, 74, 66, 50, 34, 28, 40, 58, 70, 80, 72, 54, 38, 30)):
                d.rectangle([i * W / 16, h0 - v * k, (i + 1) * W / 16, h0], fill=(120, 178, 138))
            d.rectangle([0, h0, W, H], fill=(112, 184, 98))
            d.rectangle([0, h0, W, h0 + 10], fill=(140, 206, 118))
            rnd = random.Random(8)
            for _ in range(90):
                a, b = rnd.randint(0, W), rnd.randint(h0 + 30, 1900)
                d.rectangle([a, b, a + 8, b + 16], fill=rnd.choice(((90, 158, 82), (90, 158, 82), (240, 226, 120))))
        elif bg == "lineup":
            d.rectangle([0, 0, W, 1240], fill=(176, 184, 204))
            f = font(34)
            for i, y in enumerate(range(660, 1240, 110)):
                d.rectangle([0, y, W, y + 6], fill=(128, 138, 166))
                d.text((14, y - 44), f"{7 - i} ft", font=f, fill=(128, 138, 166))
            d.rectangle([0, 1240, W, H], fill=(74, 78, 104))
            d.rectangle([0, 1240, W, 1262], fill=(104, 108, 138))
        elif bg == "museum":
            d.rectangle([0, 0, W, 1240], fill=(112, 44, 62))
            for x in range(0, W, 120):
                d.rectangle([x, 0, x + 8, 1240], fill=(126, 54, 72))
            d.rectangle([0, 1060, W, 1240], fill=(84, 54, 44))
            for x in range(20, W, 180):
                d.rectangle([x, 1090, x + 140, 1210], outline=(110, 74, 58), width=8)
            d.rectangle([0, 1240, W, H], fill=(58, 40, 44))
        elif bg == "room":
            d.rectangle([0, 0, W, 1240], fill=(122, 176, 184))
            for y in range(0, 1240, 90):
                d.rectangle([0, y, W, y + 5], fill=(140, 192, 200))
            for x in range(0, W, 90):
                d.rectangle([x, 0, x + 5, 1240], fill=(140, 192, 200))
            d.rectangle([0, 1240, W, H], fill=(70, 96, 112))
        elif bg == "cutaway":  # left half inside a shop, right half the street
            img = R.base_image("day", seed).copy()
            d = ImageDraw.Draw(img)
            d.rectangle([0, 560, 540, 1240], fill=(214, 190, 140))
            for y in range(600, 1240, 80):
                d.rectangle([0, y, 540, y + 4], fill=(200, 174, 124))
            d.rectangle([0, 1240, 540, H], fill=(120, 84, 56))
            d.rectangle([0, 520, 560, 562], fill=(150, 70, 60))
        elif bg in ("mountain", "summit"):  # snowy peaks above a meadow, or up in the snow above the clouds
            ys = np.linspace(0, 1, H)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((92, 168, 236)) * (1 - ys) + np.array((226, 240, 255)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            far = bg == "summit"
            for px, py, pw, col in ((190, 520, 420, (128, 142, 180)), (900, 470, 460, (128, 142, 180)), (560, 640, 380, (104, 118, 160))):
                py += 330 if far else 0
                d.polygon([(px, py), (px - pw, 1240), (px + pw, 1240)], fill=col)
                d.polygon([(px, py), (px + pw, 1240), (px + pw * .2, 1240)], fill=tuple(v - 18 for v in col))
                k = .3
                q = (1240 - py) * k
                d.polygon([(px, py), (px - pw * k, py + q), (px - pw * k * .5, py + q * .8), (px - pw * k * .1, py + q * 1.15), (px + pw * k * .4, py + q * .8), (px + pw * k, py + q)], fill=(248, 250, 255))
            if far:
                for a, b, w in ((60, 1010, 330), (430, 1060, 420), (830, 1000, 320)):
                    d.rectangle([a, b, a + w, b + 70], fill=(250, 252, 255))
                    d.rectangle([a + 50, b - 40, a + w - 70, b], fill=(250, 252, 255))
            d.rectangle([0, 1200, W, H], fill=(236, 242, 252) if far else (98, 168, 92))
            d.rectangle([0, 1200, W, 1222], fill=(252, 254, 255) if far else (126, 196, 110))
        elif bg == "cave":  # inside a cave, daylight at the left
            img = Image.new("RGB", (W, H), (78, 70, 92))
            d = ImageDraw.Draw(img)
            rnd = random.Random(seed)
            for _ in range(60):
                a, b = rnd.randint(0, W), rnd.randint(330, 1180)
                d.rectangle([a, b, a + rnd.randint(30, 90), b + 14], fill=(90, 82, 106))
            for i in range(9):
                a, b = 60 + i * 120, 90 + rnd.randint(0, 110)
                d.polygon([(a - 60, 330), (a + 60, 330), (a, 330 + b)], fill=(58, 50, 72))
            d.rectangle([0, 0, W, 332], fill=(58, 50, 72))
            d.rectangle([0, 1240, W, H], fill=(56, 48, 66))
            d.rectangle([0, 1240, W, 1262], fill=(98, 88, 114))
        elif bg == "hotel":  # hotel room with striped wallpaper and a carpet
            d.rectangle([0, 0, W, 1240], fill=(228, 196, 160))
            for x in range(0, W, 108):
                d.rectangle([x, 0, x + 50, 1240], fill=(216, 178, 142))
            d.rectangle([0, 1130, W, 1240], fill=(134, 84, 66))
            d.rectangle([0, 1130, W, 1144], fill=(164, 108, 84))
            d.rectangle([0, 1240, W, H], fill=(112, 40, 58))
        elif bg == "desert":  # hot sky, table mountains and dunes
            ys = np.linspace(0, 1, H)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((70, 176, 206)) * (1 - ys) + np.array((255, 226, 160)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            for a, b, w in ((-60, 930, 330), (760, 880, 380)):
                d.rectangle([a, b, a + w, 1240], fill=(206, 116, 84))
                d.rectangle([a - 40, b + 110, a + w + 40, 1240], fill=(190, 102, 76))
                d.rectangle([a, b, a + w, b + 18], fill=(224, 138, 100))
            d.rectangle([0, 1150, W, H], fill=(236, 188, 112))
            for a, b, w in ((0, 1128, 420), (90, 1106, 210), (560, 1134, 520), (700, 1116, 240)):
                d.rectangle([a, b, a + w, 1152], fill=(236, 188, 112))
            rnd = random.Random(seed)
            for _ in range(46):
                a, b = rnd.randint(0, W), rnd.randint(1175, H)
                d.rectangle([a, b, a + rnd.randint(40, 130), b + 8], fill=(220, 168, 94))
        elif bg == "lakebed":  # a lake without water: far shore with firs, wet marks of the old water level, mud
            ys = np.linspace(0, 1, H)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((120, 190, 226)) * (1 - ys) + np.array((250, 236, 214)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            rnd = random.Random(seed)
            for i in range(19):
                a, b = i * 60 + rnd.randint(-14, 14), rnd.randint(110, 190)
                for j in range(4):
                    q = 14 + j * 12
                    d.rectangle([a - q, 800 - b + j * b / 4, a + q, 800 - b + (j + 1) * b / 4 + 2], fill=(54, 112, 92) if i % 2 else (44, 96, 82))
            d.rectangle([0, 780, W, 830], fill=(112, 176, 96))
            for i, col in enumerate(((170, 150, 116), (152, 130, 100), (134, 112, 86))):
                d.rectangle([0, 822 + i * 52, W, 874 + i * 52], fill=col)
                d.rectangle([0, 822 + i * 52, W, 828 + i * 52], fill=tuple(v + 20 for v in col))
            d.rectangle([0, 978, W, H], fill=(112, 90, 72))
            for _ in range(70):
                a, b = rnd.randint(-20, W), rnd.randint(990, H)
                q = rnd.randint(30, 110)
                d.rectangle([a, b, a + q, b + 7], fill=(96, 76, 62))
                if rnd.random() < .5:
                    d.rectangle([a + q - 7, b, a + q, b + 34], fill=(96, 76, 62))
        elif bg == "greenhouse":  # glass walls and roof, blurred green outside, stone floor
            img = Image.new("RGB", (W, H), (190, 226, 222))
            d = ImageDraw.Draw(img)
            rnd = random.Random(seed)
            for _ in range(70):
                a, b = rnd.randint(-60, W), rnd.randint(860, 1180)
                d.rectangle([a, b, a + rnd.randint(60, 170), 1240], fill=rnd.choice(((160, 208, 182), (148, 200, 172), (172, 216, 190))))
            for x in range(0, W + 1, 216):
                d.rectangle([x - 7, 560, x + 7, 1240], fill=(244, 248, 246))
                d.line([W / 2 + (x - W / 2) * .35, 0, x, 560], fill=(244, 248, 246), width=12)
            for y in (550, 890):
                d.rectangle([0, y, W, y + 16], fill=(244, 248, 246))
            for x in range(40, W, 432):
                d.line([x, 840, x + 110, 640], fill=(222, 242, 240), width=14)
            d.rectangle([0, 1160, W, 1240], fill=(176, 116, 92))
            for y in (1160, 1200):
                d.rectangle([0, y, W, y + 5], fill=(150, 94, 74))
                for x in range(0 if y == 1160 else 60, W, 120):
                    d.rectangle([x, y, x + 5, y + 40], fill=(150, 94, 74))
            d.rectangle([0, 1240, W, H], fill=(104, 108, 112))
            d.rectangle([0, 1240, W, 1262], fill=(140, 146, 148))
        elif bg == "hall":  # village hall: blue diamond wallpaper, wooden floor
            d.rectangle([0, 0, W, 1240], fill=(74, 92, 150))
            for j, y in enumerate(range(0, 1240, 90)):
                for x in range(45 if j % 2 else 0, W + 60, 90):
                    d.polygon([(x, y - 13), (x + 13, y), (x, y + 13), (x - 13, y)], fill=(90, 109, 170))
            d.rectangle([0, 1206, W, 1240], fill=(232, 236, 246))
            d.rectangle([0, 1240, W, H], fill=(154, 104, 66))
            for j, y in enumerate(range(1240, H, 62)):
                d.rectangle([0, y, W, y + 5], fill=(128, 84, 52))
                for x in range(140 if j % 2 else 320, W, 420):
                    d.rectangle([x, y, x + 5, y + 62], fill=(128, 84, 52))
        elif bg == "cork":  # pin board in the detective's office
            d.rectangle([0, 0, W, H], fill=(196, 148, 98))
            rnd = random.Random(seed)
            for _ in range(900):
                a, b, q = rnd.randint(0, W), rnd.randint(0, H), rnd.choice((6, 8, 12))
                d.rectangle([a, b, a + q, b + 6], fill=rnd.choice(((180, 132, 84), (210, 164, 114), (170, 122, 78))))
            d.rectangle([0, 1330, W, H], fill=(92, 60, 44))
            d.rectangle([0, 1330, W, 1354], fill=(130, 86, 60))
        elif bg == "deck":  # deck of a cruise ship by day: open sea, white railing, wooden planks from y 1130
            for i in range(12):
                d.rectangle([0, 760 * i // 12, W, 760], fill=(112 + 9 * i, 186 + 4 * i, 236 + i))
            for cx, cy, cw in ((230, 400, 200), (820, 520, 240)):
                d.rectangle([cx - cw / 2, cy, cx + cw / 2, cy + 40], fill=(250, 252, 255))
                d.rectangle([cx - cw / 3, cy - 30, cx + cw / 4, cy], fill=(250, 252, 255))
            d.rectangle([0, 760, W, 1130], fill=(52, 122, 176))
            rnd = random.Random(5)
            for _ in range(46):
                a, b = rnd.randint(0, W), rnd.randint(772, 1110)
                d.rectangle([a, b, a + rnd.randint(30, 90), b + 6], fill=rnd.choice(((82, 150, 200), (42, 106, 160))))
            for b in (880, 960, 1040):
                d.rectangle([0, b, W, b + 12], fill=(236, 240, 248))
            for a in range(30, W, 170):
                d.rectangle([a, 850, a + 18, 1130], fill=(236, 240, 248))
            d.rectangle([0, 836, W, 866], fill=(176, 112, 66))
            d.rectangle([0, 1130, W, H], fill=(196, 146, 96))
            d.rectangle([0, 1130, W, 1146], fill=(236, 240, 248))
            for b in range(1200, H, 64):
                d.rectangle([0, b, W, b + 6], fill=(168, 120, 76))
        elif bg == "boiler":  # engine room of a ship: steel plates, pipes, a big furnace at the right, floor from y 1230
            d.rectangle([0, 0, W, H], fill=(70, 66, 84))
            for a in range(0, W, 216):
                for b in range(0, 1230, 246):
                    d.rectangle([a, b, a + 210, b + 240], fill=(82, 78, 98))
                    for q, r in ((14, 14), (184, 14), (14, 214), (184, 214)):
                        d.rectangle([a + q, b + r, a + q + 12, b + r + 12], fill=(112, 108, 130))
            for a, col in ((60, (150, 92, 62)), (130, (120, 124, 146))):
                d.rectangle([a, 0, a + 44, 1230], fill=col)
                for b in range(200, 1230, 320):
                    d.rectangle([a - 8, b, a + 52, b + 30], fill=tuple(v - 26 for v in col))
            d.rectangle([560, 520, 1080, 1230], fill=(46, 42, 56))
            d.rectangle([760, 0, 940, 520], fill=(46, 42, 56))
            d.rectangle([540, 500, 1080, 540], fill=(98, 92, 112))
            d.rectangle([640, 760, 1010, 1130], fill=(98, 92, 112))
            d.rectangle([670, 790, 980, 1100], fill=(226, 84, 40))
            for i, h in enumerate((150, 230, 180, 260, 170, 210)):
                a = 676 + i * 50
                d.rectangle([a, 1100 - h, a + 48, 1100], fill=(250, 160, 50))
                d.rectangle([a + 10, 1100 - h * .55, a + 38, 1100], fill=(255, 226, 110))
            d.rectangle([0, 1230, W, H], fill=(56, 52, 66))
            d.rectangle([0, 1230, W, 1242], fill=(112, 108, 130))
        elif bg in ("harbor", "harbor_night"):  # open sea up to the horizon, by day or by night
            nt = bg == "harbor_night"
            ca, cb = ((18, 22, 58), (62, 70, 124)) if nt else ((104, 184, 232), (236, 244, 240))
            ys = np.clip(np.linspace(0, H / 820, H), 0, 1)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array(ca) * (1 - ys) + np.array(cb) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            rnd = random.Random(seed)
            for _ in range(46 if nt else 7):
                a, b = rnd.randint(0, W), rnd.randint(330, 740)
                if nt:
                    d.rectangle([a, b, a + 5, b + 5], fill=(220, 226, 250))
                else:
                    q = rnd.randint(90, 190)
                    d.rectangle([a, b, a + q, b + 34], fill=(250, 252, 255))
                    d.rectangle([a + 26, b - 22, a + q - 34, b], fill=(250, 252, 255))
            for i in range(8):
                k = i / 7
                c0, c1 = ((40, 58, 112), (22, 32, 74)) if nt else ((70, 160, 196), (30, 98, 150))
                d.rectangle([0, 820 + i * 138, W, H], fill=tuple(int(u * (1 - k) + v * k) for u, v in zip(c0, c1)))
            for _ in range(90):
                b = rnd.randint(834, H)
                a, q = rnd.randint(-40, W), 20 + (b - 820) * rnd.uniform(.04, .1)
                d.rectangle([a, b, a + q, b + 5], fill=(74, 94, 156) if nt else (130, 204, 224))
        elif bg == "snowfield":  # edge of town in deep snow: pale sky, white hills, firs with snow, no buildings
            ys = np.clip(np.linspace(0, H / 1000, H), 0, 1)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((112, 150, 204)) * (1 - ys) + np.array((214, 226, 244)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            d.polygon([(0, 960), (260, 880), (560, 970), (840, 860), (W, 930), (W, H), (0, H)], fill=(196, 212, 236))
            rnd = random.Random(seed)
            for i in range(12):
                a, b, q = i * 98 + rnd.randint(-20, 20), 1096 + rnd.randint(-14, 14), rnd.uniform(.8, 1.3)
                for j in range(4):
                    r, v = (16 + j * 13) * q, b - (150 - j * 36) * q
                    d.rectangle([a - r, v, a + r, v + 38 * q], fill=(70, 116, 122))
                    d.rectangle([a - r, v, a + r, v + 12 * q], fill=(250, 252, 255))
            d.rectangle([0, 1090, W, H], fill=(230, 237, 249))
            d.rectangle([0, 1090, W, 1112], fill=(250, 252, 255))
        elif bg == "polar":  # the far north at night: stars, green northern lights, flat ice
            ys = np.clip(np.linspace(0, H / 1100, H), 0, 1)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((10, 16, 48)) * (1 - ys) + np.array((40, 84, 120)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            rnd = random.Random(seed)
            for _ in range(60):
                a, b = rnd.randint(0, W), rnd.randint(20, 900)
                d.rectangle([a, b, a + 5, b + 5], fill=(214, 226, 250))
            for x in range(0, W, 36):
                for y0, amp, col in ((560, 70, (44, 150, 120)), (700, 50, (60, 190, 140))):
                    b = y0 + amp * math.sin(x * .008 + y0)
                    for j in range(5):
                        q = tuple(int(v * (.45 + .11 * j)) for v in col)
                        d.rectangle([x, b - 190 + j * 38, x + 35, b - 152 + j * 38], fill=q)
            for a, b, w in ((-40, 1050, 260), (300, 1078, 200), (820, 1030, 320)):
                d.rectangle([a, b, a + w, 1120], fill=(150, 190, 220))
                d.rectangle([a, b, a + w, b + 14], fill=(226, 240, 250))
            d.rectangle([0, 1110, W, H], fill=(188, 214, 236))
            d.rectangle([0, 1110, W, 1128], fill=(236, 246, 253))
            for _ in range(40):
                a, b = rnd.randint(-30, W), rnd.randint(1150, H)
                d.rectangle([a, b, a + rnd.randint(40, 150), b + 7], fill=(168, 198, 224))
        elif bg == "dunes":  # wide flat desert in the evening, the ground starts at y 700
            ys = np.clip(np.linspace(0, H / 700, H), 0, 1)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((108, 66, 132)) * (1 - ys) + np.array((255, 170, 120)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            for a, b, w in ((-60, 640, 300), (180, 664, 260), (640, 626, 240), (820, 656, 320)):
                d.rectangle([a, b, a + w, 710], fill=(178, 96, 104))
                d.rectangle([a, b, a + w, b + 10], fill=(204, 118, 110))
            d.rectangle([0, 700, W, H], fill=(236, 178, 112))
            d.rectangle([0, 700, W, 712], fill=(250, 204, 140))
            rnd = random.Random(seed)
            for _ in range(80):
                b = rnd.randint(724, H)
                a, q = rnd.randint(-40, W), 20 + (b - 700) * rnd.uniform(.05, .13)
                d.rectangle([a, b, a + q, b + 7], fill=(222, 160, 98))
        elif bg == "airport":  # departure hall with big windows, a runway and a plane outside
            d.rectangle([0, 0, W, 1240], fill=(226, 230, 236))
            d.rectangle([0, 470, W, 960], fill=(150, 206, 240))
            d.rectangle([0, 880, W, 960], fill=(128, 134, 148))
            for a in range(20, W, 170):
                d.rectangle([a, 916, a + 90, 926], fill=(236, 236, 240))
            d.rectangle([560, 760, 960, 830], fill=(250, 250, 252))
            d.polygon([(560, 830), (560, 680), (600, 680), (660, 770)], fill=(240, 140, 60))
            d.polygon([(960, 760), (1010, 800), (1000, 830), (940, 830)], fill=(250, 250, 252))
            d.polygon([(700, 806), (800, 806), (720, 880), (670, 880)], fill=(196, 202, 216))
            for a in range(640, 940, 40):
                d.rectangle([a, 780, a + 18, 800], fill=(70, 110, 160))
            for a in range(-10, W + 1, 272):
                d.rectangle([a, 470, a + 20, 960], fill=(168, 176, 192))
            d.rectangle([0, 456, W, 476], fill=(168, 176, 192))
            d.rectangle([0, 956, W, 980], fill=(168, 176, 192))
            d.rectangle([0, 1240, W, H], fill=(120, 130, 152))
            for a in range(0, W, 180):
                d.rectangle([a, 1240, a + 6, H], fill=(108, 118, 140))
            d.rectangle([0, 1240, W, 1254], fill=(150, 160, 182))
        elif bg == "castle":  # great hall of an old castle at night: stone blocks, arched windows with the moon, torches, red carpet
            d.rectangle([0, 0, W, 1240], fill=(74, 80, 112))
            rnd = random.Random(seed)
            for j, y in enumerate(range(0, 1240, 80)):
                for a in range(-(j % 2) * 80, W, 160):
                    q = rnd.randint(-7, 9)
                    d.rectangle([a + 4, y + 4, a + 156, y + 76], fill=(86 + q, 92 + q, 126 + q))
            for a in (190, 890):
                for i, r in enumerate((60, 84, 100)):
                    d.rectangle([a - r, 440 + i * 26, a + r, 760], fill=(50, 54, 82))
                for i, r in enumerate((44, 68, 84)):
                    d.rectangle([a - r, 456 + i * 26, a + r, 744], fill=(24, 30, 70))
                for _ in range(7):
                    b, c = rnd.randint(a - 70, a + 66), rnd.randint(520, 730)
                    d.rectangle([b, c, b + 5, c + 5], fill=(214, 222, 250))
                d.rectangle([a - 5, 456, a + 5, 744], fill=(50, 54, 82))
                d.rectangle([a - 84, 620, a + 84, 630], fill=(50, 54, 82))
            d.rectangle([916, 530, 956, 570], fill=(255, 240, 180))
            d.rectangle([0, 1240, W, H], fill=(58, 60, 84))
            d.rectangle([0, 1240, W, 1254], fill=(104, 110, 142))
            d.rectangle([120, 1254, W - 120, H], fill=(140, 40, 56))
            for a in (120, W - 136):
                d.rectangle([a, 1254, a + 16, H], fill=(222, 170, 60))
        elif bg == "bank":  # banking hall: green marble, white columns, checkered floor
            d.rectangle([0, 0, W, 1240], fill=(62, 118, 104))
            for y in range(0, 1240, 155):
                d.rectangle([0, y, W, y + 5], fill=(74, 134, 118))
            d.rectangle([0, 400, W, 440], fill=(214, 206, 184))
            d.rectangle([0, 440, W, 452], fill=(170, 160, 138))
            for a in (70, W - 70):
                d.rectangle([a - 58, 452, a + 58, 1240], fill=(232, 226, 208))
                for b in (-34, -4, 26):
                    d.rectangle([a + b, 500, a + b + 8, 1190], fill=(204, 196, 176))
                d.rectangle([a - 76, 452, a + 76, 492], fill=(214, 206, 184))
                d.rectangle([a - 76, 1194, a + 76, 1240], fill=(214, 206, 184))
            d.rectangle([0, 1240, W, H], fill=(206, 200, 184))
            for j, y in enumerate(range(1240, H, 90)):
                for a in range((j % 2) * 135, W, 270):
                    d.rectangle([a, y, a + 134, y + 89], fill=(150, 160, 148))
        elif bg == "safe_inside":  # inside a big steel safe: plates, rivets, shelves with gold bars
            d.rectangle([0, 0, W, 1240], fill=(92, 102, 122))
            for a in range(0, W, 270):
                for y in range(0, 1240, 248):
                    d.rectangle([a + 5, y + 5, a + 265, y + 243], fill=(108, 120, 142))
                    for b, c in ((20, 20), (238, 20), (20, 216), (238, 216)):
                        d.rectangle([a + b, y + c, a + b + 12, y + c + 12], fill=(146, 158, 180))
            for y in (690, 960):
                d.rectangle([640, y, W, y + 22], fill=(60, 68, 86))
                for a in range(670, W - 60, 130):
                    d.rectangle([a, y - 40, a + 106, y], fill=(255, 210, 40), outline=(206, 150, 30), width=6)
                d.rectangle([735, y - 80, 841, y - 40], fill=(255, 210, 40), outline=(206, 150, 30), width=6)
            d.rectangle([0, 1240, W, H], fill=(64, 72, 92))
            d.rectangle([0, 1240, W, 1254], fill=(140, 152, 174))
        elif bg == "brick":  # front of a brick house with a pavement
            d.rectangle([0, 0, W, 1240], fill=(196, 160, 140))
            rnd = random.Random(seed)
            for j, y in enumerate(range(0, 1240, 40)):
                for a in range(-(j % 2) * 50, W, 100):
                    q = rnd.randint(-8, 8)
                    d.rectangle([a + 3, y + 3, a + 97, y + 37], fill=(168 + q, 88 + q, 72 + q))
            d.rectangle([0, 1240, W, H], fill=(120, 124, 140))
            d.rectangle([0, 1240, W, 1258], fill=(166, 170, 184))
            for a in range(0, W, 216):
                d.rectangle([a, 1258, a + 6, H], fill=(102, 106, 122))
        elif bg == "gym":  # sports hall: cream wall with a blue stripe, basketball hoop, wooden floor from y 760
            d.rectangle([0, 0, W, 760], fill=(236, 226, 200))
            for i in range(4):
                d.rectangle([60 + i * 250, 60, 270 + i * 250, 190], fill=(176, 220, 240), outline=(150, 140, 120), width=8)
            d.rectangle([0, 560, W, 760], fill=(74, 128, 176))
            d.rectangle([0, 548, W, 562], fill=(250, 250, 250))
            d.rectangle([0, 744, W, 762], fill=(120, 84, 56))
            d.rectangle([0, 762, W, H], fill=(214, 160, 98))
            for i in range(-16, 17):  # boards run away from the camera
                d.line([W / 2 + i * 62, 762, W / 2 + i * 190, H], fill=(200, 146, 86), width=4)
            d.rectangle([0, 1000, W, 1010], fill=(236, 214, 176))
        elif bg in ("zoo", "zoo_yard"):  # zoo: wooden fence and round trees; zoo_yard = wide sandy ground from y 620 for things that lie on it
            g = 1240 if bg == "zoo" else 620
            ys = np.clip(np.linspace(0, H / g, H), 0, 1)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((96, 190, 214)) * (1 - ys) + np.array((214, 240, 226)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            q = 1 if bg == "zoo" else .42
            for i, a in enumerate(range(20, W + 160, 210)):
                b, r = g - (430 + 60 * (i % 2)) * q, (150 - 20 * (i % 3)) * (1 if q == 1 else .7)
                d.rectangle([a - 16, b, a + 16, g], fill=(120, 80, 56))
                d.rectangle([a - r, b - r * .7, a + r, b + r * .7], fill=(60, 140, 104))
                d.rectangle([a - r * .7, b - r, a + r * .7, b + r * .9], fill=(60, 140, 104))
                d.rectangle([a - r * .6, b - r * .7, a, b - r * .3], fill=(86, 168, 120))
            for b in (270, 130):
                d.rectangle([0, g - b * q, W, g - (b - 34) * q], fill=(176, 120, 76))
            for a in range(30, W, 170):
                d.rectangle([a, g - 320 * q, a + 34, g], fill=(150, 98, 62))
                d.rectangle([a, g - 320 * q, a + 34, g - 306 * q], fill=(200, 146, 98))
            d.rectangle([0, g, W, H], fill=(226, 198, 142))
            d.rectangle([0, g, W, g + 14], fill=(242, 218, 168))
            rnd = random.Random(seed)
            for _ in range(46):
                a, b = rnd.randint(-20, W), rnd.randint(g + 24, H)
                d.rectangle([a, b, a + rnd.randint(18, 60), b + 7], fill=(210, 180, 124))
        elif bg in ("fair", "fair_sky"):  # fairground in the evening: string lights and tents; fair_sky = only the sky
            ys = np.clip(np.linspace(0, H / 1240, H), 0, 1)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((34, 28, 92)) * (1 - ys) + np.array((214, 104, 138)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            rnd = random.Random(seed)
            for _ in range(60):
                a, b = rnd.randint(0, W), rnd.randint(20, 1200 if bg == "fair_sky" else 760)
                d.rectangle([a, b, a + 5, b + 5], fill=(236, 226, 250))
            if bg == "fair":
                for i, a in enumerate((70, 330, 760, 1010)):
                    c = ((92, 54, 122), (112, 62, 130))
                    for j in range(6):
                        d.rectangle([a - 120 + j * 40, 1090, a - 80 + j * 40, 1240], fill=c[j % 2])
                    d.polygon([(a - 145, 1090), (a, 980 - 30 * (i % 2)), (a + 145, 1090)], fill=(80, 46, 112))
                for a in range(0, W, 36):
                    b = 1010 + 40 * math.sin((a % 360) / 360 * math.pi)
                    d.rectangle([a, b, a + 12, b + 12], fill=((255, 220, 120), (255, 150, 120), (150, 230, 220))[a // 36 % 3])
                d.rectangle([0, 1240, W, H], fill=(76, 58, 96))
                d.rectangle([0, 1240, W, 1254], fill=(122, 92, 132))
        elif bg == "tower":  # attic of the clock tower: wooden planks, two windows with slats, beams
            d.rectangle([0, 0, W, 1240], fill=(66, 78, 92))
            rnd = random.Random(seed)
            for i in range(12):
                c = rnd.choice(((62, 74, 88), (70, 82, 98), (58, 70, 84)))
                d.rectangle([i * 90, 0, i * 90 + 84, 1240], fill=c)
            for a in (0, W - 34):
                d.rectangle([a, 0, a + 34, 1240], fill=(96, 72, 62))
            d.rectangle([0, 322, W, 352], fill=(96, 72, 62))
            d.rectangle([0, 1180, W, 1240], fill=(82, 62, 56))
            d.rectangle([0, 1240, W, H], fill=(112, 84, 68))
            for i in range(6):
                d.rectangle([0, 1240 + i * 120, W, 1248 + i * 120], fill=(92, 68, 58))
        elif bg == "valley":  # railway valley: pale sky, blue peaks with snow, dark firs, gravel from y 1240
            ys = np.clip(np.linspace(0, H / 1240, H), 0, 1)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((120, 196, 208)) * (1 - ys) + np.array((246, 236, 200)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            for cx, top, c in ((180, 620, (116, 140, 178)), (900, 560, (116, 140, 178)), (540, 720, (92, 118, 160))):
                for i in range((1240 - top) // 28):
                    b = top + i * 28
                    d.rectangle([cx - 24 * (i + 1), b, cx + 24 * (i + 1), 1240], fill=c)
                for i in range(5):
                    d.rectangle([cx - 24 * (i + 1), top + i * 28, cx + 24 * (i + 1), top + i * 28 + 28], fill=(246, 248, 255))
            rnd = random.Random(seed)
            for a in range(-10, W + 60, 62):
                b = rnd.randint(1000, 1070)
                for i in range(4):
                    d.rectangle([a - 14 - 10 * i, b + i * 42, a + 14 + 10 * i, 1240], fill=((38, 96, 88), (46, 110, 98))[a // 62 % 2])
            d.rectangle([0, 1240, W, H], fill=(148, 134, 126))
            d.rectangle([0, 1240, W, 1254], fill=(104, 168, 100))
            for _ in range(120):
                a, b = rnd.randint(0, W), rnd.randint(1270, H)
                d.rectangle([a, b, a + rnd.randint(8, 22), b + 9], fill=rnd.choice(((124, 112, 108), (170, 156, 146))))
        elif bg == "cliff":  # steep rock wall with moss, gravel from y 1240, for tunnels
            d.rectangle([0, 0, W, 1240], fill=(126, 116, 140))
            rnd = random.Random(seed)
            for _ in range(150):
                a, b = rnd.randint(-60, W), rnd.randint(0, 1200)
                d.rectangle([a, b, a + rnd.randint(50, 170), b + rnd.randint(16, 52)], fill=rnd.choice(((114, 104, 130), (138, 128, 152), (120, 110, 134))))
            for _ in range(14):
                a, b = rnd.randint(-40, W), rnd.randint(330, 1190)
                d.rectangle([a, b, a + rnd.randint(40, 110), b + 14], fill=(96, 156, 104))
            d.rectangle([0, 1240, W, H], fill=(148, 134, 126))
            d.rectangle([0, 1240, W, 1254], fill=(104, 168, 100))
            for _ in range(120):
                a, b = rnd.randint(0, W), rnd.randint(1270, H)
                d.rectangle([a, b, a + rnd.randint(8, 22), b + 9], fill=rnd.choice(((124, 112, 108), (170, 156, 146))))
        elif bg == "station":  # platform: tiled wall, roof beam, yellow line at the edge
            d.rectangle([0, 0, W, 1240], fill=(236, 230, 212))
            for b in range(0, 1240, 62):
                for a in range(-60, W, 124):
                    q = a + (62 if b // 62 % 2 else 0)
                    d.rectangle([q, b, q + 118, b + 56], fill=(246, 242, 228))
            d.rectangle([0, 960, W, 1240], fill=(66, 132, 122))
            d.rectangle([0, 950, W, 968], fill=(40, 92, 88))
            d.rectangle([0, 0, W, 330], fill=(40, 92, 88))
            for a in range(0, W, 90):
                d.rectangle([a, 330, a + 44, 366], fill=(40, 92, 88))
            d.rectangle([0, 1240, W, H], fill=(128, 128, 142))
            d.rectangle([0, 1330, W, 1356], fill=(240, 196, 60))
            d.rectangle([0, 1356, W, H], fill=(100, 100, 116))
        elif bg in ("beach", "beach_huts"):  # sea from y 700 and sand from y 1010, or a row of striped bathing huts on the sand
            for i in range(14):
                d.rectangle([0, 700 * i // 14, W, 700], fill=(104 + 9 * i, 196 + 3 * i, 236))
            for cx, cy, cw in ((160, 470, 200), (900, 400, 240), (640, 560, 150)):
                d.rectangle([cx - cw / 2, cy, cx + cw / 2, cy + 32], fill=(250, 252, 255))
                d.rectangle([cx - cw * .3, cy - 26, cx + cw * .24, cy], fill=(250, 252, 255))
            d.rectangle([0, 700, W, 1010], fill=(34, 140, 176))
            d.rectangle([0, 860, W, 1010], fill=(52, 166, 190))
            rnd = random.Random(seed)
            for _ in range(46):
                a, b = rnd.randint(-20, W), rnd.randint(720, 980)
                d.rectangle([a, b, a + rnd.randint(30, 90), b + 7], fill=(112, 204, 216))
            d.rectangle([0, 1010, W, H], fill=(240, 212, 156))
            for i in range(18):
                d.rectangle([i * 60, 1002 + (i * 7 % 3) * 9, i * 60 + 60, 1026 + (i * 7 % 3) * 9], fill=(250, 252, 255))
            for _ in range(150):
                a, b = rnd.randint(0, W), rnd.randint(1060, H)
                d.rectangle([a, b, a + rnd.randint(8, 20), b + 8], fill=rnd.choice(((224, 192, 132), (250, 228, 182))))
            if bg == "beach_huts":
                for i, c in enumerate(((226, 96, 96), (70, 150, 200), (90, 176, 130), (238, 140, 90))):
                    a = -30 + i * 292
                    d.rectangle([a, 640, a + 264, 1180], fill=(250, 246, 236), outline=INK, width=5)
                    for j in range(5):
                        d.rectangle([a + 6 + j * 54, 640, a + 32 + j * 54, 1176], fill=c)
                    d.polygon([(a - 22, 646), (a + 286, 646), (a + 132, 510)], fill=c, outline=INK, width=5)
                    d.rectangle([a + 72, 800, a + 192, 1178], fill=tuple(int(v * .72) for v in c), outline=INK, width=5)
                    d.rectangle([a + 164, 990, a + 178, 1008], fill=(255, 210, 40))
        elif bg in ("clouds", "terrace"):  # high above the clouds at sunset, or a tiled roof terrace over the town at the same hour
            for i in range(20):
                d.rectangle([0, 1000 * i // 20, W, H], fill=(96 + 8 * i, 92 + 5 * i, 176 - 1 * i))
            if bg == "clouds":
                rnd = random.Random(seed)
                for row, (cy, col) in enumerate(((960, (250, 206, 196)), (1100, (252, 224, 214)), (1250, (255, 242, 236)))):
                    d.rectangle([0, cy + 40, W, H], fill=col)
                    for i in range(9):
                        a, q = i * 135 - 40 + row * 50, rnd.randint(40, 100)
                        d.rectangle([a, cy + 44 - q, a + 150, cy + 50], fill=col)
                        d.rectangle([a + 30, cy + 20 - q, a + 110, cy + 50], fill=col)
            else:
                d.rectangle([690, 700, 860, 870], fill=(255, 226, 150))
                rnd = random.Random(seed)
                for i in range(8):
                    a, q = i * 145 - 30, rnd.randint(0, 120)
                    d.rectangle([a, 900 - q, a + 138, 1100], fill=((120, 84, 132), (138, 94, 136))[i % 2])
                    for b in range(2):
                        d.rectangle([a + 28 + b * 52, 936 - q, a + 54 + b * 52, 972 - q], fill=(255, 214, 120))
                for i in range(19):
                    d.rectangle([i * 60 + 6, 1040, i * 60 + 34, 1150], fill=(236, 214, 200))
                d.rectangle([0, 1016, W, 1046], fill=(250, 234, 220))
                d.rectangle([0, 1140, W, H], fill=(214, 132, 98))
                d.rectangle([0, 1140, W, 1158], fill=(250, 234, 220))
                for j, (b, q) in enumerate(((1158, 34), (1192, 46), (1238, 62), (1300, 80), (1380, 100), (1480, 130), (1610, 160), (1770, 150))):
                    for i in range(-1, 10):
                        if (i + j) % 2:
                            d.rectangle([i * 120, b, i * 120 + 119, b + q], fill=(230, 154, 116))
        elif bg == "blackout":  # the town at night without power: storm clouds, dark houses, not one lit window, ground from y 1240
            ys = np.linspace(0, 1, H)[:, None, None]
            img = Image.fromarray(np.broadcast_to(np.array((34, 36, 66)) * (1 - ys) + np.array((74, 80, 122)) * ys, (H, W, 3)).astype(np.uint8))
            d = ImageDraw.Draw(img)
            for a, b, w in ((-60, 350, 380), (480, 420, 330), (820, 340, 340), (180, 560, 260), (700, 640, 300)):
                d.rectangle([a, b, a + w, b + 44], fill=(52, 55, 90))
                d.rectangle([a + w * .2, b - 34, a + w * .7, b], fill=(52, 55, 90))
            for i, (w, h) in enumerate(((150, 250), (120, 340), (170, 210), (130, 300), (160, 230), (120, 370), (150, 260), (140, 310))):
                a = -30 + i * 142
                d.rectangle([a, 1240 - h, a + w, 1240], fill=(36, 38, 66) if i % 2 else (42, 44, 74))
                d.polygon([(a - 10, 1240 - h), (a + w / 2, 1180 - h), (a + w + 10, 1240 - h)], fill=(28, 30, 54))
                for wy in range(1240 - h + 30, 1190, 76):
                    for wx in (a + 24, a + w - 54):
                        d.rectangle([wx, wy, wx + 30, wy + 38], fill=(22, 23, 44))
            d.rectangle([0, 1240, W, H], fill=(48, 54, 82))
            d.rectangle([0, 1240, W, 1254], fill=(72, 80, 114))
        elif bg == "park":  # town park in the morning: pale sky, round trees, a clipped hedge, light paving from y 1150
            for i in range(16):
                d.rectangle([0, 1000 * i // 16, W, H], fill=(178 + 5 * i, 226 + i, 226 - 3 * i))
            for i, (cx, cy, r) in enumerate(((60, 800, 150), (330, 860, 110), (770, 850, 120), (1020, 780, 160))):
                d.rectangle([cx - 16, cy, cx + 16, 1040], fill=(128, 92, 70))
                c = ((104, 172, 130), (122, 186, 138))[i % 2]
                for a, b in ((1, .55), (.8, .8), (.5, 1)):
                    d.rectangle([cx - r * a, cy - r * b, cx + r * a, cy + r * b], fill=c)
            d.rectangle([0, 1000, W, 1150], fill=(62, 130, 96))
            for i in range(9):
                d.rectangle([i * 120 + 8, 984, i * 120 + 112, 1010], fill=(78, 150, 108))
            d.rectangle([0, 1138, W, H], fill=(222, 206, 184))
            d.rectangle([0, 1138, W, 1152], fill=(244, 234, 216))
            for j, b in enumerate((1200, 1270, 1360, 1470, 1600, 1750)):
                d.rectangle([0, b, W, b + 5], fill=(200, 182, 160))
                for i in range(7):
                    a = i * 180 + (j % 2) * 90
                    d.rectangle([a, b, a + 5, (1270, 1360, 1470, 1600, 1750, H)[j]], fill=(200, 182, 160))
        elif bg == "starry":  # clear night far from town: many tiny stars, dark hills, a pink glow at the horizon, ground from y 1180
            for i in range(30):
                k = (i / 29) ** 1.6
                d.rectangle([0, 1100 * i // 30, W, H], fill=(int(20 + 120 * k), int(22 + 52 * k), int(66 + 62 * k)))
            rnd = random.Random(seed)
            for _ in range(110):
                a, b, q = rnd.randint(0, W), rnd.randint(320, 960), rnd.choice((3, 3, 4, 5))
                d.rectangle([a, b, a + q, b + q], fill=rnd.choice(((104, 112, 168), (132, 136, 188), (90, 96, 150))))
            for i, v in enumerate((90, 120, 150, 170, 160, 130, 100, 80, 70, 90, 130, 180, 210, 190, 150, 110)):
                d.rectangle([i * W / 16, 1180 - v, (i + 1) * W / 16, 1180], fill=(48, 40, 84))
            d.rectangle([0, 1180, W, H], fill=(38, 62, 84))
            d.rectangle([0, 1180, W, 1192], fill=(62, 92, 112))
        elif bg == "stage":  # theatre stage: red curtain, wooden boards
            d.rectangle([0, 0, W, 1210], fill=(150, 28, 48))
            for i in range(18):
                d.rectangle([i * 60, 0, i * 60 + 22, 1210], fill=(120, 20, 40))
                d.rectangle([i * 60 + 38, 0, i * 60 + 48, 1210], fill=(176, 42, 60))
            for i in range(6):
                d.pieslice([i * 180, 230, i * 180 + 180, 470], 0, 180, fill=(96, 18, 40), outline=(236, 184, 70), width=9)
            d.rectangle([0, 0, W, 350], fill=(96, 18, 40))
            d.rectangle([0, 1180, W, 1210], fill=(236, 184, 70))
            d.rectangle([0, 1210, W, H], fill=(150, 98, 62))
            for j, b in enumerate((1210, 1270, 1350, 1450, 1570, 1710)):
                d.rectangle([0, b, W, b + 6], fill=(120, 74, 46))
        elif bg == "dark":
            img = Image.new("RGB", (W, H), (8, 8, 18))
        else:
            raise SystemExit(f"unknown bg {bg}")
    _bg[key] = img
    return img


# ---------------------------------------------------------------- characters
def hat(d, kind, x, ht, hw, u):
    top = ht
    if kind == "bowler":  # high round hat with a yellow band
        for a, b, c in ((.34, 92, 78), (.46, 80, 60), (.52, 62, -4)):
            d.rectangle([x - hw * a, top - b * u, x + hw * a, top - c * u], fill=(44, 46, 74))
        d.rectangle([x - hw * .52, top - 18 * u, x + hw * .52, top - 2 * u], fill=(236, 180, 60))
        d.rectangle([x - hw * .74, top - 2 * u, x + hw * .74, top + 14 * u], fill=(44, 46, 74))
        d.rectangle([x - hw * .36, top - 66 * u, x - hw * .24, top - 34 * u], fill=(82, 86, 124))
        return
    if kind == "chef":
        d.rectangle([x - hw * .5, top - 30 * u, x + hw * .5, top + 14 * u], fill=(250, 250, 250))
        d.rectangle([x - hw * .62, top - 78 * u, x + hw * .62, top - 28 * u], fill=(250, 250, 250))
        d.rectangle([x - hw * .5, top - 2 * u, x + hw * .5, top + 4 * u], fill=(205, 210, 225))
    elif kind == "mail":
        d.rectangle([x - hw * .52, top - 34 * u, x + hw * .52, top + 12 * u], fill=(50, 90, 190))
        d.rectangle([x - hw * .62, top + 6 * u, x + hw * .62, top + 18 * u], fill=(30, 50, 120))
        d.rectangle([x - 14 * u, top - 24 * u, x + 14 * u, top - 4 * u], fill=YELLOW)
    elif kind == "fedora":
        d.rectangle([x - hw * .45, top - 44 * u, x + hw * .45, top + 6 * u], fill=(176, 128, 74))
        d.rectangle([x - hw * .45, top - 12 * u, x + hw * .45, top + 2 * u], fill=(90, 56, 34))
        d.rectangle([x - hw * .76, top + 2 * u, x + hw * .76, top + 16 * u], fill=(176, 128, 74))
    elif kind == "top":
        d.rectangle([x - hw * .4, top - 90 * u, x + hw * .4, top + 4 * u], fill=(36, 34, 54))
        d.rectangle([x - hw * .4, top - 22 * u, x + hw * .4, top - 4 * u], fill=(200, 50, 60))
        d.rectangle([x - hw * .68, top, x + hw * .68, top + 14 * u], fill=(36, 34, 54))
    elif kind == "bucket":
        d.rectangle([x - hw * .45, top - 40 * u, x + hw * .45, top + 4 * u], fill=(112, 140, 84))
        d.rectangle([x - hw * .66, top - 2 * u, x + hw * .66, top + 18 * u], fill=(92, 118, 68))
    elif kind == "beanie":
        d.rectangle([x - hw * .52, top - 36 * u, x + hw * .52, top + 18 * u], fill=(210, 70, 80))
        d.rectangle([x - hw * .52, top + 2 * u, x + hw * .52, top + 18 * u], fill=(245, 245, 245))
        d.rectangle([x - 14 * u, top - 60 * u, x + 14 * u, top - 34 * u], fill=(245, 245, 245))
    elif kind == "guard":
        d.rectangle([x - hw * .54, top - 36 * u, x + hw * .54, top + 10 * u], fill=(44, 48, 74))
        d.rectangle([x - hw * .62, top + 4 * u, x + hw * .62, top + 16 * u], fill=(20, 22, 40))
        d.rectangle([x - 12 * u, top - 28 * u, x + 12 * u, top - 6 * u], fill=(220, 224, 236))
    elif kind == "crown":
        sprite(d, x, top - 18 * u, "crown", px=max(4, int(hw / 11)))
    elif kind == "bun":
        d.rectangle([x - 30 * u, top - 40 * u, x + 30 * u, top + 6 * u], fill=(120, 120, 134))
        d.rectangle([x - hw * .5, top, x + hw * .5, top + 24 * u], fill=(120, 120, 134))
    elif kind == "pirate":
        d.rectangle([x - hw * .74, top - 22 * u, x + hw * .74, top + 12 * u], fill=(34, 32, 48))
        d.rectangle([x - hw * .5, top - 48 * u, x + hw * .5, top - 18 * u], fill=(34, 32, 48))
        d.rectangle([x - hw * .74, top + 6 * u, x + hw * .74, top + 13 * u], fill=(214, 54, 54))
        d.rectangle([x - 13 * u, top - 38 * u, x + 13 * u, top - 16 * u], fill=(245, 245, 245))
        d.rectangle([x - 7 * u, top - 16 * u, x + 7 * u, top - 8 * u], fill=(245, 245, 245))
    elif kind == "wizard":
        for i, w in enumerate((.5, .38, .26, .14)):
            d.rectangle([x - hw * w, top - (i + 1) * 30 * u, x + hw * w, top - i * 30 * u + 1], fill=(66, 84, 180))
        for a, b in ((-18, 20), (12, 48), (-4, 78)):
            d.rectangle([x + (a - 5) * u, top - (b + 5) * u, x + (a + 5) * u, top - (b - 5) * u], fill=(240, 244, 255))
        d.rectangle([x - hw * .7, top - 2 * u, x + hw * .7, top + 12 * u], fill=(50, 64, 146))
    elif kind == "helmet":  # astronaut, open visor
        d.rectangle([x - hw * .66, top - 26 * u, x + hw * .66, top + hw * 1.04], outline=(226, 230, 242), width=max(4, int(17 * u)))
        d.rectangle([x + hw * .4, top - 62 * u, x + hw * .4 + 7 * u, top - 24 * u], fill=(160, 165, 185))
        d.rectangle([x + hw * .4 - 6 * u, top - 74 * u, x + hw * .4 + 13 * u, top - 56 * u], fill=(214, 54, 54))
    elif kind == "straw":
        d.rectangle([x - hw * .42, top - 42 * u, x + hw * .42, top + 4 * u], fill=(226, 200, 140))
        d.rectangle([x - hw * .42, top - 14 * u, x + hw * .42, top - 2 * u], fill=(90, 140, 90))
        d.rectangle([x - hw * .86, top - 2 * u, x + hw * .86, top + 12 * u], fill=(226, 200, 140))
    elif kind == "clown":  # green curls, tiny hat and a red nose
        for sx in (-1, 1):
            d.rectangle([x + sx * hw * .62 - 26 * u, top - 14 * u, x + sx * hw * .62 + 26 * u, top + 52 * u], fill=(84, 190, 100))
            d.rectangle([x + sx * hw * .62 - 14 * u, top - 30 * u, x + sx * hw * .62 + 14 * u, top + 66 * u], fill=(84, 190, 100))
        d.rectangle([x - 26 * u, top - 46 * u, x + 26 * u, top + 2 * u], fill=(130, 90, 190))
        d.rectangle([x - 42 * u, top - 4 * u, x + 42 * u, top + 6 * u], fill=(130, 90, 190))
        d.rectangle([x - 13 * u, top + hw * .52, x + 13 * u, top + hw * .52 + 24 * u], fill=(226, 40, 50))
    elif kind == "swim":  # rubber bathing cap with goggles pushed up
        d.rectangle([x - hw * .52, top - 22 * u, x + hw * .52, top + 24 * u], fill=(40, 160, 190))
        d.rectangle([x - hw * .4, top - 36 * u, x + hw * .4, top - 20 * u], fill=(40, 160, 190))
        d.rectangle([x - hw * .52, top - 4 * u, x + hw * .52, top + 6 * u], fill=(30, 30, 50))
        for sx in (-1, 1):
            d.rectangle([x + sx * 24 * u - 18 * u, top - 12 * u, x + sx * 24 * u + 18 * u, top + 14 * u], fill=(250, 220, 90), outline=(30, 30, 50), width=max(3, int(5 * u)))
    elif kind == "alpine":  # green felt hat with a feather
        d.rectangle([x + hw * .22, top - 92 * u, x + hw * .34, top - 10 * u], fill=(245, 245, 245))
        d.rectangle([x + hw * .22, top - 92 * u, x + hw * .34, top - 66 * u], fill=(214, 54, 54))
        d.rectangle([x - hw * .4, top - 48 * u, x + hw * .4, top + 4 * u], fill=(52, 116, 74))
        d.rectangle([x - hw * .4, top - 14 * u, x + hw * .4, top + 2 * u], fill=(226, 190, 90))
        d.rectangle([x - hw * .66, top, x + hw * .66, top + 14 * u], fill=(40, 94, 60))
    elif kind == "hood":  # woollen hood around the head
        d.rectangle([x - hw * .6, top - 26 * u, x + hw * .6, top + 16 * u], fill=(92, 112, 160))
        for sx in (-1, 1):
            d.rectangle([x + sx * hw * .53 - hw * .08, top, x + sx * hw * .53 + hw * .08, top + hw * 1.02], fill=(92, 112, 160))
    elif kind == "cowboy":  # wide brown hat
        d.rectangle([x - hw * .44, top - 58 * u, x + hw * .44, top + 4 * u], fill=(150, 96, 56))
        d.rectangle([x - hw * .44, top - 70 * u, x - hw * .12, top - 56 * u], fill=(150, 96, 56))
        d.rectangle([x + hw * .12, top - 70 * u, x + hw * .44, top - 56 * u], fill=(150, 96, 56))
        d.rectangle([x - hw * .44, top - 14 * u, x + hw * .44, top - 2 * u], fill=(240, 210, 140))
        d.rectangle([x - hw * .9, top - 2 * u, x + hw * .9, top + 12 * u], fill=(150, 96, 56))
        for sx in (-1, 1):
            d.rectangle([x + sx * hw * .87 - hw * .07, top - 18 * u, x + sx * hw * .87 + hw * .07, top + 6 * u], fill=(150, 96, 56))
    elif kind == "diver":  # rubber hood, diving mask pushed up, snorkel
        d.rectangle([x - hw * .54, top - 26 * u, x + hw * .54, top + 20 * u], fill=(34, 40, 62))
        d.rectangle([x - 50 * u, top - 52 * u, x + 50 * u, top + 8 * u], fill=(150, 220, 236), outline=(250, 200, 50), width=max(4, int(9 * u)))
        d.rectangle([x + hw * .56, top - 100 * u, x + hw * .56 + 14 * u, top + 60 * u], fill=(250, 200, 50))
        d.rectangle([x + hw * .56, top - 100 * u, x + hw * .56 + 14 * u, top - 80 * u], fill=(226, 60, 60))
    elif kind in ("viking", "viking_short"):  # iron helmet with long or short horns
        for sx in (-1, 1):
            if kind == "viking":
                q = ((.42, .86, -4, 26), (.68, .94, -58, 26), (.80, 1.02, -108, -50))
            else:
                q = ((.42, .72, -4, 24), (.58, .76, -30, 24))
            for i, (a, b, e, f) in enumerate(q):
                d.rectangle([min(x + sx * hw * a, x + sx * hw * b), top + e * u, max(x + sx * hw * a, x + sx * hw * b), top + f * u], fill=(250, 240, 214) if i < len(q) - 1 else (226, 204, 160))
        d.rectangle([x - hw * .4, top - 42 * u, x + hw * .4, top - 18 * u], fill=(160, 165, 185))
        d.rectangle([x - hw * .54, top - 22 * u, x + hw * .54, top + 20 * u], fill=(160, 165, 185))
        d.rectangle([x - hw * .54, top + 6 * u, x + hw * .54, top + 20 * u], fill=(206, 150, 60))
        d.rectangle([x - 8 * u, top - 42 * u, x + 8 * u, top + 20 * u], fill=(206, 150, 60))
    elif kind == "foil":  # pointed hat made of kitchen foil
        for i, w in enumerate((.58, .44, .30, .15)):
            d.rectangle([x - hw * w, top + 10 * u - (i + 1) * 25 * u, x + hw * w, top + 10 * u - i * 25 * u + 1], fill=((206, 212, 228), (176, 184, 206))[i % 2])
            d.rectangle([x - hw * w * .6, top - 4 * u - i * 25 * u, x - hw * w * .1, top + 2 * u - i * 25 * u], fill=(244, 248, 255))
    elif kind == "cozy":  # knitted tea cozy with a pompom
        for i, (w, c) in enumerate(((.60, (236, 120, 90)), (.56, (250, 236, 206)), (.46, (236, 120, 90)), (.30, (250, 236, 206)))):
            d.rectangle([x - hw * w, top + 14 * u - (i + 1) * 20 * u, x + hw * w, top + 14 * u - i * 20 * u + 1], fill=c)
        d.rectangle([x - 15 * u, top - 90 * u, x + 15 * u, top - 64 * u], fill=(90, 170, 170))
    elif kind == "conductor":  # high red cap with a gold band and a black peak
        d.rectangle([x - hw * .5, top - 58 * u, x + hw * .5, top + 6 * u], fill=(196, 44, 54))
        d.rectangle([x - hw * .5, top - 20 * u, x + hw * .5, top - 4 * u], fill=(250, 206, 80))
        d.rectangle([x - hw * .6, top + 2 * u, x + hw * .6, top + 15 * u], fill=(30, 30, 46))
    elif kind == "aviator":  # leather flying cap with goggles pushed up
        d.rectangle([x - hw * .54, top - 26 * u, x + hw * .54, top + 26 * u], fill=(124, 78, 48))
        for sx in (-1, 1):
            d.rectangle([min(x + sx * hw * .42, x + sx * hw * .58), top, max(x + sx * hw * .42, x + sx * hw * .58), top + hw * .86], fill=(124, 78, 48))
            d.rectangle([x + sx * 25 * u - 21 * u, top - 16 * u, x + sx * 25 * u + 21 * u, top + 16 * u], fill=(170, 226, 240), outline=(60, 44, 40), width=max(3, int(5 * u)))
        d.rectangle([x - hw * .54, top - 4 * u, x - 46 * u, top + 6 * u], fill=(60, 44, 40))
        d.rectangle([x + 46 * u, top - 4 * u, x + hw * .54, top + 6 * u], fill=(60, 44, 40))
    elif kind == "nightcap":  # striped, the tip hangs down on the right with a pompom
        for i, w in enumerate((.54, .5, .42, .32)):
            d.rectangle([x - hw * w, top + 14 * u - (i + 1) * 20 * u, x + hw * w, top + 14 * u - i * 20 * u + 1], fill=((250, 250, 250), (110, 150, 226))[i % 2])
        d.rectangle([x + hw * .2, top - 66 * u, x + hw * .72, top - 46 * u], fill=(110, 150, 226))
        d.rectangle([x + hw * .56, top - 50 * u, x + hw * .78, top + 16 * u], fill=(110, 150, 226))
        d.rectangle([x + hw * .5, top + 12 * u, x + hw * .84, top + 40 * u], fill=(250, 250, 250))
    elif kind == "lemon":  # very wide yellow hat with a flat white crown
        d.rectangle([x - hw * .4, top - 34 * u, x + hw * .4, top + 4 * u], fill=(250, 250, 250))
        d.rectangle([x - hw * .4, top - 10 * u, x + hw * .4, top], fill=(214, 218, 230))
        d.rectangle([x - hw * 1.0, top - 2 * u, x + hw * 1.0, top + 14 * u], fill=(255, 206, 40))
    elif kind == "updo":  # tall blond hair
        for w, a, b in ((.58, -10, 30), (.56, -44, -8), (.42, -70, -42)):
            d.rectangle([x - hw * w, top + a * u, x + hw * w, top + b * u], fill=(255, 206, 40))
        d.rectangle([x - hw * .4, top - 14 * u, x + hw * .4, top - 7 * u], fill=(236, 172, 24))
        d.rectangle([x - hw * .3, top - 48 * u, x + hw * .3, top - 41 * u], fill=(236, 172, 24))
    elif kind == "beret":  # flat dark blue beret that hangs over to the left
        d.rectangle([x - hw * .68, top - 34 * u, x + hw * .46, top + 2 * u], fill=(44, 52, 120))
        d.rectangle([x - hw * .5, top - 46 * u, x + hw * .3, top - 30 * u], fill=(44, 52, 120))
        d.rectangle([x - 9 * u, top - 60 * u, x + 5 * u, top - 42 * u], fill=(44, 52, 120))
        d.rectangle([x - hw * .5, top - 2 * u, x + hw * .5, top + 14 * u], fill=(30, 36, 90))
    elif kind == "long":
        d.rectangle([x - hw * .62, top - 8 * u, x + hw * .62, top + 24 * u], fill=(150, 70, 40))
        d.rectangle([x - hw * .62, top, x - hw * .46, top + hw * 1.05], fill=(150, 70, 40))
        d.rectangle([x + hw * .46, top, x + hw * .62, top + hw * 1.05], fill=(150, 70, 40))


def party_hat(d, x, ht, hw, u):
    """pointed paper hat with stripes and a pompom"""
    for i in range(6):
        a = hw * (.42 - .07 * i)
        d.rectangle([x - a, ht - (i + 1) * 17 * u, x + a, ht - i * 17 * u + 2 * u], fill=(250, 206, 70) if i % 2 else (236, 92, 140))
    d.rectangle([x - 13 * u, ht - 124 * u, x + 13 * u, ht - 100 * u], fill=(250, 250, 250))


def bubble(d, x, y, text, size=42):
    lines = text.split("\n")
    f = font(size)
    lh = size + 10
    tw = max(d.textlength(l, font=f) for l in lines)
    bx = min(max(x, tw / 2 + 50), W - tw / 2 - 50)
    x0, x1 = bx - tw / 2 - 26, bx + tw / 2 + 26
    top = y - lh * len(lines) - 36
    d.rounded_rectangle([x0, top, x1, y], radius=26, fill=(255, 255, 255), outline=INK, width=6)
    d.polygon([(x - 16, y - 4), (x + 16, y - 4), (x, y + 30)], fill=(255, 255, 255))
    d.line([(x - 16, y - 2), (x, y + 30), (x + 16, y - 2)], fill=INK, width=6)
    for i, l in enumerate(lines):
        d.text((bx - d.textlength(l, font=f) / 2, top + 12 + i * lh), l, font=f, fill=INK)


DIGITS = {"1": [".#.", ".#.", ".#.", ".#.", ".#."], "2": ["###", "..#", "###", "#..", "###"], "5": ["###", "#..", "###", "..#", "###"],
          "0": ["###", "#.#", "#.#", "#.#", "###"], "8": ["###", "#.#", "###", "#.#", "###"]}


def bib(d, x, y, num, px):
    """race number in block digits: 2 and 5 are exact mirror images; x, y is the centre"""
    w = (len(num) * 4 - 1) * px
    d.rectangle([x - w / 2 - 1.6 * px, y - 4 * px, x + w / 2 + 1.6 * px, y + 4 * px], fill=(250, 250, 250), outline=INK, width=max(3, int(px / 3)))
    for i, ch in enumerate(num):
        for j, row in enumerate(DIGITS[ch]):
            for k, v in enumerate(row):
                if v == "#":
                    a, b = x - w / 2 + (i * 4 + k) * px, y + (j - 2.5) * px
                    d.rectangle([a, b, a + px, b + px], fill=(200, 40, 50))


def sunglasses(d, x, y, u, dash=False):
    """two big squares, a bridge and two arms; same shape as the pale mark burn = "glasses" """
    if dash:
        for q in (-56, 8):
            dashed(d, [(x + q * u, y - 27 * u), (x + (q + 48) * u, y - 27 * u), (x + (q + 48) * u, y + 27 * u), (x + q * u, y + 27 * u)], fill=(200, 80, 40), dash=16)
        return
    for q in ((-56, -27, -8, 27), (8, -27, 56, 27), (-8, -13, 8, -1), (-69, -13, -56, -1), (56, -13, 69, -1)):
        d.rectangle([x + q[0] * u, y + q[1] * u, x + q[2] * u, y + q[3] * u], fill=(24, 24, 44))
    for q in (-46, 18):
        d.rectangle([x + q * u, y - 18 * u, x + (q + 12) * u, y - 8 * u], fill=(130, 150, 210))


def sun(d, x, y, s, t, glasses=False):
    """the sun with a face, s = size; glasses True, False or "dashed" """
    u = s / 138
    for i in range(12):
        a = i * math.pi / 6 + t * .25
        r0, r1 = s * .8, s * (.98 + .05 * math.sin(t * 5 + i))
        d.line([x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a)], fill=(255, 196, 40), width=int(s * .09))
    d.rectangle([x - s * .5, y - s * .6, x + s * .5, y + s * .6], fill=(255, 214, 50))
    d.rectangle([x - s * .6, y - s * .5, x + s * .6, y + s * .5], fill=(255, 214, 50))
    ey = y - s * .1
    if glasses is True:
        sunglasses(d, x, ey, u)
        d.rectangle([x - s * .2, y + s * .28, x + s * .2, y + s * .34], fill=(150, 70, 20))
        d.rectangle([x + s * .2, y + s * .22, x + s * .26, y + s * .3], fill=(150, 70, 20))
        return
    for sx in (-1, 1):  # squinting eyes, angry brows
        d.rectangle([x + sx * 32 * u - 12 * u, ey - 4 * u, x + sx * 32 * u + 12 * u, ey + 5 * u], fill=INK)
        d.line([x + sx * 46 * u, ey - 22 * u, x + sx * 16 * u, ey - 10 * u], fill=INK, width=int(7 * u))
    if glasses == "dashed":
        sunglasses(d, x, ey, u, True)
    d.rectangle([x - s * .16, y + s * .26, x + s * .16, y + s * .33], fill=(150, 70, 20))


def character(d, c, t, wall=False):
    x = c.get("x", .5) * W
    s = c.get("scale", 1.5)
    u = s / 1.5
    color = tuple(c.get("color", [200, 80, 80]))
    emote = c.get("emote", "idle")
    bob = 0 if c.get("still") or c.get("wax") else math.sin(t * 6 + x * .01) * 5 * u
    foot = c.get("y", FOOT) + bob
    lw, lh, bw, bh, hw = 38 * s, 80 * s, 96 * s, 130 * s, 92 * s
    top = foot - lh - bh
    ht = top - hw
    ah = 30 * s
    skin = (226, 98, 84) if c.get("burn") else tuple(c.get("skin", SKIN))  # burn = sunburned
    if c.get("shadow"):  # shadow on the wall behind: "human" or "goat"
        sh = (138, 146, 172)
        ox, oy = 62 * u, -46 * u
        d.rectangle([x - bw / 2 - ah + ox, top + oy, x + bw / 2 + ah + ox, foot - lh], fill=sh)
        d.rectangle([x - hw / 2 + ox, ht + oy, x + hw / 2 + ox, top + oy + 4], fill=sh)
        if c["shadow"] == "goat":
            for sx in (-1, 1):
                a = x + ox + sx * hw * .3
                d.rectangle([a - 11 * u, ht + oy - 92 * u, a + 11 * u, ht + oy], fill=sh)
                b = a + sx * 20 * u
                d.rectangle([b - 11 * u, ht + oy - 116 * u, b + 11 * u, ht + oy - 74 * u], fill=sh)
                e = x + ox + sx * (hw / 2 + 24 * u)
                d.rectangle([e - 26 * u, ht + oy + 34 * u, e + 26 * u, ht + oy + 60 * u], fill=sh)
        elif c.get("hat"):
            d.rectangle([x - hw * .5 + ox, ht + oy - 44 * u, x + hw * .5 + ox, ht + oy + 4], fill=sh)
    # legs and shoes
    pants = tuple(c.get("pants", [74, 82, 150]))
    shoes = c.get("shoes", [[44, 40, 60], [44, 40, 60]])
    for side, (a, b) in enumerate([(x - lw - 2, x - 2), (x + 2, x + lw + 2)]):
        d.rectangle([a, foot - lh, b, foot], fill=pants)
        if shoes[side]:
            d.rectangle([a - (6 * u if side == 0 else 0), foot - 24 * u, b + (6 * u if side else 0), foot], fill=tuple(shoes[side]))
        else:
            d.rectangle([a, foot - 22 * u, b, foot], fill=skin)
    if c.get("bag"):  # backpack behind right shoulder; bag = "plain" or "moon"
        bx = x + bw / 2 + ah
        if c["bag"] == "moon":
            d.rectangle([bx - 4 * u, top - 34 * u, bx + 48 * u, top + 30 * u], fill=(255, 236, 160))
            d.rectangle([bx + 10 * u, top - 20 * u, bx + 24 * u, top - 8 * u], fill=(230, 208, 130))
        d.rectangle([bx - 6 * u, top + 6 * u, bx + 62 * u, top + 130 * u], fill=(120, 76, 50))
        d.rectangle([bx + 6 * u, top + 60 * u, bx + 50 * u, top + 110 * u], fill=(94, 58, 38))
    if c.get("boxers"):  # white shorts with red dots
        d.rectangle([x - lw - 8 * u, foot - lh, x + lw + 8 * u, foot - lh * .5], fill=(250, 250, 250), outline=INK, width=max(3, int(4 * u)))
        for a, b in ((-.6, .86), (-.15, .68), (.3, .86), (.72, .66)):
            d.rectangle([x + a * lw - 6 * u, foot - lh * b - 6 * u, x + a * lw + 6 * u, foot - lh * b + 6 * u], fill=(226, 60, 70))
    d.rectangle([x - bw / 2, top, x + bw / 2, top + bh], fill=color)
    if c.get("stripes"):  # striped shirt, colour
        for i in range(1, 6, 2):
            d.rectangle([x - bw / 2, top + bh * i / 6, x + bw / 2, top + bh * (i + 1) / 6], fill=tuple(c["stripes"]))
    if c.get("coat"):  # trench coat
        d.rectangle([x - bw / 2, top + bh, x + bw / 2, top + bh + 34 * u], fill=color)
        dk = tuple(max(0, v - 40) for v in color)
        d.rectangle([x - 5 * u, top, x + 5 * u, top + bh + 34 * u], fill=dk)
        d.rectangle([x - bw / 2, top + bh * .6, x + bw / 2, top + bh * .7], fill=dk)
    if c.get("apron"):
        d.rectangle([x - bw * .32, top + 36 * u, x + bw * .32, top + bh], fill=(250, 250, 250))
    if c.get("medal"):
        d.rectangle([x - bw * .36, top + 30 * u, x - bw * .18, top + 56 * u], fill=YELLOW)
    # arms
    al = 100 * s
    L, Rr = x - bw / 2 - ah, x + bw / 2
    if emote == "shock":
        up = 20 * math.sin(t * 14)
        d.rectangle([L, top - 60 * u + up, L + ah, top + 30 * u], fill=color)
        d.rectangle([Rr, top - 60 * u - up, Rr + ah, top + 30 * u], fill=color)
    elif emote == "arrest":
        d.rectangle([L, top - 110 * u, L + ah, top + 30 * u], fill=color)
        d.rectangle([Rr, top - 110 * u, Rr + ah, top + 30 * u], fill=color)
    elif emote == "point":
        d.rectangle([L, top, L + ah, top + al], fill=color)
        d.rectangle([Rr, top + 10 * u, Rr + al * .95, top + 10 * u + ah], fill=color)
        d.rectangle([Rr + al * .95, top + 14 * u, Rr + al * 1.15, top + 36 * u], fill=skin)
    elif emote == "hold":  # flat hand to the right, toy = a tiny leaning tower stands on it and moves with the person
        d.rectangle([L, top, L + ah, top + al], fill=color)
        d.rectangle([Rr, top + 10 * u, Rr + al * .85, top + 10 * u + ah], fill=color)
        d.rectangle([Rr + al * .85, top + 18 * u, Rr + al * 1.3, top + 38 * u], fill=skin)
        if c.get("toy"):
            leaning_tower(d, Rr + al * 1.05, top + 18 * u, 333 * s)
    elif emote == "shake":  # right hand holds something up and shakes it, see the prop shaker, lift = offset of the hand
        q = c.get("lift", 0)
        d.rectangle([L, top, L + ah, top + al], fill=color)
        d.rectangle([L, top + al, L + ah, top + al + 22 * u], fill=skin)
        d.polygon([(Rr, top + 4 * u), (Rr + al * .72, top - 24 * u + q), (Rr + al * .72, top - 24 * u + ah + q), (Rr, top + 4 * u + ah)], fill=color)
        d.rectangle([Rr + al * .72, top - 26 * u + q, Rr + al * .72 + 30 * u, top + 24 * u + q], fill=skin)
    elif emote == "point_left":
        d.rectangle([Rr, top, Rr + ah, top + al], fill=color)
        d.rectangle([L + ah - al * .95, top + 10 * u, L + ah, top + 10 * u + ah], fill=color)
        d.rectangle([L + ah - al * 1.15, top + 14 * u, L + ah - al * .95, top + 36 * u], fill=skin)
    else:
        d.rectangle([L, top, L + ah, top + al], fill=color)
        d.rectangle([Rr, top, Rr + ah, top + al], fill=color)
        d.rectangle([L, top + al, L + ah, top + al + 22 * u], fill=skin)
        d.rectangle([Rr, top + al, Rr + ah, top + al + 22 * u], fill=skin)
    if c.get("tied"):  # tied to the ground with a rope over the shoes and two pegs
        for sx in (-1, 1):
            a = x + sx * (lw + 62 * u)
            d.line([x + sx * lw, foot - 34 * u, a, foot + 4 * u], fill=(246, 226, 170), width=int(12 * u))
            d.rectangle([a - 9 * u, foot - 22 * u, a + 9 * u, foot + 26 * u], fill=(110, 72, 44), outline=INK, width=max(2, int(3 * u)))
        d.rectangle([x - lw - 10 * u, foot - 42 * u, x + lw + 10 * u, foot - 28 * u], fill=(246, 226, 170))
    # head
    d.rectangle([x - hw / 2, ht, x + hw / 2, top], fill=skin)
    d.rectangle([x - hw / 2, ht, x + hw / 2, ht + 22 * u], fill=tuple(c.get("hair", [70, 50, 40])))
    ey = ht + hw * .42
    # pale mark in the sunburn: "glasses" (two squares, bridge, arms), "mask" (one window) or "bandana" (mouth and chin)
    for q in {"glasses": [(-56, -18, -8, 36), (8, -18, 56, 36), (-8, -4, 8, 8), (-69, -4, -56, 8), (56, -4, 69, 8)],
              "mask": [(-50, -20, 50, 36)], "bandana": [(-69, 26, 69, 80)]}.get(c.get("burn"), []):
        d.rectangle([x + q[0] * u, ey + q[1] * u, x + q[2] * u, ey + q[3] * u], fill=SKIN)
    if c.get("braids"):  # two stiff braids that stick out sideways, colour
        cb = tuple(c["braids"])
        for sx in (-1, 1):
            for i, (a, b, e, f, col) in enumerate(((.46, .74, .30, .56, cb), (.70, .98, .36, .62, tuple(max(0, v - 26) for v in cb)), (.94, 1.18, .44, .70, cb),
                                                  (1.14, 1.23, .48, .72, (214, 54, 54)), (1.20, 1.40, .42, .80, cb))):
                d.rectangle([min(x + sx * hw * a, x + sx * hw * b), ht + hw * e, max(x + sx * hw * a, x + sx * hw * b), ht + hw * f], fill=col)
    if c.get("fur"):  # fur collar
        d.rectangle([x - bw * .56, top - 4 * u, x + bw * .56, top + 30 * u], fill=tuple(c["fur"]))
        for i in range(6):
            a = x - bw * .56 + i * bw * 1.12 / 6
            d.rectangle([a + 4 * u, top + 28 * u, a + bw * .13, top + 42 * u], fill=tuple(c["fur"]))
    if c.get("scarf"):  # bandana around the neck
        d.rectangle([x - hw * .5, top - 6 * u, x + hw * .5, top + 20 * u], fill=tuple(c["scarf"]))
        d.polygon([(x - 44 * u, top + 18 * u), (x + 44 * u, top + 18 * u), (x, top + 62 * u)], fill=tuple(c["scarf"]))
    if c.get("tie"):  # shirt and tie
        d.polygon([(x - 34 * u, top), (x + 34 * u, top), (x, top + 66 * u)], fill=(250, 250, 250))
        d.rectangle([x - 9 * u, top, x + 9 * u, top + 72 * u], fill=tuple(c["tie"]))
    if c.get("ruff"):  # huge pleated collar, wider than the shoulders, colour
        for i in range(13):
            a = x - hw * 1.18 + i * hw * 2.36 / 13
            o = (6 if i % 2 else 0) * u
            d.rectangle([a, top - 20 * u + o, a + hw * 2.36 / 13, top + 30 * u + o], fill=tuple(c["ruff"]) if i % 2 else tuple(max(0, v - 28) for v in c["ruff"]))
    if c.get("egg"):  # fried egg printed on the apron
        ex, ey2 = x, top + 166 * u
        d.ellipse([ex - 42 * u, ey2 - 24 * u, ex + 42 * u, ey2 + 26 * u], fill=(222, 228, 240))
        d.ellipse([ex - 17 * u, ey2 - 15 * u, ex + 17 * u, ey2 + 17 * u], fill=(255, 206, 40))
    look = c.get("look", 0) * 7 * u
    if c.get("follow"):  # the eyes follow a swinging sprite
        look = c["follow"] * 7 * u * math.sin(t * SWING)
    blink = (t * .9 + x * .013) % 3.1 < .12 and not c.get("wax")
    for ex in (-.22, .12):
        a = x + ex * hw + look
        if blink:
            d.rectangle([a, ey + 8 * u, a + 13 * u, ey + 12 * u], fill=(30, 30, 50))
        else:
            d.rectangle([a, ey, a + 13 * u, ey + 18 * u], fill=(30, 30, 50))
    if c.get("glasses"):
        for ex in (-.22, .12):
            a = x + ex * hw
            d.rectangle([a - 12 * u, ey - 10 * u, a + 26 * u, ey + 28 * u], outline=(30, 30, 50), width=max(3, int(5 * u)))
        d.rectangle([x - .22 * hw + 26 * u, ey + 4 * u, x + .12 * hw - 12 * u, ey + 9 * u], fill=(30, 30, 50))
    if c.get("monocle"):
        a = x + (-.22 if c["monocle"] == "left" else .12) * hw
        d.rectangle([a - 14 * u, ey - 12 * u, a + 28 * u, ey + 30 * u], outline=(226, 170, 20), width=max(4, int(8 * u)))
        cx = a - 14 * u if c["monocle"] == "left" else a + 24 * u
        d.rectangle([cx, ey + 30 * u, cx + 5 * u, top + 24 * u], fill=(226, 170, 20))
    if c.get("shades"):  # the sun's sunglasses on a person
        sunglasses(d, x, ey + 9 * u, u * 1.02)
    if c.get("alien"):  # big black eyes and two feelers
        for sx in (-1, 1):
            a = x + sx * hw * .24 + look
            q = 3 * u if blink else 20 * u
            d.ellipse([a - 19 * u, ey + 8 * u - q, a + 19 * u, ey + 8 * u + q], fill=(24, 22, 44))
            if not blink:
                d.rectangle([a - 9 * u, ey - 4 * u, a - 1 * u, ey + 4 * u], fill=(250, 250, 255))
            b = x + sx * hw * .28
            d.rectangle([b - 4 * u, ht - 44 * u, b + 4 * u, ht], fill=skin)
            d.rectangle([b - 11 * u, ht - 62 * u, b + 11 * u, ht - 40 * u], fill=YELLOW)
    my = ht + hw * .72
    if c.get("beard"):
        d.rectangle([x - hw * .5, my - 12 * u, x + hw * .5, top + 16 * u], fill=tuple(c["beard"]))
    if c.get("mustache"):
        d.rectangle([x - 34 * u, my - 14 * u, x + 34 * u, my - 2 * u], fill=(70, 50, 40))
    if emote == "talk" or c.get("speak"):
        o = 6 + 10 * abs(math.sin(t * 12))
        d.rectangle([x - 14 * u, my, x + 14 * u, my + o * u], fill=(120, 30, 40))
    elif emote in ("shock", "arrest"):
        d.rectangle([x - 12 * u, my - 2 * u, x + 12 * u, my + 22 * u], fill=(120, 30, 40))
    elif emote == "smile":
        d.rectangle([x - 26 * u, my, x + 26 * u, my + 9 * u], fill=(120, 30, 40))
        d.rectangle([x - 34 * u, my - 8 * u, x - 24 * u, my + 2 * u], fill=(120, 30, 40))
        d.rectangle([x + 24 * u, my - 8 * u, x + 34 * u, my + 2 * u], fill=(120, 30, 40))
    else:
        d.rectangle([x - 14 * u, my + 4 * u, x + 14 * u, my + 10 * u], fill=(120, 30, 40))
    if c.get("sweat"):
        dy = (t * 60) % 40
        d.rectangle([x + hw * .36, ht + 30 * u + dy, x + hw * .36 + 12 * u, ht + 50 * u + dy], fill=(110, 190, 250))
    if c.get("hat"):
        if c["hat"] == "party":
            party_hat(d, x, ht, hw, u)
        else:
            hat(d, c["hat"], x, ht, hw, u)
    if c.get("tag"):  # line-up placard
        f = font(int(c.get("tag_size", 34) * u))
        tw = d.textlength(c["tag"], font=f)
        pw = max(tw / 2 + 16 * u, 84 * u)
        py = top + 74 * u
        d.rectangle([x - pw, py, x + pw, py + 62 * u], fill=(250, 250, 250), outline=INK, width=max(3, int(6 * u)))
        d.text((x - tw / 2, py + 31 * u), c["tag"], font=f, fill=INK, anchor="lm")
    if c.get("bib"):  # race number on the chest
        bib(d, x, top + 88 * u, c["bib"], 14 * u)
    if c.get("wrapped"):  # a stolen banner around the head, only the eyes are free
        d.rectangle([x - hw * .62, ht - 46 * u, x + hw * .62, top + 26 * u], fill=(250, 250, 250), outline=INK, width=max(3, int(5 * u)))
        cell = hw * 1.24 / 8
        for yy in (ht - 42 * u, top - 2 * u):
            for i in range(8):
                for j in range(2):
                    if (i + j) % 2:
                        a = x - hw * .62 + i * cell
                        d.rectangle([a, yy + j * 12 * u, a + cell, yy + (j + 1) * 12 * u], fill=INK)
        d.rectangle([x - hw * .4, ey - 12 * u, x + hw * .4, ey + 30 * u], fill=skin)
        for ex in (-.22, .12):
            d.rectangle([x + ex * hw, ey, x + ex * hw + 13 * u, ey + 18 * u], fill=(30, 30, 50))
    if c.get("bubble"):
        extra = {"chef": 78, "top": 90, "fedora": 44, "mail": 34, "bucket": 40, "beanie": 60, "guard": 36, "crown": 60, "bun": 40}
        bubble(d, x, ht - (extra.get(c.get("hat"), 0) + 44) * u, c["bubble"], c.get("bubble_size", 42))


def deputy_goat(d, x, t, chew=False, still=False):
    """Deputy Goat: the goat with hat and star badge."""
    tt = 0 if still else t
    R.goat(d, x, tt)
    b = abs(math.sin(tt * 7 + x)) * 10
    d.rectangle([x + 34, 1062 - b, x + 102, 1082 - b], fill=(176, 128, 74))
    d.rectangle([x + 46, 1034 - b, x + 90, 1064 - b], fill=(176, 128, 74))
    d.rectangle([x - 14, 1160 - b, x + 22, 1196 - b], fill=YELLOW)
    d.rectangle([x - 4, 1150 - b, x + 12, 1206 - b], fill=YELLOW)
    if chew:
        o = 6 + 8 * abs(math.sin(t * 16))
        d.rectangle([x + 84, 1140 - b, x + 104, 1140 - b + o], fill=(120, 30, 40))


def lifted_goat(d, p, x, t):
    """Deputy Goat standing lift pixels higher (on a podium)"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    deputy_goat(ImageDraw.Draw(lay), x, t, p.get("chew", False), p.get("still", False))
    d._image.paste(lay, (0, -int(p["lift"])), lay)


FRIDGE = [(232, 96, 88), (250, 206, 90), (120, 196, 150), (244, 244, 246), (112, 176, 232), (244, 156, 80), (164, 128, 212), (244, 160, 190)]
_falls = {}


def without_yellow(c):
    """the same colour after all yellow is gone: green turns blue, orange turns red, yellow turns white"""
    w, v = min(c), max(c)
    r, g, b = (q - w for q in c)
    y = min(r, g)
    r, g = r - y, g - y
    if b and g:
        b, g = b / 2, g / 2
    y, b, m = y + g, b + g, v - w
    k = max(r, y, b)
    if not k:
        return tuple(int(q) for q in c)
    if y < 1:  # red, violet and blue have no yellow inside
        return tuple(int(q) for q in c)
    r, b = max(0, (r / k - .3) / .7), b / k
    return tuple(int(q) for q in (v - m * b * (1 - r), v - m * max(r, .62 * b), v - m * r * (1 - b)))


_lut = []


def drain(img, spec, local):
    """scene key no_yellow: true, or {at, time, back} = the yellow leaves (or comes back) from the left to the right"""
    q = spec["no_yellow"]
    if not _lut:
        n = 33
        _lut.append(ImageFilter.Color3DLUT.generate(n, lambda r, g, b: tuple(u / 255 for u in without_yellow((r * 255, g * 255, b * 255)))))
    new = img.filter(_lut[0])
    if q is True:
        img.paste(new)
        return
    a = int(W * min(1, max(0, (local - q.get("at", .5)) / q.get("time", .6))))
    if q.get("back"):
        img.paste(new.crop((a, 0, W, H)), (a, 0))
    else:
        img.paste(new.crop((0, 0, a, H)), (0, 0))
    if 0 < a < W:
        ImageDraw.Draw(img).rectangle([a - 8, 0, a + 8, H], fill=(255, 255, 255))


def highlight(spec, local):
    """colour of the spoken word and the labels: never yellow while the yellow is stolen"""
    q = spec.get("no_yellow")
    if q is True or (q and (local > q.get("at", .5)) != bool(q.get("back"))):
        return (130, 206, 255)
    return YELLOW


def easel(d, x, y, s, green=True):
    """painting of the sea on an easel, y = ground. Drawn in colours without yellow, only the palm tree is green"""
    def r(a, b, c, e, col, o=0):
        d.rectangle([x + a * s, y + b * s, x + c * s, y + e * s], fill=col, outline=INK if o else None, width=max(2, int(o * s)))
    wood = (170, 104, 108)
    for sx in (-1, 1):
        d.line([(x + sx * 60 * s, y - 470 * s), (x + sx * 128 * s, y)], fill=wood, width=int(16 * s))
    r(-150, -196, 150, -178, wood)
    r(-172, -446, 172, -192, (250, 250, 252), 5)
    r(-160, -434, 160, -204, (176, 214, 250))
    r(-160, -330, 160, -204, (74, 130, 214))
    for a, b, w in ((-150, -300, 44), (-60, -318, 30), (10, -286, 50), (-120, -250, 60), (-20, -232, 44), (96, -240, 50), (60, -312, 26)):
        r(a, b, a + w, b + 6, (134, 180, 240))
    r(-146, -410, -84, -392, (250, 250, 255))  # cloud
    r(-130, -422, -100, -400, (250, 250, 255))
    r(-20, -424, 14, -390, (250, 250, 252))  # white sun
    r(-104, -300, -40, -284, (190, 60, 76))  # sailing boat
    r(-76, -364, -72, -300, (90, 60, 74))
    d.polygon([(x - 68 * s, y - 360 * s), (x - 68 * s, y - 306 * s), (x - 32 * s, y - 306 * s)], fill=(250, 250, 252))
    r(72, -276, 142, -262, (164, 166, 184))  # rock with a palm tree
    r(84, -286, 130, -274, (164, 166, 184))
    r(104, -334, 111, -284, (100, 70, 84))
    leaf = (70, 170, 84) if green else without_yellow((70, 170, 84))
    for q in ((92, -346, 124, -334), (78, -340, 94, -326), (122, -340, 138, -326), (74, -328, 82, -314), (134, -328, 142, -314), (100, -352, 116, -344)):
        r(*q, leaf)


def _fridge_poly(px, w, h, side, a):
    """corners of a box that is tipped a radians over its lower corner px, side -1 falls to the left, 1 to the right; y up"""
    c, s = math.cos(a), math.sin(a)
    return [(px + side * (-u * c + v * s), u * s + v * c) for u, v in ((0, 0), (w, 0), (w, h), (0, h))]


def _overlap(p, q):
    """separating axis test for two convex shapes"""
    for a in (p, q):
        for i in range(4):
            nx, ny = a[i][1] - a[i - 1][1], a[i - 1][0] - a[i][0]
            pp, qq = [u * nx + v * ny for u, v in p], [u * nx + v * ny for u, v in q]
            if max(pp) <= min(qq) + 1e-6 or max(qq) <= min(pp) + 1e-6:
                return False
    return True


def fridge_angles(n, split, w, h, pitch):
    """end angles: the first `split` fell to the left, the others to the right, every one leans on the next, the last one lies flat"""
    key = (n, split, w, h, pitch)
    if key not in _falls:
        out = [math.pi / 2] * n
        for side, order in ((-1, range(1, split)), (1, range(n - 2, split - 1, -1))):
            for i in order:
                piv = lambda j: j * pitch + (w if side > 0 else 0)
                other = _fridge_poly(piv(i + side), w, h, side, out[i + side])
                a = 0
                while a < math.pi / 2 and not _overlap(_fridge_poly(piv(i), w, h, side, a), other):
                    a += .01
                out[i] = a
        _falls[key] = out
    return _falls[key]


def fridges(d, p, x, y, local):
    """a row of fridges as dominoes, x = left edge of the first, y = ground"""
    n, w, h, pitch = p.get("n", 8), p.get("w", 62), p.get("h", 170), p.get("pitch", 88)
    split, first = p.get("split"), p.get("first", 0)
    ends = fridge_angles(n, split, w, h, pitch) if split is not None else [0] * n
    k = w / 62
    order = list(range(n)) if split is None else list(range(split)) + list(range(n - 1, split - 1, -1))
    for i in order:
        a, side = ends[i], -1 if split is not None and i < split else 1
        if p.get("fall_at") is not None:  # they fall now, one after the other, starting at the split
            far = split - 1 - i if side < 0 else i - split
            q = min(1, max(0, (local - p["fall_at"] - far * .16) / .4))
            a *= q * q
        px = x + i * pitch + (w if side > 0 else 0)
        c, s = math.cos(a), math.sin(a)
        at = lambda u, v: (px + side * (-u * c + v * s), y - (u * s + v * c))
        box = lambda u0, v0, u1, v1, col, **kw: d.polygon([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], fill=col, **kw)
        col = FRIDGE[(i + first) % len(FRIDGE)]
        dk = tuple(max(0, v - 46) for v in col)
        b = 4 * k
        box(0, 0, w, h, INK)
        box(b, b * 1.6, w - b, h * .62 - b / 2, col)
        box(b, h * .62 + b / 2, w - b, h - b, col)
        box(b, b, w - b, b * 2.6, dk)
        g = (lambda u: u) if side > 0 else (lambda u: w - u)  # the handle is on the left side of every fridge
        for v0, v1 in ((h * .36, h * .56), (h * .68, h * .82)):
            box(g(w - 9 * k), v0, g(w - 17 * k), v1, (70, 74, 96))
        if p.get("phone") == i:
            sprite(d, x + i * pitch + w / 2, y - h - 22 * k, "telephone", max(4, int(5 * k)))
    for q in p.get("marks", []):  # cross on the floor under gap number q[0] (0 = left of the first), colour, line down to y q[2]
        mx = x + q[0] * pitch - (pitch - w) / 2
        for sx in (-1, 1):
            d.line([mx - sx * 20, y + 26, mx + sx * 20, y + 58], fill=INK, width=17)
        for sx in (-1, 1):
            d.line([mx - sx * 19, y + 27, mx + sx * 19, y + 57], fill=tuple(q[1]), width=10)


def leaning_tower(d, x, y, h, lean=1, dash=False):
    """crooked round tower, x = middle of the foot, y = ground, h = height, lean = 1 to the right, -1 to the left"""
    n, w = 7, h * .3
    th = h / n
    if dash:
        q = lean * h * .2
        dashed(d, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + q, y - h), (x - w / 2 + q, y - h)], width=10, dash=26)
        return
    ln = max(2, int(h * .008))
    for i in range(n):
        off = lean * h * .2 * i / (n - 1)
        ww = w * (.74 if i == n - 1 else 1)
        a, b = y - (i + 1) * th, y - i * th
        d.rectangle([x + off - ww / 2, a, x + off + ww / 2, b], fill=(250, 238, 214), outline=INK, width=ln)
        d.rectangle([x + off + ww * .28, a + ln, x + off + ww / 2 - ln, b - ln], fill=(222, 200, 168))
        d.rectangle([x + off - ww * .56, a, x + off + ww * .56, a + th * .2], fill=(226, 130, 96), outline=INK, width=ln)
        for j in ((0,) if i == 0 else (-1, 0, 1)):
            c, r = x + off + j * ww * .29, ww * (.13 if i == 0 else .085)
            d.rectangle([c - r, a + th * .4, c + r, b - ln if i == 0 else b - th * .12], fill=(94, 74, 92))


CABINS = [(226, 78, 84), (246, 196, 70), (70, 170, 170), (150, 110, 206)]


def cabin(d, x, y, w, col, t, rider=None, item=None, name=None, mark=None):
    """Ferris wheel cabin, x, y = centre, w = width; a person looks out of the window, or item = sprite name, mark = text in the window"""
    h, k = w * 1.1, w / 190
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    sill = y0 + h * .68
    dk = tuple(int(v * .72) for v in col)
    d.rectangle([x0 + 8 * k, y0 + h * .1, x1 - 8 * k, y1], fill=(98, 92, 156))
    if rider:
        s = .6 * k
        box = [int(x0 + 8 * k), int(y0 + h * .1), int(x1 - 8 * k), int(sill)]
        lay = d._image.copy()
        ld = ImageDraw.Draw(lay)
        ld._image = lay
        c = dict(rider)
        c.update({"x": x / W, "y": sill - 6 * k + 210 * s, "scale": s, "tag": None})
        character(ld, c, t)
        d._image.paste(lay.crop(box), box[:2])
    if item:
        q = max(3, int(6 * k))
        sprite(d, x, sill - len(SPRITES[item]) * q / 2, item, q)
    if mark:
        d.text((x, (y0 + h * .16 + sill) / 2), mark, font=font(int(84 * k)), fill=YELLOW, anchor="mm")
    for a in (x0 + 4 * k, x1 - 16 * k):
        d.rectangle([a, y0 + h * .1, a + 12 * k, sill], fill=dk)
    d.rectangle([x0, sill, x1, y1], fill=col, outline=INK, width=max(3, int(4 * k)))
    d.rectangle([x0 - 4 * k, sill - 5 * k, x1 + 4 * k, sill + 5 * k], fill=dk)
    d.polygon([(x0 - 6 * k, y0 + h * .16), (x0 + 26 * k, y0), (x1 - 26 * k, y0), (x1 + 6 * k, y0 + h * .16)], fill=col, outline=INK)
    if name:
        f = font(int(40 * k))
        while d.textlength(name, font=f) > w - 26 * k:
            f = font(f.size - 1)
        tw = d.textlength(name, font=f)
        cy = (sill + y1) / 2 + 2 * k
        d.rectangle([x - tw / 2 - 7 * k, cy - 20 * k, x + tw / 2 + 7 * k, cy + 20 * k], fill=(250, 250, 250))
        d.text((x, cy), name, font=f, fill=INK, anchor="mm")


def ferris(d, p, x, y, t, local):
    """Ferris wheel with 8 cabins that always hang upright, x, y = hub, r = radius, w = cabin width.
    Cabin 0 is at the top, then clockwise. turn = in full turns, by = turns that follow from second at on, within time seconds"""
    r, w = p.get("r", 355), p.get("w", 170)
    q = min(1, max(0, (local - p.get("at", 0)) / p.get("time", 1)))
    turn = p.get("turn", 0) + p.get("by", 0) * q * q * (3 - 2 * q)
    k = r / 355
    g = p.get("ground", 1270)
    for sx in (-1, 1):
        d.line([x, y, x + sx * (g - y) * .5, g], fill=(196, 190, 220), width=int(26 * k))
    pos = [(x + r * math.sin(2 * math.pi * (i / 8 + turn)), y - r * math.cos(2 * math.pi * (i / 8 + turn))) for i in range(8)]
    for a, b in pos:
        d.line([x, y, a, b], fill=(150, 140, 186), width=int(9 * k))
    for v, c in ((r, (244, 236, 250)), (r * .62, (170, 160, 204))):
        d.ellipse([x - v, y - v, x + v, y + v], outline=c, width=int(12 * k))
    for i in range(32):
        a = 2 * math.pi * (i / 32 + turn)
        b, c, e = x + (r - 6 * k) * math.sin(a), y - (r - 6 * k) * math.cos(a), 7 * k
        d.rectangle([b - e, c - e, b + e, c + e], fill=(255, 214, 90) if (i + int(t * 3)) % 2 else (240, 130, 110))
    d.ellipse([x - 40 * k, y - 40 * k, x + 40 * k, y + 40 * k], fill=YELLOW, outline=INK, width=int(6 * k))
    for i, (a, b) in enumerate(pos):
        o = p.get("load", {}).get(str(i), {})
        cabin(d, a, b, w, CABINS[i % 4], t, o.get("rider"), o.get("item"), o.get("name"), o.get("mark"))


BRASS = (206, 164, 84)
TURNS = {1: (64, 190, 176), -1: (240, 120, 70)}  # colour of a gear that turns right, left


def gear(d, x, y, r, n, a, col=BRASS):
    """gear with n teeth, r = pitch radius, a = angle of the first tooth, clockwise"""
    pts = []
    step = 2 * math.pi / n
    for i in range(n):
        for f, q in ((-.34, r - 9), (-.17, r + 8), (.17, r + 8), (.34, r - 9)):
            b = a + (i + f) * step
            pts.append((x + q * math.cos(b), y + q * math.sin(b)))
    d.polygon(pts, fill=col, outline=INK, width=4)
    dk = tuple(int(v * .78) for v in col)
    v = r * .72
    d.ellipse([x - v, y - v, x + v, y + v], fill=dk)
    for i in range(4):
        b = a + i * math.pi / 2
        d.line([x, y, x + v * math.cos(b), y + v * math.sin(b)], fill=col, width=max(8, int(r * .2)))
    v = r * .2
    d.ellipse([x - v, y - v, x + v, y + v], fill=INK)


def turn_arrow(d, x, y, r, way, col=YELLOW, w=12):
    """bent arrow over the top, way 1 = to the right (clockwise), -1 = to the left"""
    for c, e in ((INK, 5), (col, 0)):
        d.arc([x - r - w / 2 - e, y - r - w / 2 - e, x + r + w / 2 + e, y + r + w / 2 + e], 205, 335, fill=c, width=w + 2 * e)
        b = math.radians(335 if way > 0 else 205)
        tx, ty = -math.sin(b) * way, math.cos(b) * way
        px, py, k = x + r * math.cos(b), y + r * math.sin(b), w * 1.7 + e
        d.polygon([(px + tx * k * 1.5, py + ty * k * 1.5), (px + math.cos(b) * k, py + math.sin(b) * k), (px - math.cos(b) * k, py - math.sin(b) * k)], fill=c)


def clock_face(d, x, y, r, minutes, bite=False):
    """round clock, minutes = time since twelve, bite = the piece between twelve and one is eaten"""
    before = d._image.copy() if bite else None
    d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 244, 226), outline=INK, width=max(4, int(r * .05)))
    f = font(int(r * .26))
    for i in range(1, 13):
        b = math.radians(i * 30 - 90)
        d.text((x + r * .76 * math.cos(b), y + r * .76 * math.sin(b)), str(i), font=f, fill=INK, anchor="mm")
    for b, q, w in ((minutes / 720, .44, .1), (minutes / 60, .62, .06)):
        b = 2 * math.pi * b - math.pi / 2
        d.line([x, y, x + r * q * math.cos(b), y + r * q * math.sin(b)], fill=INK if q > .5 else (200, 50, 60), width=int(r * w))
    d.ellipse([x - r * .08, y - r * .08, x + r * .08, y + r * .08], fill=INK)
    if bite:  # the background shows through again
        mask = Image.new("L", d._image.size, 0)
        md = ImageDraw.Draw(mask)
        for a, q, e in ((-79, .98, .13), (-68, .84, .15), (-60, 1.0, .15), (-70, 1.06, .2)):
            b = math.radians(a)
            u, v = x + r * q * math.cos(b), y + r * q * math.sin(b)
            md.ellipse([u - r * e, v - r * e, u + r * e, v + r * e], fill=255)
        d._image.paste(before, (0, 0), mask)


# clock gear and three chains of gears down to a crank each: [radius of the gears in between], angle of the first ones, crank
CLOCKWORK = (540, 545, 150)
CHAINS = [([60, 65, 65], [170, 115], (175, 925, 60)), ([85], [], (540, 925, 60)), ([85, 90], [25], (905, 925, 60))]


def clockwork_layout():
    out = []
    for radii, angles, crank in CHAINS:
        g = [CLOCKWORK]
        for r, a in zip(radii, angles):
            x, y, q = g[-1]
            g.append((x + (q + r) * math.cos(math.radians(a)), y + (q + r) * math.sin(math.radians(a)), r))
        # the last gear touches the one before and the crank gear
        r, (x0, y0, r0), (x1, y1, r1) = radii[-1], g[-1], crank
        a, b, c = r0 + r, r1 + r, math.hypot(x1 - x0, y1 - y0)
        m = (a * a - b * b + c * c) / (2 * c)
        h = math.sqrt(max(0, a * a - m * m)) * (1 if x1 < 540 else -1)
        ex, ey = (x1 - x0) / c, (y1 - y0) / c
        g.append((x0 + m * ex - h * ey, y0 + m * ey + h * ex, r))
        g.append(crank)
        out.append(g)
    return out


def clockwork(d, p, t, local):
    """the tower clock and three cranks. spin = speed of the clock (1 forwards, -1 backwards), arrows = yellow arrows on the cranks and a red one
    on the clock, light = list of chains (0 left, 1 middle, 2 right) whose gears light up one after the other from second at on"""
    th = p.get("spin", 0) * local * .8
    lit = p.get("light", [])
    at, step = p.get("at", .1), p.get("step", .4)
    marks = []
    for c, g in enumerate(clockwork_layout()):
        n = [round(q[2] / 5) for q in g]
        ang = [th]
        for i in range(1, len(g)):
            f = math.atan2(g[i][1] - g[i - 1][1], g[i][0] - g[i - 1][0])
            ang.append(f + math.pi - 2 * math.pi / n[i] * (.5 - (f - ang[-1]) * n[i - 1] / (2 * math.pi)))
        for i in range(len(g) - 1, 0, -1):
            j = len(g) - 1 - i  # 0 = crank
            on = c in lit and local >= at + j * step
            way = 1 if j % 2 == 0 else -1
            gear(d, *g[i], n[i], ang[i], TURNS[way] if on else BRASS)
            if on or (j == 0 and p.get("arrows")):
                marks.append((g[i][0], g[i][1], g[i][2] * (.5 if j else 1.42), way, (255, 255, 255) if on else YELLOW, 10 if j else 12))
            if j == 0:
                x, y, r = g[i]
                b = ang[i] + math.pi / 4
                hx, hy = x + r * .95 * math.cos(b), y + r * .95 * math.sin(b)
                d.line([x, y, hx, hy], fill=INK, width=20)
                d.line([x, y, hx, hy], fill=(190, 196, 214), width=11)
                d.ellipse([hx - 17, hy - 17, hx + 17, hy + 17], fill=(214, 54, 54), outline=INK, width=4)
    x, y, r = CLOCKWORK
    k = max((len(CHAINS[c][0]) + 1 for c in lit), default=0)
    on = lit and local >= at + k * step
    way = (1 if k % 2 == 0 else -1) if on else -1
    gear(d, x, y, r, 30, th, TURNS[way] if on else BRASS)
    clock_face(d, x, y, r * .84, 120 + th / (2 * math.pi) * 60)
    if on or p.get("arrows"):
        marks.append((x, y, r + 30, way, (255, 255, 255) if on else (240, 70, 60), 14))
    for m in marks:
        turn_arrow(d, *m)


def rail_car(d, x, y, s, t=0, dash=False, dining=False):
    """one railway car, x = left edge, y = top of the rail, 250 * s wide, all cars look the same; dining = tables behind the windows"""
    if dash:
        q = [(x, y - 172 * s), (x + 250 * s, y - 172 * s), (x + 250 * s, y - 22 * s), (x, y - 22 * s), (x, y - 172 * s)]
        dashed(d, q, width=max(3, int(8 * s)), dash=max(8, int(22 * s)))
        return
    o = max(2, int(5 * s))
    d.rectangle([x + 8 * s, y - 178 * s, x + 242 * s, y - 150 * s], fill=(96, 74, 90), outline=INK, width=o)
    d.rectangle([x, y - 160 * s, x + 250 * s, y - 26 * s], fill=(240, 150, 60), outline=INK, width=o)
    d.rectangle([x + o, y - 62 * s, x + 250 * s - o, y - 44 * s], fill=(252, 232, 190))
    for i in range(3):
        a = x + (24 + 72 * i) * s
        d.rectangle([a, y - 138 * s, a + 56 * s, y - 78 * s], fill=(255, 236, 170) if dining else (156, 220, 236), outline=INK, width=o)
        if dining:
            d.rectangle([a + 8 * s, y - 100 * s, a + 48 * s, y - 92 * s], fill=(250, 250, 250))
            d.rectangle([a + 22 * s, y - 92 * s, a + 34 * s, y - 82 * s], fill=(150, 98, 60))
            d.rectangle([a + 20 * s, y - 118 * s, a + 36 * s, y - 102 * s], fill=(214, 54, 54))
    for a in (56, 194):
        _wheel(d, x + a * s, y - 24 * s, 24 * s, t)


def _wheel(d, x, y, r, t):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(50, 48, 66), outline=INK, width=2)
    a, b = math.cos(t * 5) * r * .62, math.sin(t * 5) * r * .62
    for p, q in ((a, b), (-b, a)):
        d.line([x - p, y - q, x + p, y + q], fill=(190, 194, 210), width=max(2, int(r * .22)))


def train(d, p, x, y, t):
    """x = nose of the engine, y = top of the rail, s, cars, gap = index of a stolen car (0 is next to the engine), run = wheels turn"""
    s, w = p.get("s", 1), t if p.get("run") else 0
    o = max(2, int(5 * s))
    step = 266 * s
    a = x - 300 * s
    n = p.get("cars", 5)
    d.rectangle([a - n * step + 10 * s, y - 44 * s, x - 40 * s, y - 34 * s], fill=INK) if p.get("gap") is None else None
    for i in range(n):
        rail_car(d, a - (i + 1) * step, y, s, w, dash=p.get("gap") == i)
    green, dark = (52, 128, 96), (34, 92, 72)
    if p.get("run"):
        for i in range(4):
            q = (t * 1.4 + i / 4) % 1
            r = (16 + 40 * q) * s
            d.ellipse([a + (226 - 190 * q) * s - r, y - (226 + 120 * q) * s - r, a + (226 - 190 * q) * s + r, y - (226 + 120 * q) * s + r], fill=(250, 250, 252))
    d.rectangle([a, y - 200 * s, a + 112 * s, y - 26 * s], fill=green, outline=INK, width=o)
    d.rectangle([a - 10 * s, y - 216 * s, a + 122 * s, y - 194 * s], fill=dark, outline=INK, width=o)
    d.rectangle([a + 26 * s, y - 172 * s, a + 88 * s, y - 112 * s], fill=(156, 220, 236), outline=INK, width=o)
    d.rectangle([a + 110 * s, y - 136 * s, a + 272 * s, y - 44 * s], fill=green, outline=INK, width=o)
    for b in (150, 200):
        d.rectangle([a + b * s, y - 134 * s, a + (b + 10) * s, y - 46 * s], fill=YELLOW)
    d.rectangle([a + 212 * s, y - 196 * s, a + 244 * s, y - 134 * s], fill=dark, outline=INK, width=o)
    d.rectangle([a + 204 * s, y - 214 * s, a + 252 * s, y - 190 * s], fill=dark, outline=INK, width=o)
    d.rectangle([a + 268 * s, y - 116 * s, a + 286 * s, y - 84 * s], fill=YELLOW, outline=INK, width=o)
    d.polygon([(a + 262 * s, y - 46 * s), (a + 300 * s, y - 4 * s), (a + 240 * s, y - 4 * s)], fill=(214, 54, 54))
    for b, r in ((50, 34), (134, 26), (206, 26)):
        _wheel(d, a + b * s, y - r * s, r * s, w)


def tunnel(d, p, x, y, t):
    """railway tunnel from the front, x = centre, y = ground, s, num, bats, phone (hangs between the bats), home = somebody lives in it"""
    s = p.get("s", 1)
    for q, c in ((1, (196, 188, 196)), (.84, (24, 20, 38))):
        r = 230 * s * q
        d.ellipse([x - r, y - 330 * s - r, x + r, y - 330 * s + r], fill=c, outline=INK, width=max(3, int(6 * s)))
        d.rectangle([x - r, y - 330 * s, x + r, y], fill=c)
        for a in (x - r, x + r):
            d.line([a, y - 330 * s, a, y], fill=INK, width=max(3, int(6 * s)))
    for i in range(5):
        for sx in (-1, 1):
            b = y - 66 * s * (i + 1)
            d.line([x + sx * 230 * s, b, x + sx * 194 * s, b], fill=INK, width=max(2, int(4 * s)))
    if not p.get("home"):
        for i in range(5):
            b, k = y - 8 * s - i * 30 * s, 150 - 25 * i
            d.rectangle([x - k * s, b - 10 * s, x + k * s, b], fill=(96, 72, 62))
        for sx in (-1, 1):
            d.line([x + sx * 104 * s, y, x + sx * 16 * s, y - 150 * s], fill=(170, 174, 194), width=max(3, int(10 * s)))
    else:
        d.rectangle([x - 3 * s, y - 520 * s, x + 3 * s, y - 440 * s], fill=(170, 174, 194))
        d.polygon([(x - 26 * s, y - 440 * s), (x + 26 * s, y - 440 * s), (x + 56 * s, y - 396 * s), (x - 56 * s, y - 396 * s)], fill=(240, 120, 130))
        d.rectangle([x - 22 * s, y - 396 * s, x + 22 * s, y - 382 * s], fill=(255, 240, 170))
        d.rectangle([x - 150 * s, y - 26 * s, x + 150 * s, y], fill=(178, 70, 86))
        for a in range(-140, 150, 40):
            d.rectangle([x + a * s, y - 26 * s, x + (a + 14) * s, y], fill=(246, 210, 150))
    for i, (a, b) in enumerate(((-112, 470), (-54, 500), (62, 502), (116, 464))):
        by = y - b * s
        if p.get("phone") and i == 2:  # upside down like the bats
            sprite(d, x + a * s, by + 32 * s, SPRITES["telephone"][::-1], 6 * s)
        elif p.get("bats"):
            sprite(d, x + a * s, by + 34 * s, ["..V.V..", ".VVVVV.", "VVvvvVV", "VVvvvVV", "VVvvvVV", ".VYvYV.", "..vvv..", "..v.v.."], 8 * s, {"V": (112, 88, 150), "v": (150, 122, 186)})
    if p.get("num"):
        q = 54 * s
        cy = y - 610 * s
        d.rectangle([x - q, cy - q, x + q, cy + q], fill=(250, 250, 250), outline=INK, width=max(3, int(8 * s)))
        d.text((x, cy), str(p["num"]), font=font(int(84 * s)), fill=INK, anchor="mm")


def tunnel_side(d, p, y):
    """rock at the left with the end of a tunnel seen from the side, x = right edge of the rock, y = rail; the track runs to the right"""
    e = p.get("x", .25) * W
    rnd = random.Random(5)
    d.rectangle([0, 0, e, y + 14], fill=(126, 116, 140))
    for _ in range(90):
        a, b = rnd.randint(-40, int(e)), rnd.randint(500, int(y))
        d.rectangle([a, b, min(e, a + rnd.randint(30, 90)), min(y + 14, b + rnd.randint(10, 30))], fill=rnd.choice(((114, 104, 130), (138, 128, 152))))
    d.rectangle([e - 34, y - 122, e + 16, y + 14], fill=(24, 20, 38), outline=INK, width=4)
    d.rectangle([e - 44, y - 146, e + 22, y - 112], fill=(196, 188, 196), outline=INK, width=4)
    for a in range(int(e), W, 34):
        d.rectangle([a, y + 6, a + 18, y + 18], fill=(96, 72, 62))
    d.rectangle([e, y, W, y + 7], fill=(80, 82, 104))


def viaduct(d, y):
    """stone railway bridge across the whole picture, y = top of the rail"""
    d.rectangle([0, y + 8, W, 1330], fill=(196, 170, 150))
    for j, b in enumerate(range(int(y) + 50, 1330, 40)):
        d.line([0, b, W, b], fill=(168, 142, 126), width=4)
        for a in range(-60 + 45 * (j % 2), W, 90):
            d.line([a, b, a, b + 40], fill=(168, 142, 126), width=4)
    back = background("valley")
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    for c in (0, 360, 720, 1080):
        md.ellipse([c - 130, y + 90, c + 130, y + 350], fill=255)
        md.rectangle([c - 130, y + 220, c + 130, 1330], fill=255)
        d.ellipse([c - 144, y + 76, c + 144, y + 364], fill=(150, 124, 112))
    d._image.paste(back, (0, 0), m)
    d.rectangle([0, y + 8, W, y + 44], fill=(150, 124, 112))
    d.rectangle([0, y, W, y + 10], fill=(80, 82, 104))


def ufo(d, x, y, s, t, dash=False, pilot=None, cup=False):
    """flying saucer, x, y = centre, s = size, pilot = person in the dome, cup = a giant tea cup stands on it instead of the dome"""
    if dash:
        pts = [(x + 230 * s * math.cos(a * math.pi / 18), y + 62 * s * math.sin(a * math.pi / 18)) for a in range(36)]
        dome = [(x + 110 * s * math.cos(a * math.pi / 12), y - 50 * s + 130 * s * math.sin(a * math.pi / 12)) for a in range(12, 25)]
        for q in (pts, dome):
            for i in range(0, len(q) - 1, 2):
                d.line([q[i], q[i + 1]], fill=(255, 255, 255), width=int(11 * s))
        return
    if cup:
        d.ellipse([x + 80 * s, y - 220 * s, x + 200 * s, y - 100 * s], outline=(244, 240, 250), width=int(24 * s))
        d.polygon([(x - 130 * s, y - 250 * s), (x + 130 * s, y - 250 * s), (x + 84 * s, y - 40 * s), (x - 84 * s, y - 40 * s)], fill=(250, 246, 252))
        d.rectangle([x - 124 * s, y - 214 * s, x + 122 * s, y - 192 * s], fill=(236, 120, 160))
        d.ellipse([x - 130 * s, y - 276 * s, x + 130 * s, y - 226 * s], fill=(214, 208, 226))
        d.ellipse([x - 112 * s, y - 268 * s, x + 112 * s, y - 232 * s], fill=(170, 100, 50))
        for i in range(3):
            for j in range(4):
                a = x + (i - 1) * 60 * s + 12 * s * math.sin(t * 3 + j + i)
                d.rectangle([a - 7 * s, y - (312 + j * 24) * s, a + 7 * s, y - (296 + j * 24) * s], fill=(236, 226, 244))
    else:
        d.ellipse([x - 110 * s, y - 180 * s, x + 110 * s, y + 80 * s], fill=(110, 170, 200))
        if pilot:
            lay = d._image.copy()
            character_at(ImageDraw.Draw(lay), pilot, x, y + 150 * s, .95 * s)
            box = (int(x - 90 * s), int(y - 172 * s), int(x + 90 * s), int(y))
            d._image.paste(lay.crop(box), box[:2])
        d.arc([x - 110 * s, y - 180 * s, x + 110 * s, y + 80 * s], 180, 360, fill=(220, 244, 250), width=int(9 * s))
        d.rectangle([x - 74 * s, y - 116 * s, x - 62 * s, y - 80 * s], fill=(244, 252, 255))
    d.ellipse([x - 100 * s, y + 10 * s, x + 100 * s, y + 84 * s], fill=(96, 100, 136))
    d.ellipse([x - 230 * s, y - 62 * s, x + 230 * s, y + 62 * s], fill=(176, 184, 210), outline=INK, width=max(3, int(5 * s)))
    d.ellipse([x - 150 * s, y - 56 * s, x + 150 * s, y - 2 * s], fill=(206, 212, 232))
    for i in range(7):
        a = math.pi * (i + .5) / 7
        b, c = x - 196 * s * math.cos(a), y + 4 * s + 34 * s * math.sin(a)
        d.ellipse([b - 12 * s, c - 11 * s, b + 12 * s, c + 11 * s], fill=((120, 240, 150), (255, 220, 90))[(i + int(t * 4)) % 2])


def zebra(d, x, y, s, t, bare=False):
    """zebra that looks to the right, bare = somebody took the stripes"""
    w, k, g = (250, 250, 250), (34, 34, 50), (214, 216, 228)
    b = 4 * math.sin(t * 3) * s

    def box(a0, b0, a1, b1, col, dy=0.0):
        d.rectangle([x + a0 * s, y + b0 * s + dy, x + a1 * s, y + b1 * s + dy], fill=col)
    for a in (-150, -96, 52, 104):
        box(a, -130, a + 40, 0, g if a in (-96, 52) else w)
        if not bare:
            for c in (-112, -80, -48):
                box(a, c, a + 40, c + 14, k)
        box(a - 2, -18, a + 42, 0, k)
    box(-182, -262, -166, -150, g if bare else k, b)  # tail
    box(-188, -160, -160, -128, k, b)
    box(-166, -272, 156, -118, w, b)  # body
    box(84, -392, 164, -240, w, b)  # neck
    box(64, -412, 88, -250, g if bare else k, b)  # mane
    box(84, -432, 236, -340, w, b)  # head
    box(210, -404, 262, -340, k, b)  # muzzle
    for a in (92, 130):
        box(a, -466, a + 22, -428, w, b)
        box(a + 6, -456, a + 16, -436, (240, 170, 180), b)
    if not bare:
        for i, a in enumerate(range(-150, 150, 38)):
            box(a, -272, a + 17, -118 - (34 if i % 2 else 0), k, b)
        for c in (-332, -300, -268):
            box(88, c, 164, c + 14, k, b)
        for a in (104, 136, 192):
            box(a, -432, a + 13, -378 if a < 190 else -352, k, b)
    if (t * .9) % 3.1 < .12:
        box(160, -396, 178, -391, k, b)
    else:
        box(160, -406, 178, -382, k, b)


_cement = {}


def cement(d, y, h, tracks):
    """wet cement seen from above. tracks = [{kind: ski, wheel or pogo, path: [[fx, fy], ...]}], fx = fraction of the width, fy = 0 top to 1 bottom.
    Every track pushes up a light rim, so a later track cuts through the dark grooves of the older ones."""
    key = json.dumps([y, h, tracks])
    x0, x1 = int(.03 * W), int(.97 * W)
    if key not in _cement:
        rim, dark = (216, 218, 226), (88, 90, 108)
        img = Image.new("RGB", (W, int(h)), (186, 188, 198))
        c = ImageDraw.Draw(img)

        def dot(a, b, q, col):
            c.ellipse([a - q, b - q, a + q, b + q], fill=col)
        rnd = random.Random(5)
        for _ in range(90):
            a, b = rnd.randint(0, W), rnd.randint(0, int(h))
            c.rectangle([a, b, a + 7, b + 5], fill=(174, 176, 188))
        for tr in tracks:
            ctl = [(q[0] * W, q[1] * h) for q in tr["path"]]
            if tr["kind"] == "pogo":  # one round print at every point of the path
                for a, b in ctl:
                    dot(a, b, 42, rim)
                    dot(a, b, 31, dark)
                    dot(a, b, 11, (150, 152, 170))
                continue
            pts = []
            for i in range(len(ctl) - 1):  # smooth curve through all points
                p, q, e, g = ctl[max(i - 1, 0)], ctl[i], ctl[i + 1], ctl[min(i + 2, len(ctl) - 1)]
                n = max(2, int(math.hypot(e[0] - q[0], e[1] - q[1]) / 2))
                for j in range(n):
                    u = j / n
                    pts.append(tuple(.5 * (2 * q[m] + (e[m] - p[m]) * u + (2 * p[m] - 5 * q[m] + 4 * e[m] - g[m]) * u * u + (3 * q[m] - p[m] - 3 * e[m] + g[m]) * u ** 3) for m in (0, 1)))
            nor = []
            for p, q in zip(pts, pts[1:]):
                n = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
                nor.append((-(q[1] - p[1]) / n, (q[0] - p[0]) / n))
            wd = 8 if tr["kind"] == "ski" else 16
            for col, q in ((rim, wd + 10), (dark, wd)):
                for o in ((-21, 21) if tr["kind"] == "ski" else (0,)):
                    for (a, b), (e, g) in zip(pts, nor):
                        dot(a + e * o, b + g * o, q, col)
            if tr["kind"] == "wheel":  # tyre tread
                for (a, b), (e, g) in list(zip(pts, nor))[::11]:
                    c.line([a - e * 11, b - g * 11, a + e * 11, b + g * 11], fill=(150, 152, 170), width=5)
        _cement[key] = img.crop((x0, 0, x1, int(h)))
    d.rectangle([x0 - 16, y - 16, x1 + 16, y + h + 16], fill=(150, 98, 62))
    d._image.paste(_cement[key], (x0, int(y)))


# ---------------------------------------------------------------- props
BOLT = ((.16, -1), (-.46, .1), (-.04, .1), (-.26, 1), (.48, -.22), (.06, -.22), (.42, -1))


def bolt(d, x, y, s, dash=False):
    """lightning, x, y = centre, s = size (280 pixels high at 1)"""
    pts = [(x + a * 140 * s, y + b * 140 * s) for a, b in BOLT]
    if dash:
        dashed(d, pts, width=max(6, int(10 * s)), dash=24)
    else:
        d.polygon(pts, fill=YELLOW, outline=INK, width=max(4, int(9 * s)))


def stormcloud(d, x, y, s, t, talk=False, b=None):
    """sad thundercloud, b = its lightning: "dash" = only the outline is left, True = it is back"""
    y += math.sin(t * 2) * 8
    if b:
        bolt(d, x, y + 236 * s, s, b == "dash")
    for col, e in ((INK, 9), ((112, 118, 156), 0)):
        for a0, b0, a1, b1 in ((-290, -30, 290, 100), (-210, -110, 60, 0), (-60, -170, 190, 0), (170, -80, 250, 0)):
            d.rectangle([x + a0 * s - e, y + b0 * s - e, x + a1 * s + e, y + b1 * s + e], fill=col)
    d.rectangle([x - 290 * s, y + 70 * s, x + 290 * s, y + 100 * s], fill=(88, 92, 130))
    for sx in (-1, 1):
        ex = x + sx * 80 * s
        d.rectangle([ex - 26 * s, y - 40 * s, ex + 26 * s, y + 14 * s], fill=(250, 250, 255))
        d.rectangle([ex - 12 * s, y - 16 * s, ex + 12 * s, y + 14 * s], fill=INK)
        v = 0 if b is True else 16 * s
        d.line([ex - sx * 32 * s, y - 62 * s - v, ex + sx * 32 * s, y - 62 * s + v], fill=INK, width=int(12 * s))
    o = 8 + (22 * abs(math.sin(t * 13)) if talk else 0)
    d.rectangle([x - 34 * s, y + 42 * s, x + 34 * s, y + (42 + o) * s], fill=(70, 30, 50))


def bulb(d, x, y, s, to=None):
    """burning light bulb, y = centre of the glass, to = [x, y] in pixels where the cable ends"""
    if to:
        d.line([x, y + 80 * s, x, (y + to[1]) / 2 + 30 * s, to[0], (y + to[1]) / 2 + 30 * s, to[0], to[1]], fill=(20, 20, 34), width=max(6, int(10 * s)))
    lay = Image.new("RGBA", (int(420 * s), int(420 * s)), (0, 0, 0, 0))
    ld, c = ImageDraw.Draw(lay), 210 * s
    for r, al in ((205, 34), (160, 52), (115, 84)):
        ld.ellipse([c - r * s, c - r * s, c + r * s, c + r * s], fill=(255, 226, 120, al))
    d._image.paste(lay, (int(x - c), int(y - c)), lay)
    d.ellipse([x - 60 * s, y - 62 * s, x + 60 * s, y + 58 * s], fill=(255, 238, 150), outline=INK, width=max(4, int(7 * s)))
    d.rectangle([x - 28 * s, y + 48 * s, x + 28 * s, y + 92 * s], fill=(160, 165, 185), outline=INK, width=max(3, int(5 * s)))
    d.line([x - 24 * s, y + 20 * s, x - 12 * s, y - 12 * s, x, y + 14 * s, x + 12 * s, y - 12 * s, x + 24 * s, y + 20 * s], fill=(236, 130, 30), width=max(4, int(7 * s)))


HAMSTER = ["..HH.....HH.", "..HHHHHHHHH.", ".HHHHHHHHKHH", "HHHWWHHHHHHP", "HHWWWWHHWWH.", ".HWWWWWWWW..", "..PP...PP..."]


def hamster_wheel(d, x, y, r, t, ground, goat=False):
    """running wheel on a stand, always turns, with a hamster or with Deputy Goat inside"""
    for sx in (-1, 1):
        d.line([x, y, x + sx * r * .8, ground], fill=(150, 60, 70), width=max(10, int(r * .11)))
    d.rectangle([x - r, ground - 16, x + r, ground], fill=(110, 40, 54))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 222, 236), outline=INK, width=max(5, int(r * .05)))
    q = r * .9
    d.ellipse([x - q, y - q, x + q, y + q], fill=(64, 70, 108), outline=(232, 96, 88), width=max(8, int(r * .07)))
    a = t * 5
    for i in range(6):
        b = a + i * math.pi / 3
        d.line([x, y, x + q * math.cos(b), y + q * math.sin(b)], fill=(232, 96, 88) if i else (255, 210, 40), width=max(6, int(r * .05)))
    if goat:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        deputy_goat(ImageDraw.Draw(lay), 540, t * 2)
        k = r * 1.12 / 250
        lay = lay.crop((440, 1010, 660, 1272)).resize((int(220 * k), int(262 * k)), Image.NEAREST)
        d._image.paste(lay, (int(x - lay.width / 2), int(y + q * .93 - lay.height)), lay)
    else:
        px = r * .072
        sprite(d, x, y + q * .9 - px * 3.8 - abs(math.sin(t * 16)) * px, HAMSTER, px)


def water_wheel(d, x, y, r, t, ground):
    """wooden water wheel, a stream falls on it from a flume at the right, always turns"""
    w = r * .42
    a = x + r * .62
    d.rectangle([a, y - r * 1.34, x + r * 1.5, y - r * 1.16], fill=(110, 74, 48))
    d.rectangle([a, y - r * 1.44, x + r * 1.5, y - r * 1.3], fill=(110, 190, 232))
    d.rectangle([a, y - r * 1.44, a + w, ground - 6], fill=(110, 190, 232))
    for i in range(7):
        yy = y - r * 1.3 + (i * 97 + t * 420) % (ground - y + r * 1.2)
        d.rectangle([a + (i * 37) % int(w - 10), yy, a + (i * 37) % int(w - 10) + 8, min(ground - 6, yy + 40)], fill=(206, 236, 250))
    d.rectangle([x - r * 1.15, ground - 30, x + r * 1.5, ground], fill=(80, 156, 210))
    for i in range(4):
        b = x - r * 1.1 + (i * r * .65 - t * 90) % (r * 2.4)
        d.rectangle([b, ground - 22, b + 34, ground - 14], fill=(206, 236, 250))
    for sx in (-1, 1):
        d.line([x, y, x + sx * r * .5, ground - 8], fill=(84, 56, 38), width=max(10, int(r * .12)))
    c, n = (170, 116, 70), 8
    for i in range(n):
        b = t * 1.9 + i * 2 * math.pi / n
        u, v = math.cos(b), math.sin(b)
        d.line([x, y, x + u * r * .9, y + v * r * .9], fill=c, width=max(8, int(r * .08)))
        e, f = x + u * r * .98, y + v * r * .98
        d.line([e + v * r * .16 - u * r * .1, f - u * r * .16 - v * r * .1, e - v * r * .16 + u * r * .06, f + u * r * .16 + v * r * .06], fill=(255, 210, 40) if i == 0 else (128, 82, 50), width=max(12, int(r * .13)))
    for q in (r * .92, r * .62):
        d.ellipse([x - q, y - q, x + q, y + q], outline=c, width=max(8, int(r * .08)))
    d.ellipse([x - r * .13, y - r * .13, x + r * .13, y + r * .13], fill=INK)


def windmill(d, x, y, r, t, ground, spin=0):
    """windmill, x, y = hub, r = length of a sail, spin = speed, 0 = it stands still"""
    d.polygon([(x - r * .3, y - r * .1), (x + r * .3, y - r * .1), (x + r * .52, ground), (x - r * .52, ground)], fill=(236, 226, 208), outline=INK, width=5)
    d.polygon([(x - r * .38, y - r * .06), (x, y - r * .44), (x + r * .38, y - r * .06)], fill=(176, 66, 70), outline=INK, width=5)
    d.rectangle([x - r * .15, ground - r * .5, x + r * .15, ground], fill=(110, 70, 50))
    for i in range(4):
        b = .42 + spin * t + i * math.pi / 2
        u, v = math.cos(b), math.sin(b)
        at = lambda l, q: (x + u * l * r - v * q * r, y + v * l * r + u * q * r)
        d.polygon([at(.26, 0), at(1, 0), at(1, .26), at(.26, .26)], fill=(250, 246, 236), outline=INK, width=4)
        for l in (.45, .64, .82):
            d.line([at(l, 0), at(l, .26)], fill=(176, 150, 120), width=4)
        d.line([(x, y), at(1.03, 0)], fill=(104, 68, 46), width=max(8, int(r * .07)))
    d.ellipse([x - r * .11, y - r * .11, x + r * .11, y + r * .11], fill=(214, 54, 54), outline=INK, width=4)


def dashed(d, pts, fill=(255, 255, 255), width=8, dash=22):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / dash))
        for i in range(0, n, 2):
            a, b = i / n, min(1, (i + 1) / n)
            d.line([x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b], fill=fill, width=width)


def teeth(d, cx, cy, w, h, missing=None):
    """big grin, 5 upper teeth; missing = index 0..4 or None"""
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(110, 26, 40))
    tw = w / 5
    for i in range(5):
        if i != missing:
            d.rectangle([cx - w / 2 + i * tw + 3, cy - h / 2 + 4, cx - w / 2 + (i + 1) * tw - 3, cy + h * .16], fill=(250, 250, 250))


def banner(d, x, y, w, h):
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(250, 250, 250), outline=INK, width=6)
    n, q = 24, h * .13
    for i in range(n):
        for j in (0, 1):
            if (i + j) % 2:
                a = x - w / 2 + i * w / n
                for yy in (y - h / 2 + j * q, y + h / 2 - (2 - j) * q):
                    d.rectangle([a, yy, a + w / n, yy + q], fill=INK)
    d.text((x, y), "FINISH", font=font(int(h * .5)), fill=(200, 40, 50), anchor="mm")


BOXERS = ["RRRRRRRRRRR", "WWWWWWWWWWW", "WRWWWRWWWRW", "WWWWWWWWWWW", "WWWRWWWRWWW", "WWWWW.WWWWW", "WRWWW.WWWRW", "WWWWW.WWWWW"]


def boxers(d, x, y, px, wind, t):
    """underwear hanging from y (top edge), blown to the right (wind 1), to the left (-1) or still (0)"""
    for j, row in enumerate(BOXERS):
        o = wind * px * j * (.75 + .2 * math.sin(t * 7 + x * .01 - j * .5))
        for i, ch in enumerate(row):
            if ch != ".":
                a = x + (i - len(row) / 2) * px + o
                d.rectangle([a, y + j * px, a + px, y + (j + 1) * px], fill=PAL[ch])


GIRAFFE_SPOTS = [(-.38, 1.3), (-.12, 1.5), (.14, 1.28), (.3, 1.56), (-.3, 1.7), (.02, 1.74), (.31, 2.12), (.24, 2.4), (.34, 2.68), (.25, 2.92), (-.42, .8), (.15, .7), (.36, .85), (-.19, .62)]


def giraffe(d, x, y, u):
    """giraffe statue, y = ground, u = height of one hotel floor: legs on floor 1, belly 2, neck 3, head 4"""
    def r(a, b, c, e, col):
        d.rectangle([x + a * u, y - e * u, x + c * u, y - b * u], fill=col)
    c1, c2, c3 = (240, 200, 110), (160, 100, 50), (206, 164, 84)
    r(-.62, 0, .56, .1, (150, 154, 176))
    for a, col in ((-.25, c3), (.1, c3), (-.48, c1), (.31, c1)):
        r(a, .1, a + .13, 1.2, col)
        r(a, .1, a + .13, .22, c2)
    r(-.6, 1.35, -.5, 1.75, c2)
    r(-.5, 1.12, .46, 1.86, c1)
    r(.2, 1.8, .44, 3.2, c1)
    r(.12, 1.95, .2, 3.3, c2)
    r(.14, 3.14, .5, 3.6, c1)
    r(.5, 3.14, .8, 3.38, c1)
    r(.7, 3.26, .75, 3.32, INK)
    r(.38, 3.4, .45, 3.49, INK)
    r(-.02, 3.42, .14, 3.54, c3)
    for a in (.2, .36):
        r(a, 3.6, a + .05, 3.76, c1)
        r(a - .02, 3.76, a + .07, 3.84, c2)
    for a, b in GIRAFFE_SPOTS:
        q = .035 if b < 1 else .055
        r(a - q, b - q, a + q, b + q, c2)


def giraffe_view(d, x, y, w, h, floor):
    """window with the straight view from one hotel floor onto the giraffe, x, y = centre"""
    lay = Image.new("RGB", (int(w), int(h)), (126, 200, 246))
    ld = ImageDraw.Draw(lay)
    if floor == 1:
        ld.rectangle([0, h * .93, w, h], fill=(98, 168, 92))
    giraffe(ld, w / 2 - (0, 0, 0, .24, .32)[floor] * h, h * floor, h)
    d._image.paste(lay, (int(x - w / 2), int(y - h / 2)))
    k = max(8, int(h * .05))
    d.rectangle([x - w / 2 - k, y - h / 2 - k, x + w / 2 + k, y + h / 2 + k], outline=(250, 250, 250), width=k)
    d.rectangle([x - w / 2 - k - 4, y - h / 2 - k - 4, x + w / 2 + k + 4, y + h / 2 + k + 4], outline=INK, width=5)
    d.rectangle([x - w / 2 - 2 * k, y + h / 2 + k, x + w / 2 + 2 * k, y + h / 2 + 2 * k], fill=(250, 250, 250), outline=INK, width=4)


WOOL = {"purple": (150, 84, 200), "yellow": (250, 200, 50), "green": (60, 160, 90)}
SCARF = ("purple", "yellow", "green")  # from the top to the bottom, case 050


def yarn(d, x, y, r, color, cut=False, turn=0.0):
    """ball of wool, x, y = centre. cut = sliced open: the layers in the order in which they were wound, first one in the middle"""
    q = 3
    n = int(r * 2 + 24) * q
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    b = ImageDraw.Draw(im)
    m, k = n / 2, r * q

    def disc(rad, fill, w=0):
        b.ellipse([m - rad, m - rad, m + rad, m + rad], fill=fill, outline=INK if w else None, width=w)

    def shade(c, f):
        return tuple(min(255, int(v * f)) for v in WOOL[c])
    disc(k + 6 * q, None, 6 * q)
    if cut:
        layers = SCARF if cut is True else cut
        for c, f in zip(layers, (1, .76, .46)):
            disc(k * f, WOOL[c])
            for g in range(1, 4):  # fine rings, so that it looks wound
                rad = k * (f - g * .065)
                b.ellipse([m - rad, m - rad, m + rad, m + rad], outline=shade(c, .8), width=max(2, int(k * .014)))
    else:
        disc(k, WOOL[color])
        lay = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for a0, sh in ((0, .78), (62, .9), (121, .7)):  # three bundles of threads that cross each other
            one = Image.new("RGBA", (n, n), (0, 0, 0, 0))
            od = ImageDraw.Draw(one)
            for i in range(5):
                e = k * (.12 + i * .15)
                od.arc([m - e, m - k * 1.02, m + e, m + k * 1.02], -90, 90, fill=shade(color, sh) + (255,), width=max(3, int(k * .035)))
            lay.alpha_composite(one.rotate(a0 + turn * 57.3, resample=Image.BICUBIC))
        mask = Image.new("L", (n, n), 0)
        ImageDraw.Draw(mask).ellipse([m - k, m - k, m + k, m + k], fill=255)
        im.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", (n, n), 0), mask))
    im = im.resize((n // q, n // q), Image.LANCZOS)
    d._image.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)


def scarf(d, x, y, w, h, left=1.0, to=None, t=0.0, dash=False):
    """knitted scarf that hangs down from y, three colours. left = part that is not unravelled yet (from the bottom),
    to = [x, y] in pixels where the thread runs. Returns the colour that is being pulled right now."""
    rows = 24
    rh = h / rows
    keep = left * rows
    full = int(keep)
    if dash:
        dashed(d, [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x - w / 2, y + h)], fill=(90, 96, 130), width=7, dash=20)
    for i in range(min(rows, full + 1)):
        c = WOOL[SCARF[i * 3 // rows]]
        ww = w if i < full else w * (keep - full)
        if ww < 2:
            continue
        a, b = y + i * rh, y + (i + 1) * rh
        d.rectangle([x - w / 2, a, x - w / 2 + ww, b], fill=c)
        dk = tuple(int(v * .8) for v in c)
        n = max(4, int(w / 22))
        for j in range(n):  # stitches
            e = x - w / 2 + (j + .5) * w / n
            if e + w / n * .4 < x - w / 2 + ww:
                d.line([e - w / n * .36, a + rh * .15, e, b - rh * .15, e + w / n * .36, a + rh * .15], fill=dk, width=max(2, int(w / 70)))
    if full:
        d.rectangle([x - w / 2, y, x + w / 2, y + full * rh], outline=INK, width=5)
    now = SCARF[min(2, max(0, int(max(0, keep - .001) * 3 / rows)))]
    if to and keep > 0:
        sx, sy = x - w / 2 + w * (keep - full), y + min(rows, full + .5) * rh
        pts = []
        for i in range(25):
            f = i / 24
            pts.append((sx + (to[0] - sx) * f, sy + (to[1] - sy) * f + math.sin(f * math.pi) * 46 + math.sin(f * 9 + t * 16) * 7 * math.sin(f * math.pi)))
        d.line(pts, fill=INK, width=15, joint="curve")
        d.line(pts, fill=WOOL[now], width=8, joint="curve")
    return now


def _round_hole(d, x, y, r, col):
    """blocky circle"""
    for a, b in ((1, .45), (.82, .75), (.45, 1)):
        d.rectangle([x - r * a, y - r * b, x + r * a, y + r * b], fill=col)


PIGEON = ["...SSSS......", "..SSSSSS.....", "..SSOKSS.....", "LLSSOOSS.....", "KKSSSSSS.....", "..GGGGGG.....", "..VGVGVGV....", "..SVVVVVSSS..", ".SSSSSSDDDDS.",
          ".SSSSSDDDDDDSS", ".SSSSSSKKKKKDDS", "..SSSSSSDDDDDDK", "...SSSSSSSSS.KK", "....SSSSSS....", ".....R..R.....", ".....R..R.....", "....RR.RR....."]


def pigeon(d, x, y, px, t, talk=False, flip=False):
    g = [r.ljust(15, ".") for r in PIGEON]
    if talk and math.sin(t * 14) > 0:  # open beak
        g[2], g[4] = "LL" + g[2][2:], "KK" + g[4][2:]
        g[3] = ".." + g[3][2:]
    if flip:
        g = [r[::-1] for r in g]
    sprite(d, x, y + (math.sin(t * 6) * 3 if talk else 0), g, px, {"S": (142, 150, 176), "D": (110, 118, 148), "G": (70, 160, 130), "V": (142, 104, 176), "O": (250, 150, 50),
                                                                   "R": (230, 110, 90), "L": (90, 92, 112), "K": (60, 62, 84)})


def stone_mayor(img, x, foot, s, dash=False):
    """stone statue of the mayor (his own figure in grey), dash = only the outline is left"""
    key = (round(s, 3), dash)
    if key not in _stone:
        w, h = int(300 * s), int(460 * s)
        lay = Image.new("RGB", (w, h), (255, 0, 255))
        character(ImageDraw.Draw(lay), {"x": w / 2 / W, "y": h - 10, "scale": s, "still": True, "hat": "top", "color": [60, 56, 96], "monocle": "left", "mustache": True, "medal": True, "emote": "point"}, 1.0)
        a = np.array(lay).astype(np.int16)
        m = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
        if dash:
            mi = Image.fromarray((m * 255).astype(np.uint8))
            edge = (np.array(mi.filter(ImageFilter.MaxFilter(17))) > 0) & ~m
            yy, xx = np.mgrid[0:h, 0:w]
            edge &= ((xx + yy) // 26) % 3 < 2
            _stone[key] = Image.new("RGB", (w, h), (255, 255, 255)), Image.fromarray((edge * 255).astype(np.uint8))
        else:
            g = a.mean(axis=2) * .5 + 92
            _stone[key] = Image.fromarray(np.clip(np.stack([g, g + 5, g + 18], 2), 0, 255).astype(np.uint8)), Image.fromarray((m * 255).astype(np.uint8))
    im, ma = _stone[key]
    img.paste(im, (int(x - im.width / 2), int(foot + 10 - im.height)), ma)


def from_above(d, x, y, s, who):
    """things seen straight from above: cook, lemon, singer, statue, phone, bush"""
    def e(cx, cy, rx, ry, col):
        d.ellipse([x + (cx - rx) * s, y + (cy - ry) * s, x + (cx + rx) * s, y + (cy + ry) * s], fill=col)
    if who == "phone":
        d.rectangle([x - 34 * s, y - 26 * s, x + 34 * s, y + 34 * s], fill=(214, 44, 54))
        d.rectangle([x - 46 * s, y - 42 * s, x + 46 * s, y - 22 * s], fill=(160, 26, 40))
        for sx in (-1, 1):
            d.rectangle([x + sx * 40 * s - 14 * s, y - 46 * s, x + sx * 40 * s + 14 * s, y - 14 * s], fill=(160, 26, 40))
        e(0, 8, 19, 19, (250, 250, 250))
        e(0, 8, 8, 8, (214, 44, 54))
        return
    if who == "bush":
        for i in range(7):
            e(44 * math.cos(i * .9), 44 * math.sin(i * .9), 42, 42, (74, 146, 104))
        e(-8, -10, 50, 50, (98, 172, 122))
        return
    e(16, 18, 84, 74, (178, 160, 140))  # soft shadow on the paving
    if who == "statue":
        e(0, 0, 84, 46, (150, 155, 176))
        d.rectangle([x + 40 * s, y - 100 * s, x + 66 * s, y], fill=(150, 155, 176))
        e(0, 0, 54, 54, (186, 191, 210))
        e(0, 0, 33, 33, (164, 169, 190))
    elif who == "cook":
        e(0, 0, 96, 48, (226, 112, 104))
        for i in range(8):
            e(30 * math.cos(i * math.pi / 4), 30 * math.sin(i * math.pi / 4), 25, 25, (250, 250, 250))
        e(0, 0, 36, 36, (250, 250, 250))
        for i in range(8):
            a = i * math.pi / 4 + .39
            d.line([x + 14 * s * math.cos(a), y + 14 * s * math.sin(a), x + 42 * s * math.cos(a), y + 42 * s * math.sin(a)], fill=(206, 211, 226), width=max(2, int(4 * s)))
    elif who == "lemon":
        e(0, 0, 92, 92, (255, 206, 40))
        e(0, 0, 80, 80, (246, 190, 30))
        e(0, 0, 76, 76, (255, 206, 40))
        e(0, 0, 40, 40, (214, 218, 230))
        e(0, 0, 36, 36, (250, 250, 250))
    elif who == "singer":
        for i in range(16):
            e(82 * math.cos(i * math.pi / 8), 82 * math.sin(i * math.pi / 8), 20, 20, (250, 250, 250))
        e(0, 0, 86, 86, (250, 250, 250))
        for i in range(16):
            a = i * math.pi / 8 + .196
            d.line([x + 62 * s * math.cos(a), y + 62 * s * math.sin(a), x + 92 * s * math.cos(a), y + 92 * s * math.sin(a)], fill=(222, 226, 238), width=max(2, int(4 * s)))
        e(0, 0, 45, 45, (236, 172, 24))
        e(0, 0, 41, 41, (255, 206, 40))
        e(-12, -13, 11, 9, (255, 234, 140))


_stone = {}


ROOSTER = ["...RR.RR....", "...RRRRRR...", "....WWWWW...", "....WWWKWW..", "....WWWWWOOO", "....WWWWWRR.", "D...WWWWWRR.", "DD..WWWWWW..", "GDD.WWWWWWW.", "GGDWWWWWWWW.",
           "GGWWLLLWWWW.", ".GWWWLLLWWW.", "..WWWWWWWW..", "...WWWWWW...", "....O..O....", "....O..O....", "....OO.OO..."]


def rooster(d, x, y, px, t, talk=False, flip=False):
    """white rooster, looks right"""
    g = [r[::-1] for r in ROOSTER] if flip else list(ROOSTER)
    y += abs(math.sin(t * 9)) * -10 if talk else 0
    sprite(d, x, y, g, px)
    if talk and t * 5 % 1 < .55:  # open beak
        a = x + (-1 if flip else 1) * 4.5 * px
        d.rectangle([a - 1.5 * px, y - 3.5 * px, a + 1.5 * px, y - 2.5 * px], fill=(120, 30, 40))


def half_sun(d, x, y, s, t, dash=False):
    """rising sun behind the horizon y, only the upper half, s = radius"""
    if dash:
        n = 20
        dashed(d, [(x + s * math.cos(math.pi * i / n), y - s * math.sin(math.pi * i / n)) for i in range(n + 1)], width=max(4, int(s * .06)), dash=s * .1)
        for i in range(1, 8):
            a = math.pi * i / 8
            d.line([x + s * 1.18 * math.cos(a), y - s * 1.18 * math.sin(a), x + s * 1.42 * math.cos(a), y - s * 1.42 * math.sin(a)], fill=(255, 255, 255), width=max(4, int(s * .06)))
        return
    for i in range(9):
        a = math.pi * i / 8
        r = s * (1.4 + .06 * math.sin(t * 5 + i))
        d.line([x + s * 1.14 * math.cos(a), y - s * 1.14 * math.sin(a), x + r * math.cos(a), y - r * math.sin(a)], fill=(255, 190, 50), width=max(3, int(s * .1)))
    d.pieslice([x - s, y - s, x + s, y + s], 180, 360, fill=(255, 206, 50))
    for sx in (-1, 1):
        d.rectangle([x + sx * s * .3 - s * .07, y - s * .5, x + sx * s * .3 + s * .07, y - s * .3], fill=INK)
    d.rectangle([x - s * .18, y - s * .2, x + s * .18, y - s * .11], fill=(170, 80, 20))


def light(d, x, y, r, col=(255, 200, 90), k=.75):
    """soft round light on everything drawn so far"""
    b = [int(max(0, x - r)), int(max(0, y - r)), int(min(W, x + r)), int(min(H, y + r))]
    yy, xx = np.mgrid[b[1]:b[3], b[0]:b[2]]
    a = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1)[:, :, None] ** 1.5 * k
    pic = np.asarray(d._image.crop(b)).astype(float)
    d._image.paste(Image.fromarray((pic * (1 - a) + np.array(col) * a).astype(np.uint8)), b[:2])


def shuffle(d, p, t, local):
    """identical people in a row who swap places, see the prop shuffle"""
    slots, foot, sc = p.get("slots", [.2, .5, .8]), p.get("y", FOOT), p.get("scale", 1.05)
    order, at, step = list(range(len(slots))), p.get("at", 0), p.get("step", .5)  # order[slot] = person
    pos = {who: (slots[i] * W, 0.0) for i, who in enumerate(order)}
    for a, b in p.get("swaps", []):
        q = (local - at) / step
        if q <= 0:
            break
        if q < 1:  # a walks in front (bigger, lower), b behind
            e = .5 - .5 * math.cos(math.pi * q)
            for i, j, way in ((a, b, 1), (b, a, -1)):
                pos[order[i]] = ((slots[i] + (slots[j] - slots[i]) * e) * W, way * math.sin(math.pi * q))
            break
        order[a], order[b] = order[b], order[a]
        at += step
        pos = {who: (slots[i] * W, 0.0) for i, who in enumerate(order)}
    sun_at = p.get("sun")
    l = p.get("lift")  # [from, to] in seconds: the hat of the person with the sun is up
    up = 0
    if l and sun_at is not None:
        up = ease((local - l[0]) / .22) * (1 - ease((local - l[1]) / .16))
    for who, (x, z) in sorted(pos.items(), key=lambda q: q[1][1]):
        s = sc * (1 + .13 * z)
        f, u = foot + 58 * z * sc, s / 1.5
        c = dict(p["char"], x=x / W, y=f, scale=s, still=True)
        c.pop("hat", None)
        if who == sun_at and up > 0:
            c["emote"] = p.get("caught", "shock")
        ht = f - 302 * s
        if who == sun_at and up > .05:
            light(d, x, ht - 40 * u, p.get("light", 420) * up)
        character(d, c, t)
        h = 0
        if who == sun_at and up > .05:
            h = 150 * u * up
            half_sun(d, x, ht + 2 * u, 46 * u, t)
        hat(d, "bowler", x, ht - h, 92 * s, u)


def sandwich(d, x, y, s, dash=False):
    """very old club sandwich, y = bottom, 340 x 190 at s = 1"""
    def r(a, b, c, e, col):
        d.rectangle([x + a * s, y + b * s, x + c * s, y + e * s], fill=col)
    if dash:
        dashed(d, [(x + a * s, y + b * s) for a, b in ((-170, 0), (-170, -128), (-138, -176), (138, -176), (170, -128), (170, 0))], width=8, dash=20)
        return
    r(-176, -146, 176, 6, INK)
    r(-146, -186, 146, -140, INK)
    r(-168, -44, 168, -2, (206, 150, 92))
    r(-168, -44, 168, -34, (238, 200, 142))
    r(-174, -64, 174, -44, (126, 160, 84))
    for i in range(7):
        r(-168 + i * 50, -48, -142 + i * 50, -36, (126, 160, 84))
    r(-160, -82, 160, -64, (196, 86, 78))
    r(-172, -98, 172, -82, (240, 196, 70))
    r(60, -84, 104, -62, (240, 196, 70))
    r(-168, -138, 168, -98, (206, 150, 92))
    r(-138, -178, 138, -138, (206, 150, 92))
    r(-124, -178, 124, -168, (232, 184, 124))
    for a, b, w in ((-104, -150, 44), (-30, -128, 30), (62, -156, 52), (112, -120, 34), (-140, -28, 40)):  # mould
        r(a, b, a + w, b + 18, (120, 176, 150))
        r(a + 8, b - 8, a + w - 10, b + 26, (120, 176, 150))
    r(-4, -236, 4, -178, (240, 224, 190))
    r(-15, -252, 15, -224, (110, 150, 70))


def exhibit(d, x, y, w, h, text=None):
    """stone block for an exhibit, y = ground"""
    d.rectangle([x - w / 2 - 18, y - h, x + w / 2 + 18, y - h + 34], fill=(236, 238, 246), outline=INK, width=5)
    d.rectangle([x - w / 2, y - h + 34, x + w / 2, y], fill=(206, 210, 226), outline=INK, width=5)
    if text:
        f = font(int(w * .15))
        for i, l in enumerate(text.split("\n")):
            d.text((x, y - h * .56 + i * w * .17), l, font=f, fill=INK, anchor="mm")


def tape(d, p, t, local):
    """security tape of a whole day in the museum, see CASES.md. span = [from, to] in hours, at, time, visits = [[hour, "in", "out" or "none", char], ...]"""
    a, b = p["span"]
    now = a + (b - a) * min(1, max(0, (local - p.get("at", 0)) / p.get("time", 5)))
    px, g, half = .47 * W, 1275, p.get("half", 1.2)  # half = hours a visitor needs for one way
    ds = 1.15
    exhibit(d, px, g, 250, 230, "SANDWICH\n1826")
    # plant that is eaten during the day, from the top to the bottom
    f = min(1, max(0, (now - 9) / 9))
    q = .925 * W
    d.rectangle([q - 44, g - 78, q + 44, g], fill=(150, 90, 70), outline=INK, width=5)
    top = g - 78 - 330 * (1 - .8 * f)
    d.rectangle([q - 6, top, q + 6, g - 78], fill=(90, 130, 80))
    for i in range(6):
        yy = g - 110 - i * 48
        if yy - 10 > top:
            sx = 1 if i % 2 else -1
            d.rectangle([min(q, q + sx * 56), yy - 14, max(q, q + sx * 56), yy + 14], fill=(120, 190, 110), outline=INK, width=4)
    deputy_goat(d, .715 * W, t, chew=True)
    where = [px, g - 230, 1.0]
    come = min(v[0] for v in p["visits"] if v[1] == "in")
    gone = min(v[0] for v in p["visits"] if v[1] == "out")
    show = come <= now <= gone
    for h, what, c in p["visits"]:
        k = (now - h) / half
        if abs(k) >= 1:
            continue
        near = min(1, (1 - abs(k)) / .72)  # stands still in the middle of the visit
        cx = -260 + (.17 * W + 260) * near
        c = dict(c, x=cx / W, y=g + 12 - abs(math.sin(near * 14)) * 12, scale=ds, still=True, emote="idle")
        character(d, c, t)
        carry = (what == "in" and k < 0) or (what == "out" and k > 0)
        if carry:
            s = min(1, max(0, (.28 - abs(k)) / .2)) if abs(k) < .28 else 0
            where = [cx + (px - cx) * s, g - 100 * ds + 44 + (100 * ds - 274) * s - 130 * math.sin(math.pi * s), .86 + .14 * s]
            show = True
        if what == "none":  # feather duster
            zz = math.sin(t * 16) * 14 if near >= 1 else 0
            hx, hy = cx + 82 * ds, g - 100 * ds
            d.line([hx, hy, hx + 70, hy - 90 + zz], fill=(130, 86, 50), width=12)
            d.ellipse([hx + 34, hy - 180 + zz, hx + 128, hy - 78 + zz], fill=(240, 200, 220), outline=INK, width=5)
    if show:
        sandwich(d, where[0], where[1], where[2] * .78)
    d.rectangle([0, 742, 178, 762], fill=(120, 84, 60), outline=INK, width=4)
    sprite(d, 92, 700, "telephone", 7)
    # grey picture of an old camera with lines, date and time are not touched
    img = d._image
    v = np.asarray(img.convert("L")).astype(np.float32)
    v[::6] *= .86
    v[1::6] *= .86
    band = int((t * 260) % (H + 300)) - 150
    v[max(0, band):max(0, band + 90)] *= 1.12
    v = np.clip(v * 1.25 + 8, 0, 255)
    img.paste(Image.fromarray(np.stack([v * .84, v * .98, v * .90], -1).astype(np.uint8)))
    m = int(round(now * 60))
    for a0, b0, sx, sy in ((40, 336, 1, 1), (W - 40, 336, -1, 1)):
        d.line([a0, b0 + 70 * sy, a0, b0, a0 + 70 * sx, b0], fill=(240, 250, 244), width=9)
    d.text((66, 392), f"{m // 60:02d}:{m % 60:02d}", font=font(66), fill=(250, 255, 252), anchor="lm", stroke_width=6, stroke_fill=(20, 26, 24))
    d.text((W - 66, 392), "CAM 1", font=font(50), fill=(250, 255, 252), anchor="rm", stroke_width=6, stroke_fill=(20, 26, 24))


def shaking(p, local):
    """offset -1 to 1 while something is shaken, 0 in between. p["at"] = start times in the scene, p["len"] = seconds of one shake"""
    for a in p.get("at", []):
        q = local - a
        if 0 <= q < p.get("len", .55):
            return math.cos(q * 2 * math.pi * 6)
    return 0


def held(d, x, y, s, kind):
    """thing in the hand of a shaker, x, y = hand"""
    def r(a, b, c, e, col, o=True):
        d.rectangle([x + a * s, y + b * s, x + c * s, y + e * s], fill=col, outline=INK if o else None, width=max(2, int(4 * s)))
    if kind == "maraca":
        r(-9, -40, 9, 62, (150, 98, 58))
        d.ellipse([x - 56 * s, y - 158 * s, x + 56 * s, y - 30 * s], fill=(236, 122, 60), outline=INK, width=max(2, int(4 * s)))
        r(-54, -106, 54, -86, (250, 214, 90), False)
        for a in (-34, -8, 18):
            r(a, -136, a + 14, -122, (250, 240, 220), False)
            r(a, -72, a + 14, -58, (250, 240, 220), False)
    elif kind == "cocktail":
        r(-38, -84, 38, 40, (196, 204, 220))
        r(-46, -98, 46, -78, (150, 160, 184))
        r(-30, -134, 30, -96, (196, 204, 220))
        r(-16, -156, 16, -132, (150, 160, 184))
        r(-26, -70, -14, 28, (240, 244, 252), False)
    elif kind == "gift":
        r(-62, -120, 62, 0, (86, 150, 214))
        r(-10, -120, 10, 0, (250, 214, 90), False)
        r(-62, -70, 62, -52, (250, 214, 90), False)
        r(-34, -146, -4, -120, (250, 214, 90))
        r(4, -146, 34, -120, (250, 214, 90))


_skyline = {}


def silhouette(paint):
    """mask of everything that paint(draw) draws"""
    key_col = (255, 0, 255)
    lay = Image.new("RGB", (W, H), key_col)
    paint(ImageDraw.Draw(lay))
    return np.any(np.array(lay) != key_col, axis=2)


# seven stars each, in steps to the right and down; big_chair is the real constellation, the others only look a bit like it
STARS = {
    "big_chair": [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3)],
    "one_leg": [(0, -1), (0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 3)],
    "stool": [(1, 0), (1, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3)],
}


def star_points(kind, x, y, u, rot=0):
    """places of the stars around the centre x, y, u = one step, rot = degrees against the clock"""
    pts = STARS[kind]
    cx, cy = (min(v[i] for v in pts) / 2 + max(v[i] for v in pts) / 2 for i in (0, 1))
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(x + u * ((a - cx) * c + (b - cy) * s), y + u * ((b - cy) * c - (a - cx) * s)) for a, b in pts]


def star(d, x, y, r, col=(255, 240, 170)):
    """a glowing star with four points"""
    light(d, x, y, r * 2, (255, 226, 130), .6)
    d.polygon([(x + (r if i % 2 == 0 else r * .34) * math.cos(i * math.pi / 4), y + (r if i % 2 == 0 else r * .34) * math.sin(i * math.pi / 4)) for i in range(8)], fill=col)


def constellation(d, kind, x, y, u, rot, t, lines=False, dash=False, r=.4):
    pts = star_points(kind, x, y, u, rot)
    if lines or dash:
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (4, 6)):
            if dash:
                dashed(d, [pts[a], pts[b]], fill=(150, 160, 214), width=5, dash=16)
            else:
                d.line([pts[a], pts[b]], fill=(150, 220, 255), width=max(4, int(u * .1)))
    for i, (a, b) in enumerate(pts):
        if dash:
            q = u * r * .8
            dashed(d, [(a + q * math.cos(k * math.pi / 8), b + q * math.sin(k * math.pi / 8)) for k in range(17)], width=6, dash=12)
        else:
            star(d, a, b, u * r * (1 + .1 * math.sin(t * 5 + i * 2)))


def star_hotel(d, x, y, s, t):
    """dark hotel, y = ground, seven lit windows: the big chair, lying on its back"""
    u = 62 * s
    w, top = 6.5 * u, y - 7.2 * u
    d.rectangle([x - w / 2, top, x + w / 2, y], fill=(92, 84, 132), outline=INK, width=max(3, int(5 * s)))
    d.rectangle([x - w / 2 - 12 * s, top - 14 * s, x + w / 2 + 12 * s, top + 14 * s], fill=(134, 122, 176))
    for sx in (-1, 1):
        d.rectangle([x + sx * u * 1.5 - 5 * s, top - 40 * s, x + sx * u * 1.5 + 5 * s, top - 10 * s], fill=INK)
    d.rectangle([x - u * 2.1, top - 106 * s, x + u * 2.1, top - 32 * s], fill=(196, 52, 74), outline=INK, width=max(3, int(5 * s)))
    d.text((x, top - 69 * s), "HOTEL", font=font(int(58 * s)), fill=(255, 255, 255), anchor="mm")
    cx, cy = x, y - 4.4 * u  # centre of the chair
    lit = star_points("big_chair", cx, cy, u, 90)
    for j in range(-2, 2):
        for i in range(6):
            a, b = x + (i - 2.5) * u, cy + (j + 1) * u - u
            on = any(abs(a - p) < 2 and abs(b - q) < 2 for p, q in lit)
            d.rectangle([a - u * .36, b - u * .38, a + u * .36, b + u * .38], fill=(255, 206, 96) if on else (46, 42, 78), outline=(60, 54, 96), width=max(2, int(4 * s)))
    for i, (a, b) in enumerate(lit):
        star(d, a, b, u * .4 * (1 + .1 * math.sin(t * 5 + i * 2)))
    d.rectangle([x - u * .6, y - u * 1.7, x + u * .6, y], fill=(134, 74, 60), outline=INK, width=max(3, int(5 * s)))
    d.rectangle([x + u * .3, y - u * .85, x + u * .42, y - u * .7], fill=YELLOW)


def gown(d, x, y, s, t, c):
    """film star on a hidden step in a huge evening gown, y = ground"""
    character(d, dict(c, x=x / W, y=y - 150 * s, scale=s, still=True), t)
    top = y - 150 * s - 150 * s
    col, dk = (64, 40, 110), (50, 30, 90)
    d.polygon([(x - 47 * s, top - 40 * s), (x + 47 * s, top - 40 * s), (x + 60 * s, top + 40 * s), (x + 150 * s, y), (x - 150 * s, y), (x - 60 * s, top + 40 * s)], fill=col)
    for i in (-2, -1, 1, 2):
        d.line([x + i * 24 * s, top + 60 * s, x + i * 56 * s, y], fill=dk, width=max(3, int(6 * s)))
    constellation(d, "one_leg", x, y - 150 * s, 52 * s, 0, t)


def star_pizza(d, x, y, r, t):
    """pizza with seven glowing olives, y = centre"""
    d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 140, 70), outline=INK, width=max(3, int(r * .035)))
    d.ellipse([x - r * .87, y - r * .87, x + r * .87, y + r * .87], fill=(206, 66, 48))
    d.ellipse([x - r * .81, y - r * .81, x + r * .81, y + r * .81], fill=(240, 186, 92))
    for a, b, q in ((-.55, -.3, .11), (.5, -.5, .1), (.1, .62, .1), (-.2, -.66, .08), (.68, .12, .08), (-.62, .34, .08)):
        d.ellipse([x + (a - q) * r, y + (b - q) * r, x + (a + q) * r, y + (b + q) * r], fill=(222, 120, 66))
    u = r * .38
    for a, b in star_points("stool", x, y, u, -35):
        d.ellipse([a - u * .46, b - u * .46, a + u * .46, b + u * .46], fill=(56, 60, 44))
    constellation(d, "stool", x, y, u, -35, t)


def horse_outline(d, x, y, s):
    """white dashed outline of the invisible horse, x = middle of the body, y = hoofs, looks to the right"""
    key = ("horse", x, y, s)
    if key not in _skyline:
        m = Image.fromarray((silhouette(lambda q: zebra(q, x, y, s, 1, True)) * 255).astype(np.uint8))
        w = 2 * int(3 + 3 * s) + 1
        edge = np.array(m.filter(ImageFilter.MaxFilter(w))) > np.array(m.filter(ImageFilter.MinFilter(3)))
        yy, xx = np.mgrid[0:H, 0:W]
        _skyline[key] = Image.fromarray((edge & ((xx + yy) % 44 < 28) * True).astype(np.uint8) * 255)
    d._image.paste((255, 255, 255), (0, 0), _skyline[key])


def rain_tops(spec):
    """for every pixel column: where the rain is stopped by a person, by an invisible horse or by a box, else H"""
    r = spec["rain"] if isinstance(spec["rain"], dict) else {}
    key = json.dumps([r, spec.get("chars", [])], sort_keys=True)
    if key not in _skyline:
        def paint(q):
            for c in spec.get("chars", []):
                character(q, {**{k: v for k, v in c.items() if k not in ("tag", "bubble")}, "still": True}, 1)
            for h in r.get("horses", []):
                zebra(q, h["x"] * W, h["y"], h["s"], 1, True)
            for a, b, c in r.get("boxes", []):
                q.rectangle([a * W, c, b * W, FOOT], fill=INK)
        m = silhouette(paint)
        _skyline[key] = np.where(m.any(axis=0), m.argmax(axis=0), H)
    return _skyline[key]


def wet_ground(d, spec):
    """the ground is wet and darker, only below people, boxes and invisible horses it stays dry"""
    r = spec["rain"] if isinstance(spec["rain"], dict) else {}
    for h in r.get("horses", []):
        x, y, s = h["x"] * W, h["y"], h["s"]
        d.rectangle([x - 160 * s, y - 14 * s, x + 190 * s, y + 20 * s], fill=(88, 138, 94))
        d.rectangle([x - 130 * s, y - 24 * s, x + 160 * s, y + 30 * s], fill=(88, 138, 94))


def rain(d, spec, t):
    """drops fall straight down and burst on whatever they hit first"""
    r = spec["rain"] if isinstance(spec["rain"], dict) else {}
    tops, rnd = rain_tops(spec), random.Random(21)
    n, v, col = r.get("n", 270), 1500, (222, 238, 252)
    for i in range(n):
        x = int((i + rnd.random()) * W / n)
        end = min(tops[x], rnd.randint(r.get("ground", 1130), 1400))
        cycle = (end + 260) / v
        q = (t + rnd.random() * 9) % cycle * v
        if q < end:
            d.rectangle([x - 2, max(0, q - 54), x + 2, q], fill=col)
        else:  # splash
            a = (q - end) / 260
            w, h = 6 + 20 * a, 22 * math.sin(math.pi * min(1, a * 1.1))
            for sx in (-1, 1):
                d.rectangle([x + sx * w - 3, end - h - 6, x + sx * w + 3, end - h], fill=(255, 255, 255))


# ---------------------------------------------------------------- case 054: a stolen hill and three photos from somewhere steep
STEEP_C = (1500, 1500)  # middle of a photo on the big flat canvas, the ground is 270 below
STEEP_W = 905  # so many canvas pixels fit into the width of a photo


def _below(poly, cx, cy, slope):
    """the part of a polygon below the line through cx, cy (surface of a liquid)"""
    f = lambda q: q[1] - (cy + (q[0] - cx) * slope)
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        fa, fb = f(a), f(b)
        if fa >= 0:
            out.append(a)
        if (fa >= 0) != (fb >= 0):
            k = fa / (fa - fb)
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    return out


def _vessel(d, x, y, kind, slope):
    """glass with something to drink (or a fish) in it, y = bottom, slope = how the surface lies compared with the table"""
    if kind == "bowl":
        pts = [(x + 142 * math.cos(math.radians(a)), y - 112 + 118 * math.sin(math.radians(a))) for a in range(-48, 229, 6)]
        col, top = (92, 176, 232), (176, 224, 250)
    elif kind == "jug":
        pts = [(x - 92, y - 250), (x + 92, y - 250), (x + 116, y), (x - 116, y)]
        col, top = (252, 252, 250), (206, 210, 224)
        d.line([(x - 98, y - 206), (x - 158, y - 206), (x - 168, y - 70), (x - 108, y - 60)], fill=INK, width=30, joint="curve")
        d.line([(x - 98, y - 206), (x - 158, y - 206), (x - 168, y - 70), (x - 108, y - 60)], fill=(206, 226, 236), width=16, joint="curve")
    else:
        pts = [(x - 112, y - 250), (x + 112, y - 250), (x + 112, y), (x - 112, y)]
        col, top = (250, 214, 70), (255, 240, 170)
    d.polygon(pts, fill=(214, 232, 240))
    cy = y - 128
    liq = _below(pts, x, cy, slope)
    d.polygon(liq, fill=col)
    e = [q for q in liq if abs(q[1] - (cy + (q[0] - x) * slope)) < .5]
    if len(e) >= 2:
        d.line([min(e), max(e)], fill=top, width=12)
    if kind == "bowl":
        sprite(d, x + 8, y - 60, "fish", 8, {"B": (244, 130, 50), "C": (244, 130, 50)})
    if kind == "jar":
        d.ellipse([x - 88, y - 92, x - 18, y - 22], fill=(255, 236, 130), outline=(236, 180, 40), width=8)
        d.ellipse([x + 14, y - 74, x + 74, y - 14], fill=(255, 236, 130), outline=(236, 180, 40), width=8)
    d.line(pts + [pts[0]] if kind != "bowl" else pts, fill=INK, width=8, joint="curve")
    d.line([(x + 62, y - 220), (x + 62, y - 180)] if kind != "bowl" else [(x + 78, y - 176), (x + 92, y - 156)], fill=(255, 255, 255), width=10)


COW = ["..T......T....................", "..WWWWWWWW....................", "SSWKWWKWWSSWWWWKKKWWWWWWWWWWW.", "..WWWWWWWWWWWWKKKKKWWWWKKWWWWW", "..PPPPPPWWWWWWKKKKWWWWKKKKWWWW", "..PKPPKPWWWWWWWKKWWWWWWKKKWWWK",
       "..PPPPPPWWWWWWWWWWWWWWWWKWWW.K", ".........WWWWWWWWWWWWWWWWWWW.K", ".........WWW.WWW...PP.WWW.WWW.", ".........WWW.WWW......WWW.WWW.", ".........KKK.KKK......KKK.KKK."]
GNOME = ["....R....", "...RRR...", "..RRRRR..", "..TTTTT..", "..TKTKT..", "..WTTTW..", "..WWWWW..", ".BBWWWBB.", ".BBBWBBB.", ".BBBBBBB.", "..KKKKK..", "..NN.NN.."]
_steep = {}


def steep_canvas(kind, slope, char, phone=False):
    """the place of a photo, painted flat; slope of the drink compared with the table. captain, farmer or hiker (his garden)"""
    key = json.dumps([kind, slope, char, phone], sort_keys=True)
    if key in _steep:
        return _steep[key]
    cx, cy = STEEP_C
    gy = cy + 270
    img = Image.new("RGB", (3000, 3500), (150, 214, 246))
    d = ImageDraw.Draw(img)
    d._image = img
    rnd = random.Random(5)
    if kind == "captain":
        d.rectangle([0, 0, 3000, gy - 60], fill=(156, 108, 70))
        for a in range(0, 3000, 130):
            d.rectangle([a, 0, a + 8, gy - 60], fill=(130, 86, 56))
        d.rectangle([0, gy - 60, 3000, 3000], fill=(104, 70, 50))
        for b in range(gy - 60, 3000, 60):
            d.rectangle([0, b, 3000, b + 7], fill=(80, 52, 40))
        px, py = cx + 170, cy - 190
        d.ellipse([px - 128, py - 128, px + 128, py + 128], fill=(222, 178, 84), outline=INK, width=8)
        d.ellipse([px - 94, py - 94, px + 94, py + 94], fill=(38, 104, 160), outline=INK, width=8)
        sprite(d, px - 4, py + 16, "fish", 8)
        for a, b, r in ((46, -44, 11), (26, -62, 7), (58, -14, 7)):
            d.ellipse([px + a - r, py + b - r, px + a + r, py + b + r], outline=(190, 226, 246), width=5)
        d.rectangle([cx - 445, cy - 40, cx - 300, cy - 16], fill=(196, 140, 90), outline=INK, width=5)
        if phone:
            sprite(d, cx - 372, cy - 78, "telephone", 7)
        man, pot, vessel, top, leg = cx - 150, cx + 185, "bowl", (196, 140, 90), (150, 100, 64)
    else:
        green, dark, light_ = ((96, 164, 84), (74, 138, 70), (240, 240, 250)) if kind == "farmer" else ((124, 190, 100), (98, 164, 84), (250, 220, 110))
        for i in range(12):
            d.rectangle([0, 700 + 90 * i, 3000, 790 + 90 * i], fill=(150 + 6 * i, 214 + 2 * i, 246))
        d.rectangle([0, gy - 150, 3000, 3500], fill=green)
        d.rectangle([0, gy - 150, 3000, gy - 138], fill=tuple(min(255, v + 26) for v in green))
        for _ in range(520):
            a, b = rnd.randint(0, 2990), rnd.randint(gy - 120, 3480)
            d.rectangle([a, b, a + 9, b + 17], fill=rnd.choice((dark, dark, dark, light_)))
        if kind == "farmer":
            sprite(d, cx + 338, gy - 196, [q[::-1] for q in COW], 7)
            man, pot, vessel, top, leg = cx + 110, cx - 160, "jug", (178, 120, 76), (140, 90, 58)
        else:
            for a in range(cx - 1300, cx - 600, 74):  # his garden, all of it lies outside of the photo
                d.polygon([(a, gy - 90), (a, gy - 262), (a + 25, gy - 296), (a + 50, gy - 262), (a + 50, gy - 90)], fill=(250, 250, 252), outline=INK)
            d.rectangle([cx - 1300, gy - 220, cx - 602, gy - 192], fill=(250, 250, 252), outline=INK, width=4)
            sprite(d, cx - 760, gy + 20, GNOME, 21)
            hx = cx + 610
            d.rectangle([hx, gy - 700, hx + 900, gy - 40], fill=(244, 206, 150), outline=INK, width=8)
            d.polygon([(hx - 60, gy - 700), (hx + 200, gy - 1000), (hx + 960, gy - 1000), (hx + 960, gy - 700)], fill=(196, 84, 70), outline=INK)
            d.rectangle([hx + 70, gy - 390, hx + 260, gy - 40], fill=(80, 130, 170), outline=INK, width=8)
            d.ellipse([hx + 214, gy - 220, hx + 238, gy - 196], fill=YELLOW)
            d.rectangle([hx + 80, gy - 630, hx + 250, gy - 470], fill=(180, 224, 244), outline=INK, width=8)
            d.line([(hx + 165, gy - 630), (hx + 165, gy - 470)], fill=INK, width=8)
            man, pot, vessel, top, leg = cx - 150, cx + 185, "jar", (214, 84, 74), (240, 240, 244)
    character_at(d, char, man, gy + 10, 1.75)
    ty = gy - 145
    for a in (-190, 160):
        d.rectangle([pot + a, ty + 20, pot + a + 30, gy + 60], fill=leg, outline=INK, width=6)
    d.rectangle([pot - 225, ty, pot + 225, ty + 34], fill=top, outline=INK, width=7)
    _vessel(d, pot, ty, vessel, slope)
    _steep[key] = img
    return img


def steep_view(canvas, w, h, tilt, k, cy=0):
    """cut a w x h picture out of the canvas, turned by tilt degrees (positive = the ground rises to the right), k = pixels per canvas pixel"""
    a = math.radians(tilt)
    c, s = math.cos(a) / k, math.sin(a) / k
    X, Y = STEEP_C
    oy = h / 2 + cy
    return canvas.transform((w, h), Image.AFFINE, (c, -s, X - c * w / 2 + s * oy, s, c, Y - s * w / 2 - c * oy), Image.BICUBIC)


_steep_photos = {}


def steep_photo(d, p, x, y):
    w, h, tilt = p.get("w", 480), p.get("h", 330), p["tilt"]
    key = json.dumps(p, sort_keys=True)
    if key not in _steep_photos:
        slope = 0 if p.get("fake") else math.tan(math.radians(tilt))
        big = steep_view(steep_canvas(p["kind"], slope, p["char"], p.get("phone", False)), w * 2, h * 2, tilt, 2 * w / STEEP_W, 2 * p.get("down", 0))
        _steep_photos[key] = big.resize((w, h), Image.LANCZOS)
    x0, y0 = int(x - w / 2), int(y - h / 2)
    b = max(44, int(w * .1))
    d.rectangle([x0 - 4, y0 + 2, x0 + w + 14, y0 + h + b + 4], fill=(140, 98, 62))
    d.rectangle([x0 - 12, y0 - 12, x0 + w + 12, y0 + h + b], fill=(250, 250, 250))
    d._image.paste(_steep_photos[key], (x0, y0))
    d.text((x, y0 + h + b * .48), p.get("label", ""), font=font(int(b * .72)), fill=INK, anchor="mm")
    d.ellipse([x - 13, y0 - 24, x + 13, y0 + 2], fill=(214, 54, 54), outline=INK, width=3)


def untilt(d, p, x, y, local):
    """fills the picture: the tilted photo is turned back until its ground is flat, then everything around it appears"""
    w, h, tilt = p.get("w", 560), p.get("h", 487), p["tilt"]
    a = min(1, max(0, (local - p.get("at", .35)) / p.get("time", .9)))
    a = a * a * (3 - 2 * a)
    img = d._image
    view = steep_view(steep_canvas(p["kind"], 0, p["char"]), W, H, tilt * (1 - a), w / STEEP_W, cy=y - H / 2)
    r = math.radians(tilt * a)
    fr = [(x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r)) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    m = Image.new("L", (W, H), int(255 * min(1, max(0, a * 1.6 - .6))))
    ImageDraw.Draw(m).polygon(fr, fill=255)
    img.paste(view, (0, 0), m)
    d.line(fr + fr[:2], fill=(250, 250, 250), width=16, joint="curve")


def hill(d, x, y, w, h, missing=False, road=True):
    """round hill with a soapbox track, y = foot"""
    f = lambda q: (x + q * w / 2, y - h * (.5 + .5 * math.cos(math.pi * q)))
    pts = [f(i / 30) for i in range(-30, 31)]
    if missing:
        d.rectangle([x - w / 2, y - 6, x + w / 2, y + 26], fill=(150, 112, 78))
        for i in range(0, 60, 2):
            d.line([pts[i], pts[i + 1]], fill=(255, 255, 255), width=12)
        return
    d.polygon(pts, fill=(96, 168, 86))
    d.line(pts, fill=(140, 206, 118), width=12, joint="curve")
    rnd = random.Random(3)
    for _ in range(int(w / 14)):
        q = rnd.uniform(-.8, .8)
        a, b = f(q)
        b = rnd.uniform(b + 20, y - 16) if y - b > 50 else b + 14
        d.rectangle([a, b, a + 8, b + 15], fill=rnd.choice(((74, 140, 70), (74, 140, 70), (240, 226, 120))))


def soapbox(d, p, x, y):
    """soapbox racer that drives to the right, y = ground, s, char = driver, goat = Deputy Goat drives, num"""
    s = p.get("s", 1)
    if p.get("char"):
        character_at(d, p["char"], x - 20 * s, y - 52 * s, 1.15 * s)
    d.polygon([(x - 190 * s, y - 170 * s), (x + 70 * s, y - 150 * s), (x + 230 * s, y - 90 * s), (x + 230 * s, y - 40 * s), (x - 190 * s, y - 40 * s)], fill=(236, 120, 60), outline=INK, width=max(3, int(7 * s)))
    d.rectangle([x - 190 * s, y - 100 * s, x + 200 * s, y - 84 * s], fill=(250, 240, 220))
    d.ellipse([x - 118 * s, y - 154 * s, x - 22 * s, y - 58 * s], fill=(255, 255, 255), outline=INK, width=max(2, int(5 * s)))
    d.text((x - 70 * s, y - 106 * s), p.get("num", "7"), font=font(int(62 * s)), fill=INK, anchor="mm")
    for a in (-130, 150):
        r = 50 * s
        d.ellipse([x + a * s - r, y - 2 * r, x + a * s + r, y], fill=(60, 60, 74), outline=INK, width=max(2, int(5 * s)))
        d.ellipse([x + a * s - r * .45, y - 1.45 * r, x + a * s + r * .45, y - .55 * r], fill=(220, 220, 228))


def letter_note(d, x, y, u, rows):
    """sheet of paper with a square of letters, x, y = centre, u = size of one letter field"""
    n = len(rows)
    a = n * u / 2 + u * .22
    d.rectangle([x - a + u * .08, y - a + u * .1, x + a + u * .08, y + a + u * .1], fill=(40, 28, 40))
    d.rectangle([x - a, y - a, x + a, y + a], fill=(252, 248, 232), outline=INK, width=max(3, int(u * .05)))
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            d.text((x + (i - (n - 1) / 2) * u, y + (j - (n - 1) / 2) * u), ch, font=font(int(u * .66)), fill=INK, anchor="mm")


_slices = {}


def cheese_slice(d, x, y, u, holes, n=4):
    """square slice of cheese with real holes, u = size of one field, holes = list of [row, column]"""
    key = (round(u, 2), json.dumps(holes))
    if key not in _slices:
        k, q = 3, u * 3
        c = int(n * q / 2 + q * .42)
        lay = Image.new("RGBA", (2 * c, 2 * c), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        a = n * q / 2 + q * .22
        o = max(6, int(q * .05))
        ld.rounded_rectangle([c - a, c - a + q * .12, c + a, c + a + q * .16], radius=q * .2, fill=(214, 150, 36, 255), outline=INK + (255,), width=o)
        ld.rounded_rectangle([c - a, c - a, c + a, c + a], radius=q * .2, fill=(252, 208, 74, 255), outline=INK + (255,), width=o)
        for r, i in holes:
            hx, hy, w = c + (i - (n - 1) / 2) * q, c + (r - (n - 1) / 2) * q, q * .43
            ld.ellipse([hx - w - o, hy - w - o, hx + w + o, hy + w + o], fill=(200, 134, 30, 255))
            ld.ellipse([hx - w, hy - w, hx + w, hy + w], fill=(0, 0, 0, 0))
        _slices[key] = lay.resize((2 * c // k, 2 * c // k), Image.LANCZOS)
    lay = _slices[key]
    d._image.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)


TIP = ((-.62, 0), (-.5, -.42), (-.26, -.6), (-.12, -1.02), (.1, -1.12), (.24, -.7), (.46, -.5), (.62, 0))


def ice_tip(d, x, y, s, dash=False):
    """tip of the iceberg, y = bottom edge, s = 1 is 250 pixels wide, dash = only the outline"""
    pts = [(x + a * 200 * s, y + b * 200 * s) for a, b in TIP]
    if dash:
        dashed(d, pts, fill=(34, 62, 120), width=10, dash=24)
        return
    d.polygon(pts, fill=(226, 246, 255))
    d.polygon([pts[3], pts[4], pts[5], pts[6], pts[7], (x + 20 * s, y)], fill=(170, 216, 242))
    d.line(pts + [pts[0], pts[1]], fill=INK, width=max(3, int(7 * s)), joint="curve")


def iceberg(d, x, y, s, missing=False, far=False):
    """iceberg in the sea, y = water level, the bigger part shines through the water, missing = the tip is only an outline, far = nothing below the water"""
    def q(l):
        return [(x + a * s, y + b * s) for a, b in l]
    if not far:
        d.polygon(q([(-400, 0), (-450, 120), (-330, 290), (-120, 400), (130, 370), (340, 250), (440, 110), (390, 0)]), fill=(112, 186, 222))
    if not far:
        d.polygon(q([(-300, 40), (-330, 130), (-200, 260), (-60, 180), (-120, 40)]), fill=(140, 206, 234))
    body = q([(-400, 0), (-350, -150), (-250, -190), (-190, -300), (190, -300), (250, -210), (340, -140), (390, 0)])
    d.polygon(body, fill=(226, 246, 255))
    d.polygon(q([(60, -300), (190, -300), (250, -210), (340, -140), (390, 0), (130, 0), (170, -140)]), fill=(170, 216, 242))
    d.line(body, fill=INK, width=max(3, int(7 * s)), joint="curve")
    d.rectangle([x - 440 * s, y - 5, x + 430 * s, y + 7], fill=(244, 250, 255))
    ice_tip(d, x, y - 300 * s - (14 if missing else 0), 1.53 * s, dash=missing)


def penguin(d, x, y, s, t, talk=False):
    """y = feet"""
    b = abs(math.sin(t * 5)) * 6 * s
    def r(a, c, e, f, col, o=False):
        d.rectangle([x + a * s, y + c * s - b, x + e * s, y + f * s - b], fill=col, outline=INK if o else None)
    k, w = (44, 48, 72), (250, 250, 250)
    for a in (-52, 10):
        d.rectangle([x + a * s, y - 18 * s, x + (a + 42) * s, y], fill=(244, 160, 50))
    r(-78, -210, 78, -14, k)
    r(-62, -300, 62, -200, k)
    r(-52, -186, 52, -14, w)
    r(-46, -266, 46, -200, w)
    fl = 26 * math.sin(t * 12) if talk else 0
    for sx in (-1, 1):
        a, c = sx * 78, sx * 108
        r(min(a, c), -196 - max(0, fl), max(a, c), -84 - max(0, fl), k)
    for a in (-34, 18):
        r(a, -256, a + 16, -234, (30, 30, 50))
    o = 12 * abs(math.sin(t * 12)) if talk else 0
    r(-18, -232, 18, -214, (244, 160, 50))
    r(-14, -214, 14, -208 + o, (206, 120, 40))


def coffee_pot(d, x, y, s, tip=False):
    """steel coffee pot, y = bottom, tip = the lid is open and the tip of the iceberg looks out"""
    def r(a, c, e, f, col):
        d.rectangle([x + a * s, y + c * s, x + e * s, y + f * s], fill=col, outline=INK, width=max(2, int(5 * s)))
    if tip:
        ice_tip(d, x, y - 190 * s, .82 * s)
    r(60, -170, 112, -150, (60, 58, 80))
    r(94, -170, 114, -60, (60, 58, 80))
    r(60, -80, 112, -60, (60, 58, 80))
    d.polygon([(x - 60 * s, y - 90 * s), (x - 116 * s, y - 180 * s), (x - 92 * s, y - 190 * s), (x - 56 * s, y - 140 * s)], fill=(190, 196, 214), outline=INK)
    r(-70, -200, 70, 0, (206, 212, 228))
    r(-70, -34, 70, 0, (150, 156, 180))
    d.rectangle([x - 52 * s, y - 180 * s, x - 34 * s, y - 50 * s], fill=(244, 247, 252))
    if not tip:
        r(-60, -226, 60, -198, (150, 156, 180))
        r(-14, -250, 14, -224, (60, 58, 80))


def coal_shovel(d, x, y, s):
    """shovel that stands on its handle with glowing coal on top, y = ground"""
    d.rectangle([x - 9 * s, y - 330 * s, x + 9 * s, y], fill=(150, 98, 58), outline=INK, width=max(2, int(4 * s)))
    for a, b, c in ((-40, -410, 22), (6, -416, 26), (-14, -436, 24)):
        d.rectangle([x + (a - c) * s, y + (b - c) * s, x + (a + 2 * c) * s, y + (b + c) * s], fill=(236, 96, 40), outline=INK, width=max(2, int(4 * s)))
    d.rectangle([x - 70 * s, y - 400 * s, x + 70 * s, y - 318 * s], fill=(120, 124, 146), outline=INK, width=max(2, int(5 * s)))


def liner(d, x, y, s, t):
    """cruise ship from the side, sails to the right, y = water level"""
    def r(a, c, e, f, col):
        d.rectangle([x + a * s, y + c * s, x + e * s, y + f * s], fill=col, outline=INK, width=max(2, int(5 * s)))
    for i in range(5):
        q = (t * .5 + i / 5) % 1
        for a in (-150, 60):
            z = (24 + 40 * q) * s
            cx, cy = x + (a - 190 * q) * s, y - (440 + 150 * q) * s
            d.ellipse([cx - z, cy - z, cx + z, cy + z], fill=(226, 230, 240))
    for a in (-190, 20):
        r(a, -420, a + 90, -270, (214, 54, 54))
        r(a, -430, a + 90, -396, (44, 46, 74))
    r(-300, -290, 250, -200, (250, 250, 250))
    r(-370, -210, 320, -120, (250, 250, 250))
    for j, (a, n) in enumerate(((-270, 9), (-340, 11))):
        for i in range(n):
            r(a + i * 58, -262 + 82 * j, a + i * 58 + 30, -232 + 82 * j, (112, 190, 226))
    d.polygon([(x + a * s, y + b * s) for a, b in ((-440, -130), (470, -130), (380, 0), (-400, 0))], fill=(44, 58, 104), outline=INK)
    d.rectangle([x - 426 * s, y - 108 * s, x + 446 * s, y - 92 * s], fill=(250, 210, 80))
    d.rectangle([x - 470 * s, y - 4, x + 450 * s, y + 10], fill=(244, 250, 255))


HEAT = ((0, (20, 40, 150)), (.18, (36, 104, 236)), (.38, (74, 200, 226)), (.55, (250, 226, 84)), (.75, (246, 140, 40)), (.92, (226, 44, 40)), (1, (255, 120, 96)))


def heat_colour(v):
    xs = [a for a, _ in HEAT]
    return np.stack([np.interp(v, xs, [c[i] for _, c in HEAT]) for i in range(3)], -1)


def heatcam(d, p, t, local):
    """picture of a heat camera that fills the screen. items = [{"heat": 0 cold to 1 hot, "char": person or "prop": prop, "name": label under it}]"""
    img = d._image
    v = np.full((H, W, 3), (40, 32, 62), np.float32)
    v[1235:] = (52, 42, 76)
    for it in p["items"]:
        lay = Image.new("RGB", (W, H), (255, 0, 255))
        ld = ImageDraw.Draw(lay)
        ld._image = lay
        if it.get("char"):
            character(ld, it["char"], t)
        else:
            prop(ld, it["prop"], t, local, 1)
        a = np.asarray(lay).astype(np.float32)
        m = np.any(a != (255, 0, 255), axis=2)
        lum = a[m] @ np.array([.3, .59, .11], np.float32) / 255
        v[m] = heat_colour(np.clip(it["heat"] + (lum - .6) * .1, 0, 1)) * (.66 + .4 * lum[:, None])
    v[::6] *= .88
    v[1::6] *= .88
    img.paste(Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)))
    for a0, b0, sx, sy in ((40, 336, 1, 1), (W - 40, 336, -1, 1)):
        d.line([a0, b0 + 70 * sy, a0, b0, a0 + 70 * sx, b0], fill=(240, 250, 244), width=9)
    if p.get("bar") == 0:
        return
    x0, x1, yy = .2 * W, .8 * W, p.get("bar", 660)
    n = 60
    for i in range(n):
        c = tuple(int(q) for q in heat_colour(np.array(i / n)))
        d.rectangle([x0 + (x1 - x0) * i / n, yy, x0 + (x1 - x0) * (i + 1) / n, yy + 34], fill=c)
    d.rectangle([x0, yy, x1, yy + 34], outline=(240, 250, 244), width=5)
    d.text((x0, yy - 34), "COLD", font=font(46), fill=(150, 200, 255), anchor="lm", stroke_width=6, stroke_fill=(20, 16, 34))
    d.text((x1, yy - 34), "HOT", font=font(46), fill=(255, 130, 110), anchor="rm", stroke_width=6, stroke_fill=(20, 16, 34))
    f = font(34)
    for it in p["items"]:
        if it.get("name"):
            cx = (it.get("char") or it["prop"])["x"] * W
            tw = d.textlength(it["name"], font=f)
            d.rectangle([cx - tw / 2 - 14, 1268, cx + tw / 2 + 14, 1316], fill=(250, 250, 250), outline=INK, width=4)
            d.text((cx, 1292), it["name"], font=f, fill=INK, anchor="mm")


def prop(d, p, t, local, dur):
    k = p["t"]
    x = p.get("x", .5) * W
    y = p.get("y", 1190)
    if k == "horse_outline":  # the invisible horse as a dashed line, y = hoofs, s, at = second at which it appears
        if local >= p.get("at", 0):
            horse_outline(d, x, y, p.get("s", 1))
        return
    if k == "letter_note":  # secret note, x, y = centre, u = size of a field, rows = four words of four letters
        letter_note(d, x, y, p.get("u", 100), p["rows"])
        return
    if k == "cheese_slice":  # slice with holes to look through, y = centre, u, holes = list of [row, column], label, to = [fx, y] it slides there, at, time
        if p.get("to"):
            a = ease((local - p.get("at", .3)) / p.get("time", .8))
            x, y = x + (p["to"][0] * W - x) * a, y + (p["to"][1] - y) * a
        u = p.get("u", 100)
        cheese_slice(d, x, y, u, p["holes"])
        if p.get("label"):
            f = font(p.get("label_size", 36))
            tw, b = d.textlength(p["label"], font=f), y + 2.22 * u + 56
            d.rectangle([x - tw / 2 - 16, b - 28, x + tw / 2 + 16, b + 28], fill=(255, 255, 255), outline=INK, width=4)
            d.text((x, b), p["label"], font=f, fill=INK, anchor="mm")
        return
    if k == "heatcam":
        heatcam(d, p, t, local)
        return
    if k == "iceberg":
        iceberg(d, x, y, p.get("s", 1), p.get("missing", False), p.get("far", False))
        return
    if k == "ice_tip":
        ice_tip(d, x, y, p.get("s", 1), p.get("dash", False))
        return
    if k == "penguin":
        penguin(d, x, y, p.get("s", 1), t, p.get("talk", False))
        return
    if k == "coffee_pot":
        coffee_pot(d, x, y, p.get("s", 1), p.get("tip", False))
        return
    if k == "coal_shovel":
        coal_shovel(d, x, y, p.get("s", 1))
        return
    if k == "liner":
        liner(d, x + p.get("go", 0) * local, y, p.get("s", 1), t)
        return
    if k == "eye_chart":  # board of an optician, y = ground, s
        s = p.get("s", 1)
        d.rectangle([x - 10 * s, y - 300 * s, x + 10 * s, y], fill=(120, 78, 48))
        d.rectangle([x - 100 * s, y - 640 * s, x + 100 * s, y - 250 * s], fill=(250, 250, 250), outline=INK, width=max(3, int(6 * s)))
        for l, a, z in (("E", 565, 120), ("F P", 465, 74), ("T O Z", 392, 50), ("L P E D", 334, 36), ("H O R S E", 288, 26)):
            d.text((x, y - a * s), l, font=font(int(z * s)), fill=INK, anchor="mm")
        return
    if k == "sprite":
        by = math.sin(t * 5 + x) * 5 if p.get("float") else 0
        if p.get("swing"):  # hangs on a string from above and moves left and right, swing = fraction of the width
            x += p["swing"] * W * math.sin(t * SWING)
            d.rectangle([x - 3, 0, x + 3, y - 3 * p.get("px", 10)], fill=(235, 235, 240))
        sprite(d, x, y + by, p.get("grid") or p["name"], p.get("px", 10), p.get("pal"), p.get("ghost", False))
    elif k == "yarn":  # ball of wool, y = centre, r, color = purple, yellow or green, cut = sliced open and all layers visible
        yarn(d, x, y, p.get("r", 120), p.get("color", "purple"), p.get("cut", False))
    elif k == "scarf":  # striped scarf that hangs from y, w, h, left = [from, to] unravels between at and at + time, ball = [fx, y, r] or to = [fx, y], dash
        a, b = p.get("left", [1, 1])
        f = min(1, max(0, (local - p.get("at", .3)) / p.get("time", 1.5)))
        left = a + (b - a) * f
        ball, to = p.get("ball"), p.get("to")
        if ball:
            to = [ball[0], ball[1]]
        now = scarf(d, x, y, p.get("w", 260), p.get("h", 600), left, [to[0] * W, to[1]] if to else None, t if 0 < f < 1 else 0, p.get("dash", False))
        if ball:
            yarn(d, ball[0] * W, ball[1], ball[2] * (.35 + .65 * (1 - left) ** (1 / 3)), now, turn=-local * 5 * (0 < f < 1))
    elif k == "easel":  # painting of the sea with a palm tree, y = ground, s, use it with keep in scenes with no_yellow
        easel(d, x, y, p.get("s", 1))
    elif k == "fruit_stand":  # boards full of oranges, y = ground, s, phone = [row 0 to 2, place 0 to 3]
        s = p.get("s", 1)
        d.rectangle([x - 160 * s, y - 470 * s, x + 160 * s, y], fill=(150, 100, 64), outline=INK, width=max(3, int(5 * s)))
        for r in range(3):
            b = y - (470 - (r + 1) * 104) * s
            d.rectangle([x - 148 * s, b - 88 * s, x + 148 * s, b], fill=(96, 62, 50))
            for i in range(4):
                name = "telephone" if p.get("phone") == [r, i] else "orange"
                q = (6.2 if name == "telephone" else 9.6) * s
                sprite(d, x + (i - 1.5) * 73 * s, b - len(SPRITES[name]) * q / 2, name, q, {"O": (244, 128, 20)})
    elif k == "mixer":  # blue + yellow = green while the yellow is missing, y = centre
        for i, (n, c) in enumerate((("BLUE", (70, 130, 220)), ("YELLOW", None), ("GREEN", (70, 130, 220)))):
            a = x + (i - 1) * 330
            if c:
                d.ellipse([a - 105, y - 105, a + 105, y + 105], fill=c, outline=INK, width=6)
            else:
                d.ellipse([a - 105, y - 105, a + 105, y + 105], fill=(236, 238, 246))
                dashed(d, [(a + 105 * math.cos(v * math.pi / 8), y + 105 * math.sin(v * math.pi / 8)) for v in range(16)], fill=(90, 96, 130), dash=18)
            d.text((a, y + 150), n, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
        for a, n in ((-165, "+"), (165, "=")):
            d.text((x + a, y), n, font=font(96), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    elif k == "bath" and p.get("dash"):  # only the outline of the bathtub
        w = p.get("w", 860)
        dashed(d, [(x - w / 2, y - 262), (x + w / 2, y - 262), (x + w / 2 - 40, y - 10), (x - w / 2 + 40, y - 10), (x - w / 2, y - 262)])
    elif k == "bath":  # front of a big white bathtub with foam, y = ground, w
        w = p.get("w", 860)
        for i in range(9):
            q = x - w / 2 + 60 + i * (w - 120) / 8
            r = 46 + 14 * (i % 3) + 4 * math.sin(t * 3 + i)
            d.ellipse([q - r, y - 262 - r * .7, q + r, y - 262 + r], fill=(240, 246, 255), outline=(196, 212, 240), width=5)
        for sx in (-1, 1):
            d.rectangle([x + sx * w * .36 - 34, y - 30, x + sx * w * .36 + 34, y + 24], fill=(150, 156, 186))
        d.rectangle([x - w / 2 + 24, y - 240, x + w / 2 - 24, y - 10], fill=(250, 250, 253), outline=(170, 178, 206), width=9)
        d.rectangle([x - w / 2, y - 272, x + w / 2, y - 228], fill=(250, 250, 253), outline=(170, 178, 206), width=9)
    elif k == "pigeon":  # x, y = centre, px, talk, flip = looks right
        pigeon(d, x, y, p.get("px", 14), t, p.get("talk", False), p.get("flip", False))
    elif k == "stone_mayor":  # statue of the mayor, y = foot, s, dash = only the outline
        stone_mayor(d._image, x, y, p.get("s", 1.5), p.get("dash", False))
    elif k == "plate":  # brass plate with text, y = centre, size
        f = font(p.get("size", 48))
        tw = d.textlength(p["text"], font=f) / 2 + 22
        d.rectangle([x - tw, y - 38, x + tw, y + 38], fill=(226, 190, 90), outline=INK, width=5)
        d.text((x, y), p["text"], font=f, fill=INK, anchor="mm")
    elif k == "aerial":  # photo taken straight from above, x, y = centre, w, h, items = [[who, dx, dy, s], ...], see from_above, claws = the feet of the photographer
        w, h = p.get("w", 700), p.get("h", 480)
        lay = Image.new("RGB", (int(w), int(h)), (222, 206, 184))
        q = ImageDraw.Draw(lay)
        for j in range(int(h // 90) + 1):
            q.rectangle([0, j * 90, w, j * 90 + 4], fill=(204, 187, 165))
            for i in range(int(w // 150) + 2):
                q.rectangle([i * 150 - (j % 2) * 75, j * 90, i * 150 - (j % 2) * 75 + 4, j * 90 + 90], fill=(204, 187, 165))
        for who, dx, dy, s in p.get("items", []):
            from_above(q, w / 2 + dx, h / 2 + dy, s, who)
        if p.get("claws"):
            for sx in (-1, 1):
                a = w / 2 + sx * 50
                q.line([(a, h), (a, h - 34)], fill=(230, 110, 90), width=12)
                for b in (-24, 0, 24):
                    q.line([(a, h - 32), (a + b, h - 62)], fill=(230, 110, 90), width=10)
        d.rectangle([x - w / 2 - 6, y - h / 2 - 2, x + w / 2 + 22, y + h / 2 + 24], fill=(120, 120, 116))
        d.rectangle([x - w / 2 - 16, y - h / 2 - 16, x + w / 2 + 16, y + h / 2 + 16], fill=(250, 250, 250), outline=INK, width=4)
        d._image.paste(lay, (int(x - w / 2), int(y - h / 2)))
    elif k == "leaning_tower":  # x = middle of the foot, y = ground, h, lean 1 or -1, dash = only the outline is left
        leaning_tower(d, x, y, p.get("h", 760), p.get("lean", 1), p.get("dash", False))
    elif k == "steep":  # tilted photo with a drink in it, x, y = centre, w, h, kind = captain, farmer or hiker, char, tilt = degrees, fake = only the camera was tilted, phone, label, down = shift of the view
        steep_photo(d, p, x, y)
    elif k == "untilt":  # the fake photo is turned back until the ground is flat, at, time
        untilt(d, p, x, y, local)
    elif k == "hill":  # x, y = foot, w, h, missing = dashed outline
        hill(d, x, y, p.get("w", 900), p.get("h", 420), p.get("missing", False))
    elif k == "soapbox":  # soapbox racer, x, y = ground, s, char = driver, num, hang = floats and trembles in the air
        soapbox(d, p, x, y + (math.sin(t * 9) * 7 if p.get("hang") else 0))
    elif k == "field_fence":  # wooden fence across the whole picture, y = ground, s
        s = p.get("s", 1)
        for i in range(-1, 9):
            a = (p.get("off", 0) + i * 150) * s
            d.rectangle([a - 11 * s, y - 172 * s, a + 11 * s, y], fill=(150, 98, 60), outline=INK, width=max(2, int(3 * s)))
        for b in (146, 86):
            d.rectangle([-10, y - b * s, W + 10, y - (b - 26) * s], fill=(178, 120, 76), outline=INK, width=max(2, int(3 * s)))
    elif k == "gift_shelf":  # souvenir shop: three boards full of tiny towers, y = floor, w, phone = [board 0 to 2 from the top, place 0 to 3]
        w = p.get("w", 560)
        d.rectangle([x - w / 2, y - 800, x + w / 2, y], fill=(150, 100, 64), outline=INK, width=8)
        for r in range(3):
            b = y - 800 + (r + 1) * 250
            d.rectangle([x - w / 2 + 18, b - 228, x + w / 2 - 18, b], fill=(104, 68, 48))
            for i in range(4):
                c = x - w / 2 + w * (i + .5) / 4
                if p.get("phone") == [r, i]:
                    sprite(d, c, b - 32, "telephone", 8)
                else:
                    leaning_tower(d, c - 14, b, 176)
            d.rectangle([x - w / 2, b, x + w / 2, b + 20], fill=(206, 150, 96), outline=INK, width=4)
    elif k == "umbrella":  # the running gag; y is the centre
        sprite(d, x, y, "umbrella_bitten" if p.get("bitten") else "umbrella", p.get("px", 10))
    elif k == "sun":  # x, y = centre, s = size, glasses true, false or "dashed"
        sun(d, x, y, p.get("s", 380), t, p.get("glasses", False))
    elif k == "billboard":  # advert with the sun in sunglasses, y = ground
        for sx in (-1, 1):
            d.rectangle([x + sx * 250 - 18, y - 260, x + sx * 250 + 18, y], fill=(130, 86, 50))
        d.rectangle([x - 400, y - 800, x + 400, y - 200], fill=(90, 190, 220), outline=INK, width=10)
        d.rectangle([x - 394, y - 330, x + 394, y - 206], fill=(250, 250, 250))
        sun(d, x, y - 565, 210, 0, True)
        d.text((x, y - 268), p.get("text", "VISIT OUR SUN"), font=font(70), fill=(214, 54, 54), anchor="mm")
    elif k == "saguaro":  # tall cactus, y = ground, s = size, burn = sunburned
        s = p.get("s", 1)
        c, c2 = ((226, 98, 84), (190, 70, 64)) if p.get("burn") else ((84, 170, 90), (44, 110, 60))
        for q in ((-34, 0, 34, 330), (-110, 130, -34, 176), (-110, 130, -66, 250), (34, 90, 110, 136), (66, 90, 110, 220)):
            d.rectangle([x + q[0] * s, y - q[3] * s, x + q[2] * s, y - q[1] * s], fill=c)
        for a in (-14, 12):
            d.rectangle([x + a * s, y - 310 * s, x + (a + 5) * s, y], fill=c2)
        if p.get("face"):
            for a in (-20, 10):
                d.rectangle([x + a * s, y - 270 * s, x + (a + 10) * s, y - 254 * s], fill=INK)
            d.rectangle([x - 12 * s, y - 232 * s, x + 12 * s, y - 224 * s], fill=INK)
    elif k == "moon":
        s = p.get("s", 120)
        y = p.get("y", 440)
        d.rectangle([x - s / 2, y - s / 2, x + s / 2, y + s / 2], fill=(255, 236, 160))
        d.rectangle([x - s * .25, y - s * .25, x, y], fill=(230, 208, 130))
        d.rectangle([x + s * .15, y + s * .15, x + s * .32, y + s * .32], fill=(230, 208, 130))
    elif k == "chalk_moon":
        s = p.get("s", 220)
        y = p.get("y", 520)
        dashed(d, [(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)])
    elif k == "chalk_snowman":
        for cy, r in ((1190, 80), (1060, 58), (964, 42)):
            dashed(d, [(x - r, cy - r * .8), (x + r, cy - r * .8), (x + r, cy + r * .8), (x - r, cy + r * .8)], fill=(90, 100, 140))
    elif k == "snowman":
        for cy, r in ((1190, 80), (1060, 58), (964, 42)):
            d.rectangle([x - r, cy - r * .85, x + r, cy + r * .85], fill=(252, 253, 255), outline=(190, 200, 224), width=5)
        d.rectangle([x - 20, 948, x - 8, 960], fill=INK)
        d.rectangle([x + 8, 948, x + 20, 960], fill=INK)
        d.rectangle([x, 966, x + 50, 980], fill=(240, 140, 30))
        d.rectangle([x - 46, 912, x + 46, 926], fill=INK)
        d.rectangle([x - 28, 860, x + 28, 914], fill=INK)
    elif k == "lamp":
        R.lamp(d, x, t, False, p.get("flicker", False))
    elif k == "sign":
        R.sign(d, x, p.get("text", ""), p.get("cross", False))
    elif k == "board":  # free text plate
        f = font(p.get("size", 56))
        ls = p["text"].split("\n")
        tw = max(d.textlength(l, font=f) for l in ls)
        lh = p.get("size", 56) + 12
        hh = lh * len(ls) + 34
        d.rectangle([x - tw / 2 - 28, y - hh / 2, x + tw / 2 + 28, y + hh / 2], fill=tuple(p.get("fill", [250, 250, 250])), outline=INK, width=8)
        for i, l in enumerate(ls):
            d.text((x, y - hh / 2 + 17 + lh * (i + .5)), l, font=f, fill=tuple(p.get("color", INK)), anchor="mm")
    elif k == "clocktower":  # hands: "9:00" or null
        d.rectangle([x - 150, 520, x + 150, 1240], fill=(150, 110, 96))
        for yy in range(860, 1200, 90):
            d.rectangle([x - 150, yy, x + 150, yy + 6], fill=(130, 92, 80))
        d.polygon([(x - 180, 520), (x, 370), (x + 180, 520)], fill=(96, 60, 70))
        d.rectangle([x - 50, 1080, x + 50, 1240], fill=(70, 46, 50))
        cy = 690
        d.rectangle([x - 124, cy - 124, x + 124, cy + 124], fill=(250, 250, 250), outline=INK, width=12)
        for a in range(12):
            r = 98
            dx, dy = r * math.sin(a * math.pi / 6), -r * math.cos(a * math.pi / 6)
            d.rectangle([x + dx - 6, cy + dy - 6, x + dx + 6, cy + dy + 6], fill=INK)
        if p.get("hands"):
            hh, mm = map(int, p["hands"].split(":"))
            ah, am = math.radians((hh % 12 + mm / 60) * 30 - 90), math.radians(mm * 6 - 90)
            d.line([x, cy, x + 54 * math.cos(ah), cy + 54 * math.sin(ah)], fill=INK, width=14)
            d.line([x, cy, x + 82 * math.cos(am), cy + 82 * math.sin(am)], fill=INK, width=10)
        d.rectangle([x - 8, cy - 8, x + 8, cy + 8], fill=(200, 50, 50))
    elif k == "week":  # big wall calendar with one page per day, y = centre, w, missing = index that was torn out
        w, days = p.get("w", 900), p.get("days", ["MON", "TUE", "WED", "THU", "FRI"])
        q = w / len(days)
        d.rectangle([x - w / 2 - 24, y - q * .72 - 24, x + w / 2 + 24, y + q * .72 + 24], fill=(126, 84, 58), outline=INK, width=8)
        for i, day in enumerate(days):
            x0, x1, y0, y1 = x - w / 2 + i * q + 9, x - w / 2 + (i + 1) * q - 9, y - q * .72, y + q * .72
            if i == p.get("missing"):
                d.rectangle([x0, y0, x1, y1], fill=(84, 54, 38))
                for j in range(5):  # torn paper at the top
                    e = (x1 - x0) / 5
                    d.rectangle([x0 + j * e, y0, x0 + (j + 1) * e, y0 + (14, 30, 18, 34, 12)[j]], fill=(250, 250, 250))
                dashed(d, [(x0 + 8, y0 + 46), (x1 - 8, y0 + 46), (x1 - 8, y1 - 8), (x0 + 8, y1 - 8)], width=6, dash=16)
            else:
                d.rectangle([x0, y0, x1, y1], fill=(250, 250, 250))
                d.rectangle([x0, y0, x1, y0 + q * .3], fill=(214, 54, 54))
                d.text(((x0 + x1) / 2, y + q * .15), day, font=font(int(q * .36)), fill=INK, anchor="mm")
    elif k == "bean":  # bean plant on a stick, y = bottom of the pot, s = size, leaves = number, h = stem height, side = first leaf 1 right or -1 left, pot = colour, count True = number on every leaf
        s, n, h, sd = p.get("s", 1), p["leaves"], p.get("h", 300), p.get("side", 1)
        pc = tuple(p.get("pot", [200, 104, 70]))
        top = y - 100 * s
        d.rectangle([x - 5 * s, top - (h + 40) * s, x + 5 * s, top], fill=(196, 160, 110))
        pts = [(x + 15 * s * math.sin(i * .55 + sd), top - h * s * i / 40) for i in range(41)]
        d.line(pts, fill=(60, 140, 66), width=max(4, int(11 * s)))
        leaf = ["..GGG..", ".GGGGG.", "GGGGGGG", "DDDDDDD", "GGGGGGG", ".GGGGG.", "..GGG.."]
        for i in range(n):
            f = .14 + .84 * (i + .35) / n + p.get("jit", [0] * n)[i]
            lx, ly = pts[int(f * 40)]
            m = sd if i % 2 == 0 else -sd
            cx = lx + m * 62 * s
            d.line([lx, ly, cx, ly], fill=(44, 110, 60), width=max(3, int(8 * s)))
            sprite(d, cx, ly, leaf, max(3, int(11 * s)), {"G": [104, 194, 92], "D": [50, 124, 62]})
            if p.get("count"):
                d.text((cx, ly), str(i + 1), font=font(int(58 * s)), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
        d.rectangle([x - 62 * s, y - 84 * s, x + 62 * s, y], fill=pc)
        d.rectangle([x - 76 * s, y - 112 * s, x + 76 * s, y - 80 * s], fill=tuple(min(255, v + 22) for v in pc))
    elif k == "house":  # small house with coloured door, base at y
        base = p.get("y", 1130)
        c = tuple(p.get("color", [200, 150, 120]))
        d.rectangle([x - 130, base - 230, x + 130, base], fill=c)
        d.polygon([(x - 160, base - 230), (x, base - 350), (x + 160, base - 230)], fill=(110, 70, 80))
        if p.get("snow"):
            d.polygon([(x - 165, base - 236), (x, base - 366), (x + 165, base - 236), (x + 120, base - 250), (x, base - 330), (x - 120, base - 250)], fill=(252, 253, 255))
        d.rectangle([x - 42, base - 128, x + 42, base], fill=tuple(p.get("door", [200, 60, 60])))
        d.rectangle([x + 20, base - 70, x + 32, base - 58], fill=(250, 230, 120))
        for wx in (-104, 62):
            d.rectangle([x + wx, base - 200, x + wx + 42, base - 150], fill=(255, 226, 130), outline=INK, width=5)
    elif k == "footprints":  # from [x,y] to [x,y] in fractions/pixels
        (x0, y0), (x1, y1) = p["from"], p["to"]
        x0, x1 = x0 * W, x1 * W
        n = p.get("n", 9)
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for i in range(n):
            f = i / (n - 1)
            sd = 13 if i % 2 else -13
            a, b = x0 + (x1 - x0) * f + nx * sd, y0 + (y1 - y0) * f + ny * sd
            d.rectangle([a - 10, b - 9, a + 10, b + 9], fill=tuple(p.get("color", [120, 136, 180])))
    elif k == "tub":
        d.rectangle([x - 260, 1070, x + 260, 1220], fill=(250, 250, 252), outline=(180, 190, 210), width=8)
        d.rectangle([x - 280, 1050, x + 280, 1080], fill=(250, 250, 252), outline=(180, 190, 210), width=6)
        d.rectangle([x - 240, 1220, x - 200, 1260], fill=YELLOW)
        d.rectangle([x + 200, 1220, x + 240, 1260], fill=YELLOW)
        w = math.sin(t * 3) * 6
        d.rectangle([x - 250, 1036 + w, x + 250, 1062], fill=(120, 190, 240))
        d.rectangle([x - 60, 1016 + w, x + 60, 1030 + w], fill=INK)
        d.rectangle([x - 36, 960 + w, x + 36, 1018 + w], fill=INK)
        sprite(d, x + 150, 1030 + w, "carrot", 9)
        for i in range(3):
            yy = 900 - ((t * 60 + i * 60) % 170)
            d.rectangle([x - 150 + i * 130, yy, x - 134 + i * 130, yy + 40], fill=(220, 236, 244))
    elif k == "cheese_mayor":  # statue; bite=True shows the bite with a ridge
        c1, c2 = (250, 206, 70), (228, 172, 40)
        d.rectangle([x - 150, 1180, x + 150, 1260], fill=(150, 154, 176))
        d.rectangle([x - 120, 1130, x + 120, 1182], fill=(170, 174, 196))
        d.rectangle([x - 52, 1010, x + 52, 1130], fill=c1)
        d.rectangle([x - 100, 800, x + 100, 1012], fill=c1)
        d.rectangle([x - 140, 800, x - 100, 960], fill=c1)
        d.rectangle([x + 100, 800, x + 140, 960], fill=c1)
        d.rectangle([x - 70, 660, x + 70, 802], fill=c1)
        d.rectangle([x - 52, 570, x + 52, 664], fill=c1)
        d.rectangle([x - 92, 650, x + 92, 670], fill=c2)
        for a, b, r in ((-60, 860, 16), (30, 960, 20), (60, 830, 10), (-30, 780, 10), (20, 1050, 12)):
            d.rectangle([x + a - r, b - r, x + a + r, b + r], fill=c2)
        d.rectangle([x - 34, 716, x - 20, 736], fill=(150, 100, 20))
        d.rectangle([x + 20, 716, x + 34, 736], fill=(150, 100, 20))
        d.rectangle([x - 20, 766, x + 20, 774], fill=(150, 100, 20))
    elif k == "bite_plate":  # enlarged bite mark; ridge = index 0..4 where a tooth is missing
        w, h = p.get("w", 420), p.get("h", 190)
        if not p.get("bare"):
          d.rectangle([x - w / 2 - 30, y - h / 2 - 30, x + w / 2 + 30, y + h / 2 + 30], fill=(250, 206, 70), outline=INK, width=8)
        tw = w / 5
        for i in range(5):
            if i != p.get("ridge", 2):
                d.rectangle([x - w / 2 + i * tw, y - h / 2, x - w / 2 + (i + 1) * tw, y + h / 2], fill=(150, 96, 20))
    elif k == "face":  # big head close-up with grin
        s = p.get("s", 280)
        d.rectangle([x - s / 2, y - s / 2, x + s / 2, y + s / 2], fill=SKIN)
        d.rectangle([x - s / 2, y - s / 2, x + s / 2, y - s * .34], fill=tuple(p.get("hair", [70, 50, 40])))
        for sx in (-.24, .16):
            d.rectangle([x + sx * s, y - s * .16, x + sx * s + s * .09, y - s * .03], fill=INK)
        teeth(d, x, y + s * .25, s * .72, s * .28, p.get("missing"))
        if p.get("hat"):
            hat(d, p["hat"], x, y - s / 2, s, s / 138)
        if p.get("tag"):
            f = font(36)
            tw = d.textlength(p["tag"], font=f)
            yy = y + s / 2 + 18
            d.rectangle([x - tw / 2 - 18, yy, x + tw / 2 + 18, yy + 58], fill=(250, 250, 250), outline=INK, width=6)
            d.text((x, yy + 29), p["tag"], font=f, fill=INK, anchor="mm")
    elif k == "photo":  # framed photo with window: sky = "night" | "sun"
        w, h = p.get("w", 310), p.get("h", 420)
        x0, y0 = x - w / 2, y - h / 2
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(250, 250, 250), outline=INK, width=6)
        ix0, iy0, ix1, iy1 = x0 + 20, y0 + 20, x0 + w - 20, y0 + h - 76
        d.rectangle([ix0, iy0, ix1, iy1], fill=tuple(p.get("wall", [190, 160, 150])))
        wx0, wy0 = ix0 + 18, iy0 + 18
        wx1, wy1 = wx0 + 124, wy0 + 124
        d.rectangle([wx0, wy0, wx1, wy1], fill=(130, 200, 255) if p.get("sky") == "sun" else (24, 22, 66), outline=(110, 72, 50), width=9)
        if p.get("sky") == "sun":
            d.rectangle([wx0 + 66, wy0 + 26, wx0 + 102, wy0 + 62], fill=(255, 224, 60))
        else:
            d.rectangle([wx0 + 74, wy0 + 24, wx0 + 98, wy0 + 48], fill=(255, 236, 160))
            for a, b in ((26, 34), (44, 70), (90, 84)):
                d.rectangle([wx0 + a, wy0 + b, wx0 + a + 5, wy0 + b + 5], fill=(255, 245, 205))
        if p.get("umbrella"):
            sprite(d, wx0 + 44, wy1 - 34, "umbrella", 4)
        c = dict(p.get("char", {}))
        c.update({"x": (ix1 - 74) / W, "y": iy1, "scale": .74, "still": True})
        character(d, c, 0)
        if p.get("item"):
            sprite(d, ix0 + 74, iy1 - 34, p["item"], 7)
        f = font(34)
        d.text((x, y0 + h - 40), p.get("label", ""), font=f, fill=INK, anchor="mm")
    elif k == "portrait":  # gold frame with a character bust
        w, h = p.get("w", 420), p.get("h", 480)
        d.rectangle([x - w / 2 - 26, y - h / 2 - 26, x + w / 2 + 26, y + h / 2 + 26], fill=(214, 164, 40), outline=(150, 104, 20), width=8)
        d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(90, 120, 110))
        sub = Image.new("RGB", (int(w), int(h)), (90, 120, 110))
        sd = ImageDraw.Draw(sub)
        c = dict(p["char"])
        sc = p.get("scale", 2.2) * w / 420
        # place the bust so that head and chest fill the frame
        character_at(sd, c, w / 2, h * .36 + (92 + 210) * sc, sc)
        if p.get("umbrella"):
            sprite(sd, w * .86, h * .80, "umbrella", max(4, int(8 * w / 420)))
        d._image.paste(sub, (int(x - w / 2), int(y - h / 2)))
    elif k == "mirror":  # wall mirror, shows char really mirrored; w, h, scale
        w, h = int(p.get("w", 420)), int(p.get("h", 520))
        d.rectangle([x - w / 2 - 24, y - h / 2 - 24, x + w / 2 + 24, y + h / 2 + 24], fill=(150, 100, 60), outline=(96, 60, 36), width=8)
        sub = Image.new("RGB", (w, h), (178, 214, 226))
        sd = ImageDraw.Draw(sub)
        for a in (.1, .75):
            sd.polygon([(w * a, 0), (w * (a + .13), 0), (w * (a - .12), h), (w * (a - .25), h)], fill=(202, 230, 238))
        sc = p.get("scale", 2.0)
        character_at(sd, p["char"], w / 2, h * p.get("head", .24) + (92 + 210) * sc, sc)
        sub = sub.transpose(Image.FLIP_LEFT_RIGHT)
        d._image.paste(sub, (int(x - w / 2), int(y - h / 2)))
    elif k == "finish":  # finish line: two poles and a banner; missing=True shows a dashed outline
        for sx in (-1, 1):
            d.rectangle([x + sx * 360 - 14, 640, x + sx * 360 + 14, 1262], fill=(200, 205, 220), outline=INK, width=4)
        if p.get("missing"):
            dashed(d, [(x - 340, 680), (x + 340, 680), (x + 340, 820), (x - 340, 820)])
        else:
            banner(d, x, 750, 680, 140)
    elif k == "banner":  # the loose finish banner, x, y = centre
        banner(d, x, y, p.get("w", 680), p.get("h", 140))
    elif k == "shelf":  # items: list of sprite names (null = empty), 3 per row
        items = p["items"]
        for r in range(2):
            yy = 660 + r * 300
            d.rectangle([110, yy + 100, 970, yy + 128], fill=(150, 100, 60))
            d.rectangle([110, yy + 128, 970, yy + 138], fill=(110, 70, 40))
            for i in range(3):
                n = items[r * 3 + i]
                cx = 250 + i * 290
                if n and n.startswith("ghost:"):
                    sprite(d, cx, yy + 100 - len(SPRITES[n[6:]]) * 8, n[6:], 16, ghost=True)
                elif n:
                    sprite(d, cx, yy + 100 - len(SPRITES[n]) * 8, n, 16)
    elif k == "napkins":  # n napkins; spread = list of [dx, y]
        for dx, yy in p["at"]:
            sprite(d, x + dx, yy, "napkin", 9)
    elif k == "table":
        d.rectangle([x - p.get("w", 300) / 2, 1130, x + p.get("w", 300) / 2, 1160], fill=(150, 100, 60))
        for sx in (-1, 1):
            a = x + sx * (p.get("w", 300) / 2 - 30)
            d.rectangle([a - 12, 1160, a + 12, 1262], fill=(120, 78, 46))
    elif k == "wall_window":  # cutaway wall at x=.5; broken=True; shards on side "street"/"inside"
        d.rectangle([520, 540, 560, 1240], fill=(150, 70, 60))
        d.rectangle([516, 760, 564, 1060], fill=(170, 220, 240) if not p.get("broken") else (232, 240, 246))
        if p.get("broken"):
            for a in (770, 1000):
                d.polygon([(516, a), (564, a), (540, a + 44)], fill=(120, 190, 220))
            rnd = random.Random(4)
            side = 1 if p.get("shards", "street") == "street" else -1
            for i in range(16):
                a = 540 + side * rnd.randint(50, 330)
                b = rnd.randint(1170, 1262)
                r = rnd.randint(12, 26)
                d.polygon([(a, b), (a + r, b - r), (a + r * 1.7, b + 6)], fill=(170, 232, 255), outline=(60, 110, 150))
    elif k == "pedestal":  # empty=True -> no pickle
        d.rectangle([x - 70, 1090, x + 70, 1262], fill=(200, 204, 220), outline=(150, 154, 176), width=6)
        if not p.get("empty"):
            sprite(d, x, 1030, "pickle", 13)
    elif k == "eyes":  # glowing eyes for the lights-out scene
        if (t * .8 + x * .37) % 1 > .12:
            d.rectangle([x - 34, y, x - 10, y + 26], fill=(255, 250, 200))
            d.rectangle([x + 10, y, x + 34, y + 26], fill=(255, 250, 200))
            d.rectangle([x - 22, y + 6, x - 12, y + 20], fill=INK)
            d.rectangle([x + 22, y + 6, x + 32, y + 20], fill=INK)
    elif k == "puddle":  # wet floor: x, y (centre), w, drops (height of the dripping, 0 = none)
        w = p.get("w", 220)
        yy = p.get("y", 1318)
        for dy, ww in ((0, .5), (14, .8), (28, 1.0), (42, .8), (56, .5)):
            d.rectangle([x - w * ww / 2, yy + dy - 28, x + w * ww / 2, yy + dy - 14], fill=(96, 172, 236))
        d.rectangle([x - w * .22, yy - 12, x - w * .06, yy - 2], fill=(200, 232, 255))
        for i in range(int(p.get("drops", 0) > 0) * 3):
            ph = (t * 1.6 + i / 3) % 1
            hy = p["drops"]
            d.rectangle([x - 30 + i * 30, yy - 30 - hy * (1 - ph), x - 20 + i * 30, yy - 12 - hy * (1 - ph)], fill=(96, 172, 236))
    elif k == "puddle":  # wet floor: x, y (centre), w, drops (height of the dripping, 0 = none)
        w = p.get("w", 220)
        yy = p.get("y", 1318)
        for dy, ww in ((0, .5), (14, .8), (28, 1.0), (42, .8), (56, .5)):
            d.rectangle([x - w * ww / 2, yy + dy - 28, x + w * ww / 2, yy + dy - 14], fill=(96, 172, 236))
        d.rectangle([x - w * .22, yy - 12, x - w * .06, yy - 2], fill=(200, 232, 255))
        for i in range(int(p.get("drops", 0) > 0) * 3):
            ph = (t * 1.6 + i / 3) % 1
            hy = p["drops"]
            d.rectangle([x - 30 + i * 30, yy - 30 - hy * (1 - ph), x - 20 + i * 30, yy - 12 - hy * (1 - ph)], fill=(96, 172, 236))
    elif k == "map":  # town map: y = top edge, h, river in the middle, places [[name, fx, fy, colour]], route, umbrella [fx, fy]
        w, h = p.get("w", 940), p.get("h", 400)
        x0 = x - w / 2
        d.rectangle([x0, y, x0 + w, y + h], fill=(240, 222, 176), outline=(120, 84, 50), width=10)
        for i in range(int((h - 20) // 20)):
            o = 14 * math.sin(i * .7)
            d.rectangle([x + o - 38, y + 10 + i * 20, x + o + 38, y + 30 + i * 20], fill=(86, 160, 228))
            if i % 3 == 1:
                d.rectangle([x + o - 18, y + 16 + i * 20, x + o + 8, y + 21 + i * 20], fill=(190, 226, 250))
        if p.get("route"):  # [[fx, fy], [fx, fy]] drawn on while the scene runs
            (a, b), (c, e) = p["route"]
            g = ease((local - p.get("route_at", .2)) / .9)
            n = 15
            for i in range(n):
                if i / (n - 1) <= g:
                    qx, qy = x0 + (a + (c - a) * i / (n - 1)) * w, y + (b + (e - b) * i / (n - 1)) * h
                    d.rectangle([qx - 9, qy - 9, qx + 9, qy + 9], fill=(214, 40, 50))
        f = font(p.get("size", 34))
        for name, fx, fy, col in p["places"]:
            cx, cy = x0 + fx * w, y + fy * h
            d.rectangle([cx - 30, cy - 34, cx + 30, cy + 8], fill=tuple(col), outline=INK, width=4)
            d.polygon([(cx - 42, cy - 32), (cx, cy - 66), (cx + 42, cy - 32)], fill=(130, 70, 70), outline=INK)
            d.rectangle([cx - 8, cy - 16, cx + 8, cy + 6], fill=INK)
            d.text((cx, cy + 32), name, font=f, fill=INK, anchor="mm")
        if p.get("umbrella"):
            sprite(d, x0 + p["umbrella"][0] * w, y + p["umbrella"][1] * h, "umbrella", p.get("umbrella_px", 4))
    elif k == "river":  # river across the ground with two bridge stumps; missing=True shows a dashed outline
        for i in range(12):
            r = 190 + i * 9
            yy = HORIZON + i * 80
            d.rectangle([x - r, yy, x + r, yy + 80], fill=(70, 144, 216))
            o = (t * 40 + i * 70) % (2 * r - 90)
            d.rectangle([x - r + o, yy + 30, x - r + o + 80, yy + 38], fill=(160, 210, 246))
        for sx in (-1, 1):
            a = x + sx * 245
            d.rectangle([a - 60, HORIZON + 20, a + 60, HORIZON + 50], fill=(150, 100, 60), outline=INK, width=5)
            d.rectangle([a - sx * 38 - 14, HORIZON - 70, a - sx * 38 + 14, HORIZON + 50], fill=(120, 78, 46), outline=INK, width=5)
        if p.get("missing"):
            pts = [(x - 180, HORIZON + 40), (x - 180, HORIZON), (x - 90, HORIZON - 70), (x + 90, HORIZON - 70), (x + 180, HORIZON), (x + 180, HORIZON + 40),
                   (x + 80, HORIZON - 20), (x - 80, HORIZON - 20)]
            dashed(d, pts)
    elif k == "bridge":  # the stolen bridge, s = size
        s = p.get("s", 1)
        for i in range(9):
            yy = y - (16 - (i - 4) ** 2) * 2.4 * s
            cx = x + (i - 4) * 44 * s
            d.rectangle([cx - 21 * s, yy, cx + 21 * s, yy + 34 * s], fill=(170, 114, 68), outline=(90, 56, 34), width=max(2, int(4 * s)))
            d.rectangle([cx - 5 * s, yy - 46 * s, cx + 5 * s, yy], fill=(120, 78, 46))
            d.rectangle([cx - 22 * s, yy - 56 * s, cx + 22 * s, yy - 42 * s], fill=(120, 78, 46))
    elif k == "icecream":  # giant ice cream in a tub, y = floor, s = size, melt 0 (full) to 1 (nearly gone), cherry True, False or "dashed", empty = only the tub
        s, m = p.get("s", 1), p.get("melt", 0)
        yb = y - 150 * s  # rim of the tub
        if m > 0:  # melted puddle grows
            for dy, ww in ((0, .8), (12, 1.0), (24, .7)):
                r = (150 + 190 * m) * ww * s
                d.rectangle([x - r, y - 14 * s + dy * s, x + r, y + 2 * s + dy * s], fill=(248, 178, 206))
        top = yb
        for w0, h0, col in ((170, 150, (248, 178, 206)), (132, 140, (252, 240, 214)), (92, 130, (170, 220, 180))) if not p.get("empty") else ():
            hh = h0 * s * (1 - .8 * m)
            ww = w0 * s * (1 - .25 * m)
            d.rectangle([x - ww, top - hh * .75, x + ww, top + 4], fill=col)
            d.rectangle([x - ww * .8, top - hh, x + ww * .8, top - hh * .7], fill=col)
            for i, q in enumerate((-.75, -.2, .45)):  # drips
                if m > 0:
                    d.rectangle([x + q * ww, top, x + (q + .16) * ww, top + (18 + 14 * (i % 2)) * s], fill=col)
            top -= hh
        d.rectangle([x - 190 * s, yb, x + 190 * s, yb + 30 * s], fill=(90, 130, 200), outline=INK, width=max(3, int(5 * s)))
        d.polygon([(x - 176 * s, yb + 30 * s), (x + 176 * s, yb + 30 * s), (x + 130 * s, y), (x - 130 * s, y)], fill=(110, 156, 226), outline=INK)
        if m > 0:
            for q in (-.6, .15, .62):
                d.rectangle([x + q * 170 * s, yb, x + q * 170 * s + 20 * s, yb + (50 + 60 * m) * s], fill=(248, 178, 206))
        r = 40 * s
        if p.get("cherry") == "dashed":
            dashed(d, [(x - r, top - 2 * r), (x + r, top - 2 * r), (x + r, top), (x - r, top)], width=7, dash=14)
        elif p.get("cherry", True):
            sprite(d, x, top - r * 1.3, "cherry", 9 * s)
    elif k == "cottage":  # big house front, y = ground, s = size, windows True or False, door, plate (text), umbrella True = in the upper left window
        s = p.get("s", 1)
        c = tuple(p.get("color", [226, 206, 180]))
        dk = tuple(max(0, v - 34) for v in c)
        d.rectangle([x + 84 * s, y - 590 * s, x + 134 * s, y - 440 * s], fill=(140, 84, 76))
        d.polygon([(x - 235 * s, y - 400 * s), (x, y - 590 * s), (x + 235 * s, y - 400 * s)], fill=tuple(p.get("roof", [110, 70, 80])))
        d.rectangle([x - 200 * s, y - 400 * s, x + 200 * s, y], fill=c)
        for i, (a, b) in enumerate(((-170, -340), (60, -300), (-60, -260), (-176, -120), (110, -90), (90, -200), (-150, -210))):
            d.rectangle([x + a * s, y + b * s, x + (a + 44) * s, y + (b + 10) * s], fill=dk)
        d.rectangle([x - 48 * s, y - 170 * s, x + 48 * s, y], fill=tuple(p.get("door", [90, 120, 170])), outline=INK, width=5)
        d.rectangle([x + 22 * s, y - 92 * s, x + 36 * s, y - 78 * s], fill=(250, 230, 120))
        if p.get("windows", True):
            for wx, wy in ((-160, -365), (70, -365), (-172, -165), (82, -165)):
                x0, y0, ww = x + wx * s, y + wy * s, 90 * s
                d.rectangle([x0, y0, x0 + ww, y0 + ww], fill=(250, 238, 200), outline=INK, width=6)
                if p.get("umbrella") and (wx, wy) == (-160, -365):
                    sprite(d, x0 + ww / 2, y0 + ww / 2 + 2, "umbrella", max(3, int(5 * s)))
                else:
                    d.rectangle([x0 + ww / 2 - 3, y0, x0 + ww / 2 + 3, y0 + ww], fill=INK)
                    d.rectangle([x0, y0 + ww / 2 - 3, x0 + ww, y0 + ww / 2 + 3], fill=INK)
        if p.get("snow"):  # thick snow on the roof, the chimney and the window sills, icicles
            W0 = (252, 253, 255)
            d.rectangle([x + 78 * s, y - 616 * s, x + 140 * s, y - 584 * s], fill=W0)
            d.polygon([(x - 247 * s, y - 408 * s), (x - 12 * s, y - 616 * s), (x + 12 * s, y - 616 * s), (x + 247 * s, y - 408 * s), (x + 176 * s, y - 424 * s), (x + 120 * s, y - 440 * s),
                       (x + 40 * s, y - 470 * s), (x - 30 * s, y - 452 * s), (x - 110 * s, y - 446 * s), (x - 180 * s, y - 420 * s)], fill=W0)
            d.line([(x - 247 * s, y - 408 * s), (x - 180 * s, y - 420 * s), (x - 110 * s, y - 446 * s), (x - 30 * s, y - 452 * s), (x + 40 * s, y - 470 * s), (x + 120 * s, y - 440 * s),
                    (x + 176 * s, y - 424 * s), (x + 247 * s, y - 408 * s)], fill=(196, 212, 238), width=max(3, int(7 * s)))
            for q, h in ((-205, 34), (-120, 22), (-30, 40), (52, 24), (140, 38), (208, 20)):
                d.polygon([(x + (q - 7) * s, y - 400 * s), (x + (q + 7) * s, y - 400 * s), (x + q * s, y - (400 - h) * s)], fill=(214, 236, 250))
        if p.get("drip"):  # melted snow drips from the edge of the roof
            for i, q in enumerate((-216, -128, -36, 44, 128, 212)):
                ph = (t * .8 + i * .37) % 1
                b = y - 398 * s + ph * ph * 380 * s
                d.rectangle([x + (q - 4) * s, b, x + (q + 4) * s, b + 16 * s], fill=(90, 170, 240))
        for sx in p.get("pots", []):
            a = x + sx * 120 * s
            d.rectangle([a - 26 * s, y - 40 * s, a + 26 * s, y], fill=(190, 100, 66))
            for q, hh, col in ((-18, 84, (230, 90, 120)), (0, 104, (240, 240, 245)), (18, 78, (230, 90, 120))):
                d.rectangle([a + (q - 3) * s, y - hh * s, a + (q + 3) * s, y - 40 * s], fill=(60, 130, 70))
                d.rectangle([a + (q - 11) * s, y - (hh + 16) * s, a + (q + 11) * s, y - (hh - 6) * s], fill=col)
        if p.get("plate"):
            f = font(int(p.get("size", 34)))
            tw = d.textlength(p["plate"], font=f)
            yy = y - 212 * s
            d.rectangle([x - tw / 2 - 16, yy - 28, x + tw / 2 + 16, yy + 28], fill=(250, 250, 250), outline=INK, width=5)
            d.text((x, yy), p["plate"], font=f, fill=INK, anchor="mm")
    elif k == "fountain":  # stone fountain, y = ground, s = size; missing=True shows a dashed outline and the water that stayed
        s = p.get("s", 1)
        if p.get("missing"):
            for dy, ww in ((-16, .7), (0, 1), (16, 1), (32, .7)):
                d.rectangle([x - 190 * ww * s, y + dy * s, x + 190 * ww * s, y + (dy + 17) * s], fill=(96, 172, 236))
            d.rectangle([x - 90 * s, y - 2, x - 30 * s, y + 7 * s], fill=(200, 232, 255))
            pts = [(-180, 0), (-180, -90), (-28, -90), (-28, -230), (-105, -230), (-105, -280), (-18, -280), (-18, -340),
                   (18, -340), (18, -280), (105, -280), (105, -230), (28, -230), (28, -90), (180, -90), (180, 0)]
            dashed(d, [(x + a * s, y + b * s) for a, b in pts])
        else:
            st, dk = (190, 196, 214), (146, 152, 176)
            wa = (96, 172, 236)
            d.rectangle([x - 28 * s, y - 230 * s, x + 28 * s, y - 60 * s], fill=dk)
            d.rectangle([x - 18 * s, y - 340 * s, x + 18 * s, y - 270 * s], fill=dk)
            d.rectangle([x - 105 * s, y - 280 * s, x + 105 * s, y - 230 * s], fill=st, outline=INK, width=4)
            for i, a in enumerate((-92, -64, 56, 84)):
                o = (t * 160 + i * 23) % 40
                d.rectangle([x + a * s, y - 230 * s, x + (a + 10) * s, y - 80 * s], fill=wa)
                d.rectangle([x + a * s, y - (225 - o) * s, x + (a + 10) * s, y - (207 - o) * s], fill=(210, 238, 255))
            d.rectangle([x - 8 * s, y - (380 + 8 * math.sin(t * 9)) * s, x + 8 * s, y - 340 * s], fill=wa)
            d.rectangle([x - 180 * s, y - 90 * s, x + 180 * s, y], fill=st, outline=INK, width=5)
            d.rectangle([x - 164 * s, y - 84 * s, x + 164 * s, y - 66 * s], fill=wa)
            for a in (-120, -40, 40, 120):
                d.rectangle([x + (a - 24) * s, y - 48 * s, x + (a + 24) * s, y - 20 * s], fill=dk)
    elif k == "plinth":  # low museum pedestal under a figure, y = top edge
        w = p.get("w", 230)
        d.rectangle([x - w / 2, y, x + w / 2, y + 26], fill=(214, 218, 232))
        d.rectangle([x - w / 2 + 12, y + 26, x + w / 2 - 12, p.get("base", 1300)], fill=(170, 176, 198))
        if p.get("text"):
            d.text((x, y + 13), p["text"], font=font(p.get("size", 26)), fill=INK, anchor="mm")
    elif k == "statue":  # stone bust on a base, y = ground, s = size, nose True, False or "dashed", text on the base
        s = p.get("s", 1)
        st, dk, lt = (186, 192, 208), (146, 152, 174), (212, 217, 230)
        d.rectangle([x - 190 * s, y - 130 * s, x + 190 * s, y], fill=dk, outline=INK, width=5)
        d.rectangle([x - 215 * s, y - 160 * s, x + 215 * s, y - 126 * s], fill=st, outline=INK, width=5)
        d.rectangle([x - 180 * s, y - 250 * s, x + 180 * s, y - 160 * s], fill=st)
        d.rectangle([x - 70 * s, y - 300 * s, x + 70 * s, y - 250 * s], fill=dk)
        h0, h1 = y - 640 * s, y - 280 * s  # head
        d.rectangle([x - 150 * s, h0, x + 150 * s, h1], fill=st)
        d.rectangle([x - 166 * s, h0 - 34 * s, x + 166 * s, h0 + 46 * s], fill=lt)
        for sx in (-1, 1):
            d.rectangle([x + sx * 158 * s - 14 * s, h0, x + sx * 158 * s + 14 * s, h0 + 190 * s], fill=lt)
            d.rectangle([x + sx * 84 * s - 40 * s, h0 + 84 * s, x + sx * 84 * s + 40 * s, h0 + 98 * s], fill=dk)
            d.rectangle([x + sx * 84 * s - 24 * s, h0 + 112 * s, x + sx * 84 * s + 24 * s, h0 + 146 * s], fill=(236, 240, 248))
            d.rectangle([x + sx * 84 * s - 10 * s, h0 + 116 * s, x + sx * 84 * s + 10 * s, h0 + 146 * s], fill=INK)
        d.rectangle([x - 62 * s, h0 + 296 * s, x + 62 * s, h0 + 312 * s], fill=INK)
        ny = h0 + 196 * s
        if p.get("nose", True) is True:
            sprite(d, x, ny, "nose", 18 * s, {"T": lt, "H": dk, "N": INK})
        else:
            d.rectangle([x - 44 * s, ny - 40 * s, x + 44 * s, ny + 54 * s], fill=dk)
            for a, b, c, e in ((-44, -40, -20, -16), (16, -40, 44, -22), (-44, 30, -26, 54), (22, 36, 44, 54)):
                d.rectangle([x + a * s, ny + b * s, x + c * s, ny + e * s], fill=st)
            dashed(d, [(x - 34 * s, ny - 76 * s), (x + 34 * s, ny - 76 * s), (x + 84 * s, ny + 72 * s), (x - 84 * s, ny + 72 * s)], width=7, dash=16)
        if p.get("text"):
            d.text((x, y - 64 * s), p["text"], font=font(int(p.get("size", 44))), fill=(250, 250, 250), anchor="mm")
    elif k == "counter":  # wooden counter or shelf, y = top edge, h, items = sprites standing on it, px, label
        w, h, px = p.get("w", 980), p.get("h", 140), p.get("px", 14)
        items = p.get("items", [])
        for i, n in enumerate(items):
            if n:
                sprite(d, x + (i - (len(items) - 1) / 2) * w / max(1, len(items)), y - len(SPRITES[n]) * px / 2, n, px, p.get("pal"))
        d.rectangle([x - w / 2, y, x + w / 2, y + h], fill=(150, 100, 60), outline=(96, 60, 36), width=6)
        for yy in range(int(y + 48), int(y + h - 10), 48):
            d.rectangle([x - w / 2 + 6, yy, x + w / 2 - 6, yy + 6], fill=(120, 78, 46))
        if p.get("label"):
            f = font(p.get("size", 36))
            tw = d.textlength(p["label"], font=f)
            d.rectangle([x - tw / 2 - 18, y + h / 2 - 27, x + tw / 2 + 18, y + h / 2 + 27], fill=(250, 250, 250), outline=INK, width=5)
            d.text((x, y + h / 2), p["label"], font=f, fill=INK, anchor="mm")
    elif k == "boxers":  # one pair of underwear, y = top edge, px, wind
        boxers(d, x, y, p.get("px", 10), p.get("wind", 0), t)
    elif k == "clothesline":  # y = ground, w, h, items = True (hanging) or False (only the pegs), wind
        w, h, px = p.get("w", 760), p.get("h", 420), p.get("px", 14)
        for sx in (-1, 1):
            d.rectangle([x + sx * w / 2 - 9, y - h - 20, x + sx * w / 2 + 9, y], fill=(120, 78, 46))
        d.rectangle([x - w / 2, y - h - 3, x + w / 2, y - h + 3], fill=(250, 250, 250))
        for i, it in enumerate(p["items"]):
            cx = x + (i - (len(p["items"]) - 1) / 2) * w / len(p["items"])
            if it:
                boxers(d, cx, y - h, px, p.get("wind", 0), t)
            for sx in (-1, 1):
                a = cx + sx * 4 * px
                d.rectangle([a - .4 * px, y - h - .9 * px, a + .4 * px, y - h + .9 * px], fill=(236, 160, 30))
    elif k == "flag":  # flagpole, y = ground, h, wind (1 right, -1 left), boxers True = underwear as a flag
        h, wi = p.get("h", 560), p.get("wind", 1)
        d.rectangle([x - 8, y - h, x + 8, y], fill=(200, 205, 220))
        d.rectangle([x - 14, y - h - 20, x + 14, y - h], fill=YELLOW)
        px = p.get("px", 12)
        grid = BOXERS if p.get("boxers") else ["R" * 14] * 3 + ["W" * 14] * 3 + ["R" * 14] * 3
        for i in range(len(grid[0])):
            o = math.sin(t * 7 - i * .6) * i * .11 * px
            a = x + wi * (8 + i * px)
            for j in range(len(grid)):
                if grid[j][i] != ".":
                    yy = y - h + 10 + j * px + o
                    d.rectangle([min(a, a + wi * px), yy, max(a, a + wi * px), yy + px], fill=PAL[grid[j][i]])
    elif k == "sailboat":  # boat with underwear as the sail, y = bottom, s = size
        s, b = p.get("s", 1), math.sin(t * 3) * 6
        d.rectangle([x - 6 * s, y - 330 * s + b, x + 6 * s, y - 78 * s + b], fill=(90, 60, 40))
        boxers(d, x + 14 * s, y - 310 * s + b, 22 * s, .4, t)
        d.polygon([(x - 170 * s, y - 90 * s + b), (x + 170 * s, y - 90 * s + b), (x + 115 * s, y + b), (x - 115 * s, y + b)], fill=(140, 90, 50), outline=INK)
    elif k == "smoke":  # chimney smoke, y = top of the chimney, s = size, wind
        s, wi = p.get("s", 1), p.get("wind", 1)
        for i in range(7):
            ph = (t * .35 + i / 7) % 1
            r = (14 + 26 * ph) * s
            cx, cy = x + wi * 230 * ph * s, y - (20 + 95 * math.sqrt(ph)) * s
            c = int(238 - 26 * ph)
            d.rectangle([cx - r, cy - r, cx + r, cy + r], fill=(c, c, min(255, c + 8)))
    elif k == "gust":  # streaks of wind across the sky between y and y + h
        wi, rnd = p.get("wind", 1), random.Random(5)
        for i in range(p.get("n", 7)):
            sp, ln, yy = rnd.randint(420, 640), rnd.randint(90, 190), y + (i + .5) * p.get("h", 400) / p.get("n", 7)
            a = (rnd.randint(0, W) + t * sp) % (W + 400) - 200
            a = a if wi > 0 else W - a
            d.rectangle([a - ln / 2, yy, a + ln / 2, yy + 6], fill=(214, 236, 252))
    elif k == "barrel":  # wooden barrel, y = ground, w, h
        w, h = p.get("w", 250), p.get("h", 230)
        d.rectangle([x - w * .44, y - h, x + w * .44, y], fill=(150, 100, 60), outline=(96, 60, 36), width=6)
        d.rectangle([x - w / 2, y - h * .82, x + w / 2, y - h * .18], fill=(150, 100, 60), outline=(96, 60, 36), width=6)
        for a in (-.26, 0, .26):
            d.rectangle([x + a * w - 3, y - h + 6, x + a * w + 3, y - 6], fill=(120, 78, 46))
        for b in (.84, .24):
            d.rectangle([x - w / 2, y - h * b, x + w / 2, y - h * b + 20], fill=(160, 165, 185))
    elif k == "bigtent":  # circus tent, y = ground, s = size, missing=True shows a dashed outline
        s = p.get("s", 1)
        P = lambda a, b: (x + a * s, y - b * s)
        if p.get("missing"):
            dashed(d, [P(-300, 0), P(-300, 230), P(-350, 230), P(0, 480), P(350, 230), P(300, 230), P(300, 0)])
        else:
            for i in range(10):
                d.rectangle([*P(-300 + i * 60, 230), *P(-240 + i * 60, 0)], fill=(214, 54, 54) if i % 2 else (245, 245, 245))
            for i in range(10):
                d.polygon([P(-350 + i * 70, 230), P(-280 + i * 70, 230), P(0, 480)], fill=(245, 245, 245) if i % 2 else (214, 54, 54))
                d.polygon([P(-350 + i * 70, 232), P(-280 + i * 70, 232), P(-315 + i * 70, 190)], fill=YELLOW)
            d.polygon([P(-60, 0), P(-60, 110), P(0, 170), P(60, 110), P(60, 0)], fill=(60, 40, 90))
            d.rectangle([*P(-5, 550), *P(5, 478)], fill=(200, 205, 220))
            d.polygon([P(5, 550), P(5, 506), P(80, 528)], fill=YELLOW)
    elif k == "parrot":  # x, y = centre, px, color, talk = moving beak, perch
        px, c = p.get("px", 14), tuple(p.get("color", [214, 54, 54]))
        up = p.get("talk") and math.sin(t * 14) > 0
        if p.get("perch", True):
            d.rectangle([x - 8 * px, y + 7 * px, x + 8 * px, y + 8 * px], fill=(150, 100, 60))
        sprite(d, x, y, ["...CC......", "..CCCCC....", "..CCCCCC...", "..CCWKCOO..", "..CCWWCOOO." if up else "..CCWWCOOO.", "..CCCCC.KK." if up else "..CCCCC..O.",
                         ".DCCCCC..O." if up else ".DCCCCC....", ".DDCCCC....", ".DDDCCC....", ".DDDCCC....", ".DDDCC.....", "..DDCC.....", "..D.SS.....", ".DD.SS.....", ".DD........", ".D........."],
               px, {"C": c, "D": tuple(max(0, v - 46) for v in c)})
    elif k == "podium":  # winners' podium 2, 1, 3; y = ground
        for sx, hh, lab, col in ((-1, 150, "2", (200, 205, 220)), (1, 100, "3", (206, 150, 96)), (0, 220, "1", YELLOW)):
            a = x + sx * 300
            d.rectangle([a - 150, y - hh, a + 150, y], fill=col, outline=INK, width=6)
            d.text((a, y - hh / 2), lab, font=font(90), fill=INK, anchor="mm")
    elif k == "bunting":  # string of coloured flags, y = height
        d.line([(0, y), (W / 2, y + 40), (W, y)], fill=(250, 250, 250), width=5)
        for i in range(12):
            a = 45 + i * 90
            b = y + 40 * (1 - abs(a - W / 2) / (W / 2))
            d.polygon([(a - 30, b), (a + 30, b), (a, b + 58)], fill=((214, 54, 54), (70, 130, 220), (250, 250, 250), (84, 170, 90))[i % 4])
    elif k == "ledge":  # rock ledge with grass, x = centre, y = top edge, w, h
        w, h = p.get("w", 420), p.get("h", 70)
        d.rectangle([x - w / 2, y, x + w / 2, y + h], fill=(124, 116, 132))
        d.rectangle([x - w / 2 + 30, y + h, x + w / 2 - 30, y + h + 26], fill=(104, 96, 114))
        d.rectangle([x - w / 2, y, x + w / 2, y + 18], fill=(98, 168, 92))
    elif k == "sheep":  # x, y = ground, s = size, flip True = looks left
        s, f = p.get("s", 1), -1 if p.get("flip") else 1
        b = 0 if p.get("still") else abs(math.sin(t * 3 + x)) * 5

        def box(a0, b0, a1, b1, col):
            xs = sorted((x + f * a0 * s, x + f * a1 * s))
            d.rectangle([xs[0], y - b1 * s - b, xs[1], y - b0 * s - b], fill=col)
        for a in (-52, -24, 18, 44):
            box(a, 0, a + 14, 44, (50, 46, 60))
        box(-76, 36, 66, 116, (246, 244, 238))
        box(-60, 26, 52, 130, (246, 244, 238))
        box(48, 78, 100, 134, (50, 46, 60))
        box(44, 126, 90, 150, (246, 244, 238))
        box(80, 108, 90, 118, (250, 250, 250))
    elif k == "quote":  # speech bubble, x, y = centre, text, size, tail left, right or down; missing=True only a dashed outline
        f = font(p.get("size", 44))
        w, h = d.multiline_textbbox((0, 0), p["text"], font=f, spacing=10)[2:]
        x0, y0, x1, y1 = x - w / 2 - 30, y - h / 2 - 24, x + w / 2 + 30, y + h / 2 + 24
        if p.get("missing"):
            dashed(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        else:
            q = {"left": [(x0 + 5, y - 18), (x0 + 5, y + 18), (x0 - 40, y + 10)], "right": [(x1 - 5, y - 18), (x1 - 5, y + 18), (x1 + 40, y + 10)],
                 "down": [(x - 20, y1 - 5), (x + 20, y1 - 5), (x, y1 + 38)]}[p.get("tail", "down")]
            d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=(255, 255, 255), outline=INK, width=6)
            d.polygon(q, fill=(255, 255, 255))
            d.line([q[0], q[2], q[1]], fill=INK, width=6)
        d.multiline_text((x, y), p["text"], font=f, fill=(255, 255, 255) if p.get("missing") else INK, anchor="mm", align="center", spacing=10)
    elif k == "jar":  # glass jar with a lid, y = bottom, s = size, text = label
        s = p.get("s", 1)
        d.rounded_rectangle([x - 80 * s, y - 200 * s, x + 80 * s, y], radius=int(22 * s), fill=(176, 216, 226), outline=INK, width=6)
        d.rectangle([x - 58 * s, y - 180 * s, x - 42 * s, y - 40 * s], fill=(226, 244, 250))
        d.rectangle([x - 70 * s, y - 236 * s, x + 70 * s, y - 196 * s], fill=(214, 54, 54), outline=INK, width=6)
        d.rectangle([x - 66 * s, y - 128 * s, x + 66 * s, y - 60 * s], fill=(250, 250, 240), outline=INK, width=4)
        d.text((x, y - 94 * s), p.get("text", "ECHO"), font=font(int(42 * s)), fill=INK, anchor="mm")
    elif k == "giraffe":  # y = ground, u = floor height
        giraffe(d, x, y, p.get("u", 165))
    elif k == "giraffe_view":  # window, y = centre, w, h, floor 1 to 4
        giraffe_view(d, x, y, p.get("w", 360), p.get("h", 360), p["floor"])
    elif k == "hotel":  # four floors, y = ground, u = floor height, w, splash = floor with water, umbrella = floor
        u, w = p.get("u", 165), p.get("w", 340)
        d.rectangle([x - w / 2 - 14, y - 4 * u - 24, x + w / 2 + 14, y - 4 * u], fill=(120, 50, 62))
        for f in range(1, 5):
            a = y - f * u
            d.rectangle([x - w / 2, a, x + w / 2, a + u], fill=(232, 170, 150) if f % 2 else (222, 154, 136))
            d.rectangle([x - w / 2, a + u - 8, x + w / 2, a + u], fill=(250, 240, 226))
            d.text((x - w / 2 + 34, a + u / 2), str(f), font=font(int(u * .34)), fill=INK, anchor="mm")
            for i in range(2):
                wx = x - w / 2 + 68 + (w - 80) * (i + .5) / 2
                ww = (w - 80) * .36
                wet = p.get("splash") == f
                d.rectangle([wx - ww / 2, a + u * .2, wx + ww / 2, a + u * .76], fill=(255, 226, 130) if not wet else (90, 180, 240), outline=INK, width=5)
                if wet:
                    for j in range(4):
                        yy = (t * 240 + j * 61 + i * 33) % (y - a - u * .76)
                        d.rectangle([wx - ww / 2 + j * ww / 4 + 6, a + u * .76 + yy, wx - ww / 2 + j * ww / 4 + 16, a + u * .76 + yy + 22], fill=(110, 200, 250))
                if p.get("umbrella") == f and i == 0:
                    sprite(d, wx + ww * .2, a + u * .76 - 28, "umbrella", 4)
        if p.get("sign", True):
            d.text((x, y - 4 * u - 60), "HOTEL", font=font(int(w * .19)), fill=(255, 236, 160), anchor="mm", stroke_width=6, stroke_fill=(120, 50, 62))
    elif k == "pool":  # swimming pool, y = bottom, w, h, missing = only a dry outline is left
        w, h = p.get("w", 600), p.get("h", 130)
        if p.get("missing"):
            d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=(150, 112, 78))
            d.rectangle([x - w / 2, y - h, x + w / 2, y - h + 22], fill=(118, 84, 58))
            dashed(d, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)])
        else:
            d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=(240, 244, 250), outline=INK, width=6)
            for i in range(int(w // 60)):
                if i % 2:
                    d.rectangle([x - w / 2 + i * 60, y - h * .55, x - w / 2 + i * 60 + 60, y - 8], fill=(90, 170, 220))
            for i in range(int(w // 40)):
                b = math.sin(t * 4 + i) * 7
                d.rectangle([x - w / 2 + i * 40 + 6, y - h - 14 + b, min(x + w / 2 - 6, x - w / 2 + i * 40 + 46), y - h * .55], fill=(70, 170, 236))
    elif k == "divingboard":  # tower at x, y = ground, h, board sticks out w to the right
        h, w = p.get("h", 300), p.get("w", 330)
        for a in (-60, 40):
            d.rectangle([x + a, y - h, x + a + 20, y], fill=(200, 205, 220), outline=INK, width=4)
        for b in range(50, int(h), 55):
            d.rectangle([x - 40, y - b, x + 40, y - b + 12], fill=(200, 205, 220))
        d.rectangle([x - 80, y - h - 24, x + w, y - h], fill=(250, 250, 250), outline=INK, width=5)
    elif k == "lifebuoy":
        s = p.get("s", 60)
        for i in range(8):
            d.arc([x - s, y - s, x + s, y + s], i * 45, i * 45 + 45, fill=(224, 60, 60) if i % 2 else (250, 250, 250), width=int(s * .42))
    elif k == "drain":  # plug hole in the ground, x, y = centre, w, dry = no water left, missing = dashed plug above it
        w = p.get("w", 420)
        h = w * .34
        if not p.get("dry"):
            for i, (q, col) in enumerate(((1.5, (70, 140, 200)), (1.28, (110, 186, 232)), (1.1, (70, 140, 200)))):
                b = math.sin(t * 5 + i) * 8
                d.ellipse([x - w * q / 2 - b, y - h * q / 2, x + w * q / 2 + b, y + h * q / 2], fill=col)
        d.ellipse([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(214, 220, 234), outline=INK, width=6)
        d.ellipse([x - w * .4, y - h * .37, x + w * .4, y + h * .4], fill=(24, 20, 36))
        if not p.get("dry"):
            for i in range(3):
                a = (t * 260 + i * 120) % 360
                q = .36 - i * .08
                d.arc([x - w * q, y - h * q, x + w * q, y + h * q], a, a + 130, fill=(120, 200, 240), width=9)
        if p.get("missing"):
            q = w * .3
            dashed(d, [(x - q, y - h * 1.9), (x + q, y - h * 1.9), (x + q * .8, y - h * .8), (x - q * .8, y - h * .8)])
    elif k == "plug":  # rubber bath plug with a ring, y = bottom, s = size
        s = p.get("s", 1)
        d.ellipse([x - 26 * s, y - 128 * s, x + 26 * s, y - 76 * s], outline=(236, 240, 250), width=max(4, int(10 * s)))
        for a, b, c, col in ((62, 78, 54, (60, 58, 74)), (54, 54, 28, (40, 38, 52)), (46, 28, 0, (40, 38, 52))):
            d.rectangle([x - a * s, y - b * s, x + a * s, y - c * s], fill=col, outline=(20, 18, 30), width=max(2, int(4 * s)))
        d.rectangle([x - 48 * s, y - 72 * s, x - 10 * s, y - 64 * s], fill=(120, 118, 138))
    elif k == "pier":  # wooden pier, y = top edge, h = thickness, posts down to y + leg
        h, leg = p.get("h", 34), p.get("leg", 150)
        for a in range(60, W, 240):
            d.rectangle([a - 16, y + h, a + 16, y + h + leg], fill=(110, 72, 44))
        d.rectangle([0, y, W, y + h], fill=(160, 110, 68))
        for a in range(0, W, 90):
            d.rectangle([a, y, a + 5, y + h], fill=(122, 80, 48))
        d.rectangle([0, y + h - 8, W, y + h], fill=(122, 80, 48))
    elif k == "rod":  # fishing rod from the hand x, y to the tip x2, y2
        x2, y2 = p["x2"] * W, p["y2"]
        d.line([x, y, x2, y2], fill=(90, 56, 34), width=p.get("w", 12))
        d.ellipse([x + (x2 - x) * .2 - 12, y + (y2 - y) * .2 - 12, x + (x2 - x) * .2 + 12, y + (y2 - y) * .2 + 12], fill=(200, 205, 220), outline=INK, width=3)
    elif k == "lines":  # tangled fishing lines: paths = lists of [fx, y]; hot = index that is painted red while it is followed
        def curve(pts):
            q = [(a * W, b) for a, b in pts]
            q = [q[0]] + q + [q[-1]]
            out = []
            for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
                for i in range(24):
                    u = i / 24
                    out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * u ** 3) for j in (0, 1)))
            return out + [q[-1]]
        w = p.get("w", 8)
        cs = [curve(a) for a in p["paths"]]
        for c in cs:
            d.line(c, fill=(58, 44, 40), width=w + 10, joint="curve")
        for c in cs:
            d.line(c, fill=(246, 246, 236), width=w, joint="curve")
        if p.get("hot") is not None:
            c = cs[p["hot"]]
            n = int(len(c) * min(1, max(0, (local - p.get("at", .2)) / p.get("time", 1.3))))
            if n > 1:
                d.line(c[:n], fill=(255, 255, 255), width=w + 14, joint="curve")
                d.line(c[:n], fill=(226, 40, 50), width=w + 4, joint="curve")
    elif k == "snapshot":  # printed photo of a whole scene (bg, props, chars), x, y = centre, w, h, top = first row of the scene that is shown
        w, h = p.get("w", 490), p.get("h", 360)
        key = json.dumps(p, sort_keys=True)
        if key not in _snaps:
            full = world(p["scene"], 1.0, 1.0, 1000)
            top = p.get("top", 560)
            _snaps[key] = full.crop((0, top, W, int(top + W * h / w))).resize((w, h), Image.LANCZOS)
        x0, y0 = int(x - w / 2), int(y - h / 2)
        d.rectangle([x0 - 4, y0 + 2, x0 + w + 12, y0 + h + 12], fill=(140, 98, 62))
        d.rectangle([x0 - 10, y0 - 10, x0 + w + 10, y0 + h + 10], fill=(250, 250, 250))
        d._image.paste(_snaps[key], (x0, y0))
        d.ellipse([x - 13, y0 - 20, x + 13, y0 + 6], fill=(214, 54, 54), outline=INK, width=3)
    elif k == "road":  # road to the horizon, x = centre; missing = bare earth with a dashed outline
        P = lambda q, yy: (x + q * (70 + (yy - HORIZON) * .52), yy)
        gone = p.get("missing")
        d.polygon([P(-1, HORIZON), P(1, HORIZON), P(1, H), P(-1, H)], fill=(150, 112, 78) if gone else (74, 76, 92))
        if gone:
            rnd = random.Random(6)
            for _ in range(60):
                yy = rnd.randint(HORIZON + 10, H - 20)
                a = P(rnd.uniform(-.85, .85), yy)[0]
                d.rectangle([a, yy, a + rnd.randint(14, 44), yy + 7], fill=(128, 94, 64))
            for q in (-1, 1):
                dashed(d, [P(q, HORIZON), P(q, H)], width=10, dash=30)
        else:
            yy = HORIZON + 16
            while yy < H:
                q = 26 + (yy - HORIZON) * .16
                d.polygon([P(-.06, yy), P(.06, yy), P(.06, yy + q), P(-.06, yy + q)], fill=(250, 220, 90))
                yy += q * 1.9
    elif k == "road_roll":  # the road rolled up like a carpet, y = ground, s = size, loose end to the left
        s = p.get("s", 1)
        r = 150 * s
        d.rectangle([x - 330 * s, y - 26 * s, x, y], fill=(74, 76, 92), outline=INK, width=4)
        for i in range(3):
            d.rectangle([x - (310 - i * 90) * s, y - 26 * s, x - (262 - i * 90) * s, y - 14 * s], fill=(250, 220, 90))
        d.ellipse([x - r, y - 2 * r, x + r, y], fill=(74, 76, 92), outline=INK, width=6)
        pts = [(x + r * (1 - i / 150) * math.cos(i * .21 + 1.57), y - r + r * (1 - i / 150) * math.sin(i * .21 + 1.57)) for i in range(132)]
        d.line(pts, fill=(34, 34, 50), width=int(9 * s), joint="curve")
        d.line([(a - 3 * s, b - 10 * s) for a, b in pts[8:110]], fill=(250, 220, 90), width=int(4 * s), joint="curve")
    elif k == "adrift":  # something without gravity: char (a person) or goat True, x, y = centre, s = size, rot = angle, drifts slowly
        key = json.dumps({a: p.get(a) for a in ("char", "goat", "s", "rot")}, sort_keys=True)
        if key not in _adrift:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if p.get("goat"):
                deputy_goat(ImageDraw.Draw(lay), W / 2, 0, still=True)
            else:
                character_at(ImageDraw.Draw(lay), p["char"], W / 2, FOOT, 1.5)
            lay = lay.crop(lay.getbbox())
            q = p.get("s", 1)
            lay = lay.resize((int(lay.width * q), int(lay.height * q)), Image.LANCZOS)
            _adrift[key] = lay.rotate(p.get("rot", 0), expand=True, resample=Image.BICUBIC)
        lay = _adrift[key]
        lay = lay.rotate(math.sin(t * 1.3 + x) * 5, expand=True, resample=Image.BICUBIC)
        a, b = x + math.sin(t * .9 + x) * 12, y + math.sin(t * 1.5 + x * 2) * 16
        d._image.paste(lay, (int(a - lay.width / 2), int(b - lay.height / 2)), lay)
    elif k == "hourglass":  # y = bottom, s = size, level = sand left on top 0 to 1, fall False = the sand stands still
        s, lv = p.get("s", 1), p.get("level", .7)
        h, r, m = 116 * s, 62 * s, y - 130 * s
        d.polygon([(x - r, m - h), (x + r, m - h), (x + 8 * s, m), (x + r, m + h), (x - r, m + h), (x - 8 * s, m)], fill=(206, 234, 242))
        sand, a = (240, 176, 60), h * .82 * lv ** .5
        d.polygon([(x - 8 * s - (r - 8 * s) * a / h, m - a), (x + 8 * s + (r - 8 * s) * a / h, m - a), (x + 7 * s, m), (x - 7 * s, m)], fill=sand)
        a = h * (.16 + .5 * (1 - lv))
        q = r - (r - 8 * s) * a / h * .5
        d.polygon([(x - r + 4 * s, m + h), (x - q + 4 * s, m + h - a * .5), (x, m + h - a), (x + q - 4 * s, m + h - a * .5), (x + r - 4 * s, m + h)], fill=sand)
        if p.get("fall", True):
            d.rectangle([x - 5 * s, m - 4 * s, x + 5 * s, m + h - a + 4 * s], fill=sand)
            for i in range(4):  # dark grains that run down with the stream
                b = m + ((t * 150 * s + i * h / 4) % max(1, h - a))
                d.rectangle([x - 5 * s, b, x + 5 * s, b + 9 * s], fill=(196, 126, 30))
        d.line([(x - r, m - h), (x - 8 * s, m), (x - r, m + h)], fill=INK, width=max(3, int(6 * s)), joint="curve")
        d.line([(x + r, m - h), (x + 8 * s, m), (x + r, m + h)], fill=INK, width=max(3, int(6 * s)), joint="curve")
        for b in (m - h - 14 * s, m + h):
            d.rectangle([x - 78 * s, b, x + 78 * s, b + 16 * s], fill=(150, 96, 56), outline=INK, width=max(2, int(4 * s)))
    elif k == "tree":  # fruit tree, y = ground, s = size
        s = p.get("s", 1)
        d.rectangle([x - 34 * s, y - 300 * s, x + 34 * s, y], fill=(120, 78, 48))
        d.rectangle([x + 10 * s, y - 300 * s, x + 34 * s, y], fill=(98, 62, 38))
        for a, b, e, g, col in ((-210, -470, 210, -270, (58, 140, 76)), (-150, -580, 160, -330, (74, 160, 88)), (-90, -640, 100, -560, (74, 160, 88)), (-170, -430, -60, -390, (98, 184, 108)), (20, -540, 120, -500, (98, 184, 108))):
            d.rectangle([x + a * s, y + b * s, x + e * s, y + g * s], fill=col)
    elif k == "wall_hole":  # hole in the wall with exactly the outline of char, y = foot, s = scale
        wall_hole(d, x, p.get("y", FOOT), p["char"], p.get("s", 1.5), p.get("rubble", True))
    elif k == "keypad":  # number keys 1 to 5 and 6 to 0, x, y = centre, w, smudge = string of the dirty keys
        w = p.get("w", 800)
        q = w / 5.5
        x0, y0 = x - q * 2.5, y - q
        d.rounded_rectangle([x - w / 2, y - q * 1.25, x + w / 2, y + q * 1.25], radius=int(q * .16), fill=(60, 66, 86), outline=INK, width=max(4, int(q * .06)))
        for i, ch in enumerate("1234567890"):
            a, b = x0 + (i % 5) * q, y0 + (i // 5) * q
            m = q * .08
            d.rounded_rectangle([a + m, b + m, a + q - m, b + q - m], radius=int(q * .1), fill=(244, 246, 250), outline=(176, 182, 200), width=max(2, int(q * .04)))
            if ch in p.get("smudge", ""):  # chocolate finger marks beside the digit
                rnd = random.Random(int(ch))
                for ox, oy, r in ((.2, .27, .12), (.79, .75, .14), (.78, .24, .08), (.22, .76, .08)):
                    ox += rnd.uniform(-.04, .04)
                    _round_hole(d, a + q * ox, b + q * oy, q * r, (122, 72, 40))
            d.text((a + q / 2, b + q / 2), ch, font=font(int(q * .52)), fill=INK, anchor="mm")
    elif k == "safe":  # big closed safe with a wheel and a small keypad, y = ground, s = size, smudge
        s = p.get("s", 1)
        d.rectangle([x - 300 * s, y - 640 * s, x + 300 * s, y - 30 * s], fill=(96, 106, 130), outline=INK, width=int(10 * s))
        for sx in (-1, 1):
            d.rectangle([x + sx * 220 * s - 50 * s, y - 34 * s, x + sx * 220 * s + 50 * s, y], fill=(56, 62, 82))
        d.rectangle([x - 250 * s, y - 590 * s, x + 250 * s, y - 80 * s], fill=(130, 142, 168), outline=(70, 78, 100), width=int(10 * s))
        for b in (-510, -200):
            d.rectangle([x - 280 * s, y + (b - 40) * s, x - 236 * s, y + (b + 40) * s], fill=(70, 78, 100))
        cy = y - 220 * s
        for i in range(4):
            a = i * math.pi / 4 + .2
            dx, dy = 104 * s * math.cos(a), 104 * s * math.sin(a)
            d.line([x - dx, cy - dy, x + dx, cy + dy], fill=(214, 220, 234), width=int(16 * s))
        d.ellipse([x - 78 * s, cy - 78 * s, x + 78 * s, cy + 78 * s], outline=(214, 220, 234), width=int(16 * s))
        d.ellipse([x - 28 * s, cy - 28 * s, x + 28 * s, cy + 28 * s], fill=YELLOW, outline=INK, width=int(5 * s))
        prop(d, {"t": "keypad", "x": x / W, "y": y - 460 * s, "w": 390 * s, "smudge": p.get("smudge", "")}, t, local, dur)
    elif k == "door":  # loose door, x = centre, y = bottom, w, h, color; missing = dashed outline on the wall
        w, h = p.get("w", 270), p.get("h", 520)
        if p.get("missing"):
            dashed(d, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)], width=10, dash=26)
        else:
            c = tuple(p.get("color", (190, 62, 58)))
            dk = tuple(max(0, v - 42) for v in c)
            d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=c, outline=INK, width=7)
            for a, b in ((.90, .56), (.44, .10)):
                d.rectangle([x - w * .32, y - h * a, x + w * .32, y - h * b], outline=dk, width=9)
            d.ellipse([x + w * .34, y - h * .52, x + w * .34 + 26, y - h * .52 + 26], fill=YELLOW, outline=INK, width=4)
    elif k == "boat_load":  # rented boat, y = water level, s = size, sink = how deep it lies (28 empty, 100 heavy), char = person in it, cargo = [{grid or name, dx, dy, px, pal}] on its edge, night = night sea
        s, nt = p.get("s", 1), p.get("night")
        y += math.sin(t * 1.7 + x * .01) * 5 * s
        top = y - (205 - p.get("sink", 28)) * s
        for q in p.get("cargo", []):
            sprite(d, x + q["dx"] * s, top + q["dy"] * s, q.get("grid") or q["name"], max(1, round(q.get("px", 10) * s)), q.get("pal"))
        if p.get("char"):
            c = dict(p["char"])
            cs = c.get("scale", 1.0)
            c.update({"x": (x + c.get("dx", 0) * s) / W, "y": top + 74 * cs, "still": True})
            character(d, c, t)
        col = tuple(p.get("color", [240, 200, 80]))
        dk = tuple(max(0, v - 34) for v in col)

        def edge(v):  # half width of the hull v below its edge
            return (166 - 52 * (v / 205) ** 1.6) * s
        for a, b, cc in ((0, 122, col), (122, 136, (250, 250, 250)), (136, 205, (206, 60, 56))):
            pts = [(a + (b - a) * i / 6) for i in range(7)]
            d.polygon([(x - edge(v), top + v * s) for v in pts] + [(x + edge(v), top + v * s) for v in reversed(pts)], fill=cc)
        for v in (44, 82):
            d.rectangle([x - edge(v), top + v * s, x + edge(v), top + (v + 5) * s], fill=dk)
        d.rectangle([x - 174 * s, top - 8 * s, x + 174 * s, top + 14 * s], fill=(130, 86, 50))
        # water in front of the hull
        w0, n = 190 * s, 20
        up = [(x - w0 + 2 * w0 * i / n, y + math.sin(t * 3 + i * .9) * 4 * s) for i in range(n + 1)]
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(up + [(x + w0, y + 190 * s), (x - w0, y + 190 * s)], fill=255)
        d._image.paste(background("harbor_night" if nt else "harbor"), (0, 0), m)
        d.line(up, fill=(236, 248, 252), width=max(3, int(6 * s)))
    elif k == "lighthouse":  # y = ground, s = size, lit = beam of light
        s = p.get("s", 1)
        if p.get("lit"):
            for sx in (-1, 1):
                d.polygon([(x, y - 640 * s), (x + sx * 900, y - 640 * s - 150), (x + sx * 900, y - 640 * s + 90)], fill=(255, 240, 170))
        for i in range(6):
            a, b = 112 - i * 9, 103 - i * 9
            q0, q1 = y - i * 94 * s, y - (i + 1) * 94 * s
            d.polygon([(x - a * s, q0), (x + a * s, q0), (x + b * s, q1), (x - b * s, q1)], fill=(250, 250, 250) if i % 2 else (52, 132, 148))
        d.rectangle([x - 30 * s, y - 84 * s, x + 30 * s, y], fill=(70, 46, 50))
        for v in (250, 440):
            d.rectangle([x - 14 * s, y - (v + 40) * s, x + 14 * s, y - v * s], fill=INK)
        d.rectangle([x - 88 * s, y - 582 * s, x + 88 * s, y - 562 * s], fill=INK)
        d.rectangle([x - 44 * s, y - 690 * s, x + 44 * s, y - 582 * s], fill=(255, 226, 90), outline=INK, width=max(3, int(9 * s)))
        d.polygon([(x - 66 * s, y - 688 * s), (x + 66 * s, y - 688 * s), (x, y - 756 * s)], fill=(52, 132, 148))
    elif k == "stairs":  # spiral staircase without a house around it, y = ground, h = height
        h, n = p.get("h", 560), max(4, int(p.get("h", 560) / 34))
        steps = [(math.cos(i * .62), math.sin(i * .62), y - (i + 1) * h / n) for i in range(n)]
        for front in (False, True):
            if front:
                d.rectangle([x - 11, y - h, x + 11, y], fill=(176, 182, 204))
            for cx, sz, yy in steps:
                if (sz >= 0) == front:
                    a, b = sorted((x, x + cx * 112))
                    d.rectangle([a - 16, yy, b + 16, yy + 16], fill=(222, 170, 112) if front else (146, 104, 74))
        d.rectangle([x - 130, y - h - 4, x + 130, y - h + 18], fill=(222, 170, 112))
    elif k == "pole":  # the North Pole, y = ground, s = size, missing = dashed outline above a hole
        s = p.get("s", 1)
        w, h = 34 * s, 520 * s
        if p.get("missing"):
            d.rectangle([x - 84 * s, y - 20 * s, x + 84 * s, y + 22 * s], fill=(236, 246, 253))
            d.rectangle([x - 66 * s, y - 10 * s, x + 66 * s, y + 14 * s], fill=(20, 34, 66))
            dashed(d, [(x - w, y - h), (x + w, y - h), (x + w, y - 14 * s), (x - w, y - 14 * s)])
        else:
            d.rectangle([x - w, y - h, x + w, y], fill=(250, 250, 250))
            for i in range(5):
                b = y - h + i * h / 5
                d.polygon([(x - w, b + h * .1), (x + w, b), (x + w, b + h * .1), (x - w, b + h * .2)], fill=(214, 54, 54))
            d.rectangle([x - w, y - h, x + w, y], outline=INK, width=max(3, int(6 * s)))
            r = 46 * s
            d.ellipse([x - r, y - h - 2 * r + 8 * s, x + r, y - h + 8 * s], fill=(255, 206, 60), outline=INK, width=max(3, int(6 * s)))
    elif k == "compass":  # x, y = centre, r = radius, to = [fx, y] the red needle points exactly there, wobble = degrees
        r = p.get("r", 100)
        a = math.atan2(p["to"][1] - y, p["to"][0] * W - x) + math.radians(p.get("wobble", 1)) * math.sin(t * 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(196, 146, 50), outline=INK, width=max(4, int(r * .06)))
        d.ellipse([x - r * .82, y - r * .82, x + r * .82, y + r * .82], fill=(250, 248, 236))
        for i in range(12):
            q = i * math.pi / 6
            d.line([x + r * .68 * math.cos(q), y + r * .68 * math.sin(q), x + r * .78 * math.cos(q), y + r * .78 * math.sin(q)], fill=(150, 140, 130), width=max(3, int(r * .04)))
        dx, dy = math.cos(a) * r, math.sin(a) * r
        for m, col in ((-.62, (150, 156, 176)), (.74, (220, 40, 48))):
            d.polygon([(x + dx * m, y + dy * m), (x - dy * .15, y + dx * .15), (x + dy * .15, y - dx * .15)], fill=col)
        d.ellipse([x - r * .09, y - r * .09, x + r * .09, y + r * .09], fill=INK)
    elif k == "beam":  # red dashed line that grows from x, y to x2, y2
        a = ease((local - p.get("at", .1)) / p.get("time", .5))
        x2, y2 = p["x2"] * W, p["y2"]
        n = int(math.hypot(x2 - x, y2 - y) / 34)
        for i in range(int(n * a)):
            q0, q1 = i / n, (i + .6) / n
            e = [x + (x2 - x) * q0, y + (y2 - y) * q0, x + (x2 - x) * q1, y + (y2 - y) * q1]
            d.line(e, fill=(255, 255, 255), width=20)
            d.line(e, fill=(220, 40, 48), width=12)
    elif k == "polarbear":  # looks to the right and down, y = ground, s = size
        s = p.get("s", 1)
        c, c2 = (248, 246, 236), (218, 218, 216)
        for a in (-150, -86, 30, 92):
            d.rectangle([x + a * s, y - 90 * s, x + (a + 48) * s, y], fill=c2 if a in (-86, 30) else c)
        d.rectangle([x - 170 * s, y - 230 * s, x + 150 * s, y - 66 * s], fill=c)
        d.rectangle([x - 190 * s, y - 200 * s, x - 168 * s, y - 166 * s], fill=c)
        b = 5 * math.sin(t * 3) * s
        d.rectangle([x + 110 * s, y - 250 * s + b, x + 236 * s, y - 136 * s + b], fill=c)
        d.rectangle([x + 226 * s, y - 196 * s + b, x + 284 * s, y - 136 * s + b], fill=c2)
        d.rectangle([x + 266 * s, y - 200 * s + b, x + 290 * s, y - 176 * s + b], fill=INK)
        d.rectangle([x + 118 * s, y - 276 * s + b, x + 150 * s, y - 246 * s + b], fill=c2)
        d.rectangle([x + 196 * s, y - 218 * s + b, x + 212 * s, y - 198 * s + b], fill=INK)
    elif k == "camptent":  # y = ground, s = size, open = the front is open and shows what holds it up (pole true)
        s = p.get("s", 1)
        top = y - 520 * s
        d.polygon([(x, top), (x - 330 * s, y), (x + 330 * s, y)], fill=(70, 140, 130), outline=INK)
        d.polygon([(x, top), (x + 330 * s, y), (x + 200 * s, y)], fill=(52, 112, 108))
        if p.get("open"):
            d.polygon([(x, top + 50 * s), (x - 200 * s, y), (x + 200 * s, y)], fill=(40, 34, 56))
            prop(d, {"t": "pole", "x": p.get("x", .5), "y": y, "s": 1.06 * s}, t, local, dur)
        else:
            d.line([x, top + 50 * s, x, y], fill=(38, 84, 84), width=int(8 * s))
    elif k == "volcano":  # y = ground, s = size, missing = dashed outline, smoke = False without smoke
        s = p.get("s", 1)
        rim = [(-92, -520), (-60, -494), (-24, -512), (14, -490), (52, -512), (92, -520)]
        out = [(-330, 0), (-262, -120), (-190, -280), (-130, -430)] + rim + [(130, -430), (190, -280), (262, -120), (330, 0)]
        P = lambda q: [(x + a * s, y + b * s) for a, b in q]
        if p.get("smoke", True):
            for i in range(7):
                ph = (t * .22 + i / 7) % 1
                r = (26 + 52 * ph) * s
                cx, cy = x + math.sin(i * 2.4) * 50 * s * ph + 90 * s * ph, y - (535 + 130 * ph) * s
                c = int(120 + 70 * ph)
                d.rectangle([cx - r, cy - r, cx + r, cy + r], fill=(c, c - 8, c + 4))
        if p.get("missing"):
            dashed(d, P(out), width=11, dash=30)
        else:
            d.polygon(P(out), fill=(112, 78, 78))
            d.polygon(P([(14, -490), (52, -512), (92, -520), (130, -430), (190, -280), (262, -120), (330, 0), (120, 0), (60, -220)]), fill=(92, 62, 66))
            d.polygon(P([(-92, -520), (-60, -494), (-24, -512), (14, -490), (52, -512), (92, -520), (104, -490), (70, -440), (66, -300), (34, -290), (28, -410), (4, -420), (-4, -200), (-44, -190),
                         (-46, -400), (-76, -430), (-86, -350), (-112, -350), (-108, -490)]), fill=(246, 110, 40))
            for i in range(4):  # lava that glows on its way down
                ph = (t * .35 + i / 4) % 1
                b = y - (440 - 230 * ph) * s
                d.rectangle([x - 34 * s, b, x - 14 * s, b + 22 * s], fill=(255, 210, 70))
    elif k == "dino":  # skeleton with three horns, y = ground, px = cell, missing = dashed outline, wrong = head on the tail
        px = p.get("px", 17)
        if p.get("missing"):
            out = [(-24, -20), (-23, -26), (-19, -21), (-16, -27), (-13, -22), (-8, -26), (-5, -22), (10, -21), (25, -13), (25, -11), (11, -12), (11, 0), (6, 0), (5, -9), (-3, -9), (-3, 0), (-8, 0), (-8, -11), (-13, -13), (-25, -13)]
            dashed(d, [(x + a * px, y + b * px) for a, b in out], width=10, dash=28)
        else:
            parts = [("dino_ribs", 1, -13.4), ("dino_leg", -5, -4.5), ("dino_leg", 8.5, -4.5)]
            parts += [("dino_skull", 18.5, -16.4), ("dino_tail_l", -15, -13.9)] if p.get("wrong") else [("dino_skull", -16, -16.4), ("dino_tail", 17, -13.9)]
            for n, a, b in parts:
                g = [r[::-1] for r in SPRITES["dino_tail"]] if n == "dino_tail_l" else SPRITES[n]
                sprite(d, x + a * px, y + b * px, g, px, {"B": [238, 228, 200], "K": [60, 40, 50]})
    elif k == "suitcase":  # closed, y = bottom, w, h, color
        w, h, c = p.get("w", 300), p.get("h", 220), tuple(p.get("color", [170, 90, 60]))
        dk = tuple(max(0, v - 45) for v in c)
        d.rectangle([x - w * .16, y - h - 34, x + w * .16, y - h + 8], outline=INK, width=14)
        d.rounded_rectangle([x - w / 2, y - h, x + w / 2, y], radius=22, fill=c, outline=INK, width=8)
        for a in (-.3, .3):
            d.rectangle([x + a * w - 15, y - h + 8, x + a * w + 15, y - 8], fill=dk)
            d.rectangle([x + a * w - 19, y - h * .62, x + a * w + 19, y - h * .62 + 30], fill=(236, 200, 90))
    elif k == "belt":  # conveyor belt, y = top edge, runs to the right
        d.rectangle([0, y, W, y + 34], fill=(50, 52, 68))
        for i in range(-1, 14):
            a = i * 90 + (t * 60 if p.get("run", True) else 0) % 90
            d.rectangle([a, y, a + 8, y + 34], fill=(84, 88, 108))
        d.rectangle([0, y + 34, W, y + 120], fill=(150, 158, 178))
        d.rectangle([0, y + 34, W, y + 44], fill=(190, 198, 214))
    elif k == "xray":  # suitcase on the scanner screen, y = centre, w, h, items = [{name or grid, dx, dy, px, turn (quarter turns), pal}]
        w, h = p.get("w", 760), p.get("h", 230)
        d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(12, 24, 44), outline=INK, width=8)
        cw = w - 50
        d.rounded_rectangle([x - cw / 2, y - h / 2 + 18, x + cw / 2, y + h / 2 - 18], radius=26, fill=(28, 74, 104), outline=(96, 176, 206), width=7)
        for i in p.get("items", []):
            g = i.get("grid") or SPRITES[i["name"]]
            wd = max(len(r) for r in g)
            g = [r.ljust(wd, ".") for r in g]
            for _ in range(i.get("turn", 0)):
                g = ["".join(r) for r in zip(*g[::-1])]
            sprite(d, x + i.get("dx", 0), y + i.get("dy", 0), g, i.get("px", 8), {"B": [206, 240, 246], "K": [28, 74, 104], **i.get("pal", {})})
        if p.get("label"):
            f = font(p.get("label_size", 36))
            tw = d.textlength(p["label"], font=f)
            d.rectangle([x - w / 2, y - h / 2 - 26, x - w / 2 + tw + 36, y - h / 2 + 28], fill=(250, 250, 250), outline=INK, width=6)
            d.text((x - w / 2 + 18, y - h / 2 + 1), p["label"], font=f, fill=INK, anchor="lm")
    elif k == "torch":  # burning torch on the wall, y = centre of the holder
        d.rectangle([x - 9, y, x + 9, y + 90], fill=(110, 72, 44))
        d.rectangle([x - 22, y - 8, x + 22, y + 12], fill=(60, 60, 80))
        for i, (r, h, col) in enumerate(((26, 74, (236, 110, 40)), (17, 50, (255, 180, 50)), (8, 26, (255, 240, 170)))):
            f = 9 * math.sin(t * 9 + x + i)
            d.rectangle([x - r, y - 8 - h * .7, x + r, y - 8], fill=col)
            d.rectangle([x - r * .55 + f * .4, y - 8 - h - f, x + r * .55 + f * .4, y - 8], fill=col)
    elif k == "ghost":  # classic bedsheet ghost, y = bottom, s = size, stain = gravy on the sheet, still
        s = p.get("s", 1)
        y += 0 if p.get("still") else math.sin(t * 3) * 12
        for r, b in ((70, 430), (110, 410), (136, 376), (150, 330)):
            d.rectangle([x - r * s, y - b * s, x + r * s, y - 40 * s], fill=(246, 246, 250))
        for i in range(5):
            a = x + (-150 + i * 60) * s
            q = 0 if i % 2 == 0 else 34 * s
            d.rectangle([a, y - 60 * s, a + 60 * s, y - q], fill=(246, 246, 250))
        for a in (-96, 20, 100):
            d.rectangle([x + a * s, y - 210 * s, x + (a + 8) * s, y - 50 * s], fill=(214, 218, 234))
        for a in (-48, 48):
            _round_hole(d, x + a * s, y - 310 * s, 26 * s, (24, 26, 44))
        if p.get("stain"):
            for a, b, r in ((70, 170, 30), (-60, 120, 22), (10, 214, 16), (112, 262, 13)):
                _round_hole(d, x + a * s, y - b * s, r * s, (150, 92, 44))
    elif k == "bedsheet":  # white sheet with holes. y = top edge, w, h, holes = [[dx, dy, r]] from the middle of the top edge
        # as = "curtain" (on a rod), "flag" (on a golf pole at the left, ground = y of its foot) or "table" (cloth over a table), back = colour behind the holes
        w, h, how = p.get("w", 420), p.get("h", 460), p.get("as", "curtain")
        if how == "curtain":
            d.rectangle([x - w / 2 - 34, y - 22, x + w / 2 + 34, y - 4], fill=(222, 170, 60))
            for sx in (-1, 1):
                d.rectangle([x + sx * (w / 2 + 34) - 15, y - 30, x + sx * (w / 2 + 34) + 15, y + 4], fill=(222, 170, 60))
        elif how == "flag":
            d.rectangle([x - w / 2 - 18, y - 40, x - w / 2, p.get("ground", 1262)], fill=(240, 220, 90))
            d.rectangle([x - w / 2 - 27, y - 58, x - w / 2 + 9, y - 34], fill=(214, 54, 54))
        else:
            for sx in (-1, 1):
                d.rectangle([x + sx * (w / 2 - 40) - 16, y + h - 10, x + sx * (w / 2 - 40) + 16, p.get("ground", 1262)], fill=(96, 60, 40))
        d.rectangle([x - w / 2, y, x + w / 2, y + h], fill=(246, 246, 250))
        n = max(2, int(w / 100))
        for i in range(1, n):
            a = x - w / 2 + i * w / n
            d.rectangle([a - 4, y + 34, a + 4, y + h - 20], fill=(222, 226, 240))
        if how == "table":
            d.rectangle([x - w / 2 - 14, y - 26, x + w / 2 + 14, y + 6], fill=(255, 255, 255))
            d.rectangle([x - w / 2 - 14, y + 6, x + w / 2 + 14, y + 14], fill=(214, 218, 234))
        for a, b, r in p.get("holes", []):
            _round_hole(d, x + a, y + b, r, tuple(p.get("back", (24, 26, 44))))
    elif k == "ballchain":  # chain and iron ball that float in the air, x, y = centre of the ball, s
        s = p.get("s", 1)
        y += math.sin(t * 5) * 10
        for i in range(6):
            a, b = x - (70 + i * 34) * s, y - (30 + i * 26) * s + math.sin(t * 6 + i) * 8
            d.rectangle([a - 20 * s, b - 14 * s, a + 20 * s, b + 14 * s], outline=(176, 182, 204), width=int(9 * s))
        _round_hole(d, x, y, 66 * s, (48, 50, 70))
        d.rectangle([x - 34 * s, y - 40 * s, x - 14 * s, y - 20 * s], fill=(130, 136, 164))
    elif k == "zebra":  # looks to the right, y = ground, s = size, bare = without stripes
        zebra(d, x, y, p.get("s", 1), t, p.get("bare", False))
    elif k == "cement":  # wet cement seen from above, y = top edge, h, tracks = list in the order of time (the last one lies on top)
        cement(d, y, p["h"], p.get("tracks", []))
    elif k == "unicycle":  # y = ground, s = size, spins
        s = p.get("s", 1)
        r = 74 * s
        d.rectangle([x - 9 * s, y - 230 * s, x + 9 * s, y - r], fill=(196, 60, 70))
        d.ellipse([x - r, y - 2 * r, x + r, y], outline=(36, 36, 52), width=int(18 * s))
        for i in range(4):
            a = t * 1.5 + i * math.pi / 4
            d.line([x - math.cos(a) * r * .8, y - r - math.sin(a) * r * .8, x + math.cos(a) * r * .8, y - r + math.sin(a) * r * .8], fill=(150, 156, 176), width=max(2, int(4 * s)))
        d.rectangle([x - 58 * s, y - r - 8 * s, x + 58 * s, y - r + 8 * s], fill=(90, 94, 116))
    elif k == "skis":  # two skis under the feet and two poles, y = ground, s = size
        s = p.get("s", 1)
        for sx in (-1, 1):
            a = x + sx * 128 * s
            d.rectangle([a - 5 * s, y - 230 * s, a + 5 * s, y + 6 * s], fill=(90, 94, 116))
            d.rectangle([a - 16 * s, y - 34 * s, a + 16 * s, y - 24 * s], fill=(40, 40, 60))
            b = x + sx * 26 * s
            d.polygon([(b - 15 * s, y - 14 * s), (b + 15 * s, y - 14 * s), (b + sx * 26 * s + 19 * s, y + 52 * s), (b + sx * 27 * s, y + 70 * s), (b + sx * 26 * s - 19 * s, y + 52 * s)], fill=(70, 150, 220), outline=INK)
    elif k == "pogo":  # pogo stick, y = ground, s = size
        s = p.get("s", 1)
        d.rectangle([x - 9 * s, y - 190 * s, x + 9 * s, y - 20 * s], fill=(240, 150, 50))
        for i in range(5):
            d.rectangle([x - 22 * s, y - (92 - i * 15) * s, x + 22 * s, y - (84 - i * 15) * s], fill=(110, 116, 140))
        d.rectangle([x - 70 * s, y - 116 * s, x + 70 * s, y - 98 * s], fill=(60, 64, 86))
        d.ellipse([x - 34 * s, y - 24 * s, x + 34 * s, y + 2 * s], fill=(40, 40, 60))
    elif k == "ferris":
        ferris(d, p, x, y, t, local)
    elif k == "cabin":
        cabin(d, x, y, p.get("w", 640), CABINS[p.get("color", 0)], t, p.get("rider"), p.get("item"), p.get("name"), p.get("mark"))
    elif k == "ufo":
        ufo(d, x, y + 10 * math.sin(t * 2.4), p.get("s", 1), t, p.get("dash", False), p.get("pilot"), p.get("cup", False))
    elif k == "cable":  # bitten power cable with sparks, x, y = the gap, length to the left and the right edge
        for a, b in ((0, x - 46), (x + 46, W)):
            d.rectangle([a, y - 9, b, y + 9], fill=(30, 28, 44))
        for sx in (-1, 1):
            for j in (-8, 4):
                d.rectangle([min(x + sx * 46, x + sx * 26), y + j, max(x + sx * 46, x + sx * 26), y + j + 5], fill=(240, 150, 60))
        rnd = random.Random(int(t * 12))
        for _ in range(7):
            a, b = x + rnd.randint(-34, 34), y + rnd.randint(-46, 20)
            d.rectangle([a - 6, b - 6, a + 6, b + 6], fill=rnd.choice((YELLOW, (255, 255, 255), (150, 220, 255))))
    elif k == "fridges":
        fridges(d, p, x, y, local)
    elif k == "car":  # small car that looks to the left, y = ground, s = size, color
        s = p.get("s", 1)
        c = tuple(p.get("color", (240, 120, 70)))
        d.rectangle([x - 110 * s, y - 230 * s, x + 130 * s, y - 130 * s], fill=c)
        d.rectangle([x - 92 * s, y - 212 * s, x + 4 * s, y - 134 * s], fill=(190, 226, 242))
        d.rectangle([x + 22 * s, y - 212 * s, x + 112 * s, y - 134 * s], fill=(190, 226, 242))
        d.rectangle([x - 210 * s, y - 136 * s, x + 200 * s, y - 40 * s], fill=c)
        d.rectangle([x - 218 * s, y - 62 * s, x + 208 * s, y - 40 * s], fill=(90, 94, 116))
        d.rectangle([x - 212 * s, y - 118 * s, x - 184 * s, y - 88 * s], fill=(255, 236, 150))
        for a in (-124, 116):
            d.ellipse([x + (a - 48) * s, y - 96 * s, x + (a + 48) * s, y], fill=(40, 40, 60))
            d.ellipse([x + (a - 20) * s, y - 68 * s, x + (a + 20) * s, y - 28 * s], fill=(190, 194, 210))
    elif k == "crosswalk":  # street with a crosswalk, y = top edge, missing = only the empty street
        d.rectangle([0, y, W, H], fill=(84, 88, 106))
        d.rectangle([0, y, W, y + 14], fill=(170, 174, 188))
        if not p.get("missing"):
            for a in range(int(x - 330), int(x + 331), 120):
                d.polygon([(a - 30, y + 24), (a + 30, y + 24), (a + 44, y + 330), (a - 44, y + 330)], fill=(240, 240, 244))
    elif k == "train":  # steam engine that looks right and its cars, x = nose, y = top of the rail, go = pixels a second to the right
        train(d, p, x + p.get("go", 0) * local, y, t)
    elif k == "rail_car":  # single car, x = centre, y = top of the rail, s, dining
        rail_car(d, x - 125 * p.get("s", 1), y, p.get("s", 1), 0, p.get("dash", False), p.get("dining", False))
    elif k == "tunnel":
        tunnel(d, p, x, y, t)
    elif k == "tunnel_side":
        tunnel_side(d, p, y)
    elif k == "viaduct":
        viaduct(d, y)
    elif k == "clockwork":
        clockwork(d, p, t, local)
    elif k == "gear":  # single gear, y = centre, r (multiple of 5), spin, turn = angle
        gear(d, x, y, p.get("r", 200), round(p.get("r", 200) / p.get("tooth", 10)), p.get("turn", 0) + p.get("spin", 0) * t)
    elif k == "clock":  # big round clock, y = centre, r, from and to = minutes since twelve, within time seconds, bite
        q = min(1, max(0, (local - p.get("at", 0)) / p.get("time", 1)))
        m0 = p.get("from", 120)
        clock_face(d, x, y, p.get("r", 300), m0 + (p.get("to", m0) - m0) * q, p.get("bite", False))
    elif k == "deputy":
        deputy_goat(d, x, t, p.get("chew", False), p.get("still", False)) if not p.get("lift") else lifted_goat(d, p, x, t)
    elif k in ("goat", "pony", "boat"):
        getattr(R, k)(d, x, t)
    elif k == "tent":
        R.tent(d, x)
    elif k == "bars":  # jail bars in front of everything between x0 and x1
        for a in range(int(p.get("x0", 0) * W), int(p.get("x1", 1) * W) + 1, 90):
            d.rectangle([a - 9, 640, a + 9, FOOT + 10], fill=(70, 74, 96))
        d.rectangle([p.get("x0", 0) * W - 9, 620, p.get("x1", 1) * W + 9, 646], fill=(70, 74, 96))
    elif k == "warning_sign":  # big sign on two posts, y = ground, text, mark = "!" at the end: true, false or "dashed" (stolen)
        f, m = font(p.get("size", 150)), p.get("mark", True)
        tw = d.textlength(p["text"], font=f)
        w = tw + 210
        for sx in (-1, 1):
            d.rectangle([x + sx * w * .32 - 16, y - 330, x + sx * w * .32 + 16, y], fill=(130, 86, 50), outline=INK, width=4)
        d.rectangle([x - w / 2, y - 560, x + w / 2, y - 300], fill=(250, 250, 250), outline=(214, 54, 54), width=20)
        d.text((x - w / 2 + 50, y - 430), p["text"], font=f, fill=INK, anchor="lm")
        a, b = x + w / 2 - 88, y - 430
        if m == "dashed":
            dashed(d, [(a - 24, b - 82), (a + 24, b - 82), (a + 24, b + 26), (a - 24, b + 26)], (214, 54, 54), 7, 13)
            dashed(d, [(a - 24, b + 44), (a + 24, b + 44), (a + 24, b + 84), (a - 24, b + 84)], (214, 54, 54), 7, 13)
        elif m:
            d.rectangle([a - 24, b - 82, a + 24, b + 26], fill=(214, 54, 54))
            d.rectangle([a - 24, b + 44, a + 24, b + 84], fill=(214, 54, 54))
    elif k == "shark":  # y = water level, s, fin = only the fin, else a friendly head that looks left, swim = pixels it moves left and right
        s = p.get("s", 1)
        x += p.get("swim", 0) * math.sin(t * 1.3)
        c, c2 = (96, 112, 140), (74, 88, 116)
        if p.get("fin", True):
            for i in range(8):  # straight at the back, sloping at the front, it swims to the left
                d.rectangle([x + (52 - 18 * i) * s, y - (160 - 20 * i) * s, x + (84 + (2 - i if i < 4 else i - 5) * 6) * s, y - (139 - 20 * i) * s], fill=c)
                d.rectangle([x + (66 + (2 - i if i < 4 else i - 5) * 6) * s, y - (160 - 20 * i) * s, x + (84 + (2 - i if i < 4 else i - 5) * 6) * s, y - (139 - 20 * i) * s], fill=c2)
        else:
            d.rectangle([x - 150 * s, y - 210 * s, x + 170 * s, y], fill=c)
            d.rectangle([x - 200 * s, y - 180 * s, x - 150 * s, y - 60 * s], fill=c)
            d.rectangle([x + 170 * s, y - 150 * s, x + 230 * s, y], fill=c)
            for i in range(6):
                d.rectangle([x + (60 - 18 * i) * s, y - (330 - 20 * i) * s, x + 100 * s, y - (309 - 20 * i) * s], fill=c2)
            d.rectangle([x - 186 * s, y - 84 * s, x + 60 * s, y], fill=(238, 242, 250))
            d.rectangle([x - 170 * s, y - 92 * s, x + 20 * s, y - 56 * s], fill=(120, 30, 40))
            for i in range(8):
                d.rectangle([x - (166 - 24 * i) * s, y - 92 * s, x - (152 - 24 * i) * s, y - 76 * s], fill=(250, 250, 250))
            d.rectangle([x - 108 * s, y - 158 * s, x - 78 * s, y - 126 * s], fill=INK)
            d.rectangle([x - 100 * s, y - 152 * s, x - 90 * s, y - 142 * s], fill=(250, 250, 250))
        for i in range(5):
            a = x + (i - 2) * 58 * s
            d.rectangle([a - 26 * s, y - 6 * s + 5 * math.sin(t * 5 + i), a + 26 * s, y + 9 * s], fill=(236, 250, 252))
    elif k == "surf":  # sea in front of a swimmer, from y down to y2, use it with front
        d.rectangle([0, y, W, p.get("y2", H)], fill=(52, 166, 190))
        for r in range(int((p.get("y2", H) - y) // 70) + 1):
            for i in range(-1, 9):
                a = i * 150 + (75 if r % 2 else 0) + 18 * math.sin(t * 2 + r)
                if y + r * 70 + 9 < p.get("y2", H):
                    d.rectangle([a, y + r * 70, a + 84, y + r * 70 + 9], fill=(236, 250, 252) if r == 0 else (112, 204, 216))
    elif k == "parasol":  # y = ground, s, color
        s, c = p.get("s", 1), tuple(p.get("color", [214, 70, 80]))
        d.rectangle([x - 9 * s, y - 620 * s, x + 9 * s, y], fill=(240, 240, 244), outline=INK, width=3)
        for i, (a, b) in enumerate(((90, 660), (170, 620), (240, 580), (280, 540))):
            for j in range(6):
                q = -a + j * a / 3
                d.rectangle([x + q * s, y - b * s, x + (q + a / 3) * s, y - (b - 41) * s], fill=c if j % 2 else (250, 250, 250))
    elif k == "lifechair":  # high seat of the lifeguard, y = ground, h = height of the seat
        h = p.get("h", 420)
        for sx in (-1, 1):
            d.line([x + sx * 110, y - h, x + sx * 170, y], fill=INK, width=34)
            d.line([x + sx * 110, y - h, x + sx * 170, y], fill=(246, 246, 246), width=24)
        for i in range(1, 4):
            b = y - h * i / 4
            d.rectangle([x - 158 + 12 * i, b - 12, x + 158 - 12 * i, b + 12], fill=(214, 54, 54), outline=INK, width=4)
        d.rectangle([x - 180, y - h - 14, x + 180, y - h + 24], fill=(214, 54, 54), outline=INK, width=5)
    elif k == "sandcastle":  # y = ground, s, phone = red telephone on the middle tower
        s = p.get("s", 1)
        c, c2 = (222, 180, 112), (190, 146, 84)
        for a, b, w, q in ((-150, 0, 100, 210), (50, 0, 100, 210), (-60, 0, 120, 270)):
            d.rectangle([x + a * s, y - q * s, x + (a + w) * s, y], fill=c, outline=c2, width=max(3, int(6 * s)))
            for i in range(3):
                e = a + i * w * .38
                d.rectangle([x + e * s, y - (q + 26) * s, x + (e + w * .24) * s, y - q * s], fill=c2)
        d.rectangle([x - 170 * s, y - 90 * s, x + 170 * s, y], fill=c, outline=c2, width=max(3, int(6 * s)))
        d.rectangle([x - 28 * s, y - 70 * s, x + 28 * s, y], fill=(120, 86, 56))
        for a in (-100, 100):
            d.rectangle([x + (a - 10) * s, y - 160 * s, x + (a + 10) * s, y - 120 * s], fill=(120, 86, 56))
        if p.get("phone"):
            sprite(d, x, y - 300 * s, "telephone", 10 * s)
    elif k == "statement":  # witness statement on paper: x, y = centre, w, h, char, name, lines
        w, h = p.get("w", 960), p.get("h", 236)
        d.rectangle([x - w / 2 + 8, y - h / 2 + 10, x + w / 2 + 10, y + h / 2 + 12], fill=(140, 98, 62))
        d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(252, 248, 236))
        key = json.dumps(p["char"], sort_keys=True) + str(h)
        if key not in _snaps:
            q = Image.new("RGB", (int(h) - 36, int(h) - 36), tuple(p.get("fill", [150, 206, 220])))
            character_at(ImageDraw.Draw(q), p["char"], q.width / 2, h * 1.52, 1.12 * h / 236)
            _snaps[key] = q
        d._image.paste(_snaps[key], (int(x - w / 2 + 18), int(y - h / 2 + 18)))
        a = x - w / 2 + h + 18
        d.text((a, y - h / 2 + 40), p["name"], font=font(36), fill=(200, 50, 60), anchor="lm")
        f = font(p.get("size", 58))
        for i, l in enumerate(p["lines"]):
            d.text((a, y - h / 2 + 104 + i * 72), l, font=f, fill=INK, anchor="lm")
        d.ellipse([x - 13, y - h / 2 - 14, x + 13, y - h / 2 + 12], fill=(214, 54, 54), outline=INK, width=3)
    elif k == "foldable":  # carpet, letter, cloth or fan paper that is folded: x, y = centre, w, h, look, way = quarter, thirds or fan, f = how far, or at and time = it folds now, bites, patch, crease, orbit
        f = p.get("f", 0)
        if "at" in p:
            f = min(1, max(0, (local - p["at"]) / p.get("time", 1.6)))
        if p.get("orbit"):
            x, y = x + p["orbit"] * math.cos(t * 2.4), y + p["orbit"] * .35 * math.sin(t * 2.4)
        elif p.get("float"):
            y += math.sin(t * 2.5) * 14
        foldable(d, x, y, p["w"], p["h"], p.get("look", "carpet"), p.get("way", "quarter"), f, p.get("bites", False), p.get("patch", False), p.get("crease", False))
    elif k == "bolt":  # lightning, y = centre, s, dash
        bolt(d, x, y, p.get("s", 1), p.get("dash", False))
    elif k == "bulb":  # burning light bulb, y = centre, s
        bulb(d, x, y, p.get("s", 1))
    elif k == "stormcloud":  # y = centre, s, talk, bolt = "dash" or true
        stormcloud(d, x, y, p.get("s", 1), t, p.get("talk", False), p.get("bolt"))
    elif k == "power":  # power plant with a burning bulb: kind = hamster, water or wind, x, y = hub, r, ground, bulb = [fx, y, s], spin (only wind, 0 = stands still), goat (runs in the hamster wheel)
        r, g = p.get("r", 125), p.get("ground", 1270)
        if p.get("bulb"):
            bulb(d, p["bulb"][0] * W, p["bulb"][1], p["bulb"][2], (x, y))
        if p["kind"] == "hamster":
            hamster_wheel(d, x, y, r, t, g, p.get("goat", False))
        elif p["kind"] == "water":
            water_wheel(d, x, y, r, t, g)
        else:
            windmill(d, x, y, r, t, g, p.get("spin", 0))
    elif k == "shaker":  # person who shakes something, y = foot, scale, char = person, item = maraca, cocktail or gift, at = times, len, talk
        q = shaking(p, local)
        sc = p.get("scale", 1.5)
        c = dict(p["char"], x=p.get("x", .5), y=p.get("y", FOOT) - abs(q) * 5 * sc, scale=sc, emote="shake", lift=q * 26 * sc, still=True, speak=p.get("talk", False))
        top, hx = c["y"] - 210 * sc, x + 48 * sc + 72 * sc
        held(d, hx + 10 * sc, top + 2 * sc + q * 26 * sc, sc * p.get("big", .9), p["item"])
        character(d, c, t)
    elif k == "tv":  # television with a live picture, y = centre, w, h, scene = {bg, props, chars}, top = first row that is shown, at and len = when the picture is shaken
        w, h = int(p.get("w", 700)), int(p.get("h", 460))
        q = shaking(p, local)
        full = world(p["scene"], t, 1.0, 1000)
        top = p.get("top", 620)
        full = full.rotate(q * 7, center=(W / 2, top + W * h / w / 2), resample=Image.BILINEAR, translate=(0, q * 46), fillcolor=(20, 16, 34))
        pic = full.crop((0, top, W, int(top + W * h / w))).resize((w, h), Image.LANCZOS)
        x0, y0 = int(x - w / 2), int(y - h / 2)
        if p.get("legs", True):
            for sx in (-1, 1):
                d.rectangle([x + sx * w * .32 - 14, y0 + h, x + sx * w * .32 + 14, y0 + h + 62], fill=(58, 44, 50))
        for sx in (-1, 1):
            if p.get("aerial"):
                d.line([x, y0 - 24, x + sx * 90, y0 - 24 - p["aerial"]], fill=(58, 44, 50), width=9)
        d.rectangle([x0 - 30, y0 - 30, x0 + w + 30, y0 + h + 34], fill=(96, 68, 60), outline=INK, width=7)
        d.rectangle([x0 - 9, y0 - 9, x0 + w + 9, y0 + h + 9], fill=INK)
        d._image.paste(pic, (x0, y0))
        f = font(34)
        d.rectangle([x0 + 12, y0 + 12, x0 + 142, y0 + 62], fill=(214, 40, 50))
        d.ellipse([x0 + 24, y0 + 28, x0 + 42, y0 + 46], fill=(255, 255, 255) if t % 1 < .6 else (240, 130, 130))
        d.text((x0 + 52, y0 + 38), "LIVE", font=f, fill=(255, 255, 255), anchor="lm")
    elif k == "town_gone":  # dashed outlines of a whole town and bare earth where it stood, y = ground
        for cx, w, h, roof in ((.17, 200, 210, 1), (.41, 170, 330, 1), (.62, 150, 560, 2), (.85, 220, 230, 1)):
            cx *= W
            d.polygon([(cx - w * .62, y), (cx + w * .62, y), (cx + w * .72, y + 44), (cx - w * .72, y + 44)], fill=(150, 112, 78))
            dashed(d, [(cx - w / 2, y), (cx - w / 2, y - h), (cx, y - h - 90 * roof), (cx + w / 2, y - h), (cx + w / 2, y), (cx - w / 2, y)])
            dashed(d, [(cx - 26, y), (cx - 26, y - 92), (cx + 26, y - 92), (cx + 26, y)], width=6, dash=16)
            if roof == 2:
                dashed(d, [(cx + 50 * math.cos(a * math.pi / 8), y - h + 70 + 50 * math.sin(a * math.pi / 8)) for a in range(17)], width=6, dash=14)
    elif k == "rooster":  # y = centre, px, talk, flip = looks left
        rooster(d, x, y, p.get("px", 16), t, p.get("talk", False), p.get("flip", False))
    elif k == "half_sun":  # rising sun, y = horizon, s = radius, dash = only the outline, light = radius of its light
        if p.get("light"):
            light(d, x, y, p["light"], k=.6)
        half_sun(d, x, y, p.get("s", 200), t, p.get("dash", False))
    elif k == "bowler":  # hat, y = brim, s
        hat(d, "bowler", x, y, 92 * p.get("s", 1.5), p.get("s", 1.5) / 1.5)
    elif k == "shuffle":  # identical people with bowler hats who swap places, char, slots, y = foot, scale, sun = person with the sunrise under the hat, lift, swaps, at, step
        shuffle(d, p, t, local)
    elif k == "sandwich":  # very old sandwich, y = bottom, s, dash = only the outline
        sandwich(d, x, y, p.get("s", 1), p.get("dash", False))
    elif k == "exhibit":  # stone block for an exhibit, y = ground, w, h, text
        exhibit(d, x, y, p.get("w", 420), p.get("h", 330), p.get("text"))
    elif k == "tape":  # security tape of a whole day, fills the picture
        tape(d, p, t, local)
    elif k == "dizzy":  # stars that circle around a head, y = centre, r
        r = p.get("r", 90)
        for i in range(5):
            a = t * 4 + i * math.pi * 2 / 5
            sprite(d, x + r * math.cos(a), y + r * .3 * math.sin(a), ["..Y..", ".YYY.", "YYYYY", ".YYY.", ".Y.Y."], 7)
    elif k == "constellation":  # seven stars, kind big_chair, y = centre, u = step, rot = degrees against the clock, spin = degrees a second, lines, dash, map = radius of a round star map behind it, to = {x, y, u, rot, at, time} flies there
        u, rot, q = p.get("u", 100), p.get("rot", 0) + p.get("spin", 0) * local, p.get("to")
        if q:
            f = min(1, max(0, (local - q.get("at", .4)) / q.get("time", 1)))
            f = f * f * (3 - 2 * f)
            x, y, u, rot = (a + (b - a) * f for a, b in ((x, q["x"] * W), (y, q["y"]), (u, q["u"]), (rot, q["rot"])))
        if p.get("map"):
            r = p["map"]
            d.ellipse([x - r, y - r, x + r, y + r], fill=(26, 34, 84), outline=(236, 184, 70), width=max(6, int(r * .06)))
            for i in range(24):
                a = math.radians(i * 15 - rot)
                d.line([x + r * .84 * math.cos(a), y + r * .84 * math.sin(a), x + r * .91 * math.cos(a), y + r * .91 * math.sin(a)], fill=(120, 134, 200), width=4)
        constellation(d, p.get("kind", "big_chair"), x, y, u, rot, t, p.get("lines", False), p.get("dash", False))
    elif k == "star_hotel":  # dark hotel with seven lit windows, y = ground, s
        star_hotel(d, x, y, p.get("s", 1), t)
    elif k == "gown":  # person in a huge gown with seven glowing diamonds, y = ground, s, char
        gown(d, x, y, p.get("s", 1), t, p["char"])
    elif k == "star_pizza":  # pizza with seven glowing olives, y = centre, r
        star_pizza(d, x, y, p.get("r", 150), t)
    elif k == "telescope":  # on three legs, looks up to the right, y = ground, s
        s = p.get("s", 1)
        for a in (-70, 0, 70):
            d.line([x, y - 190 * s, x + a * s, y], fill=(120, 78, 48), width=int(14 * s))
        for a, b, w, col in ((-90, 170, 46, (206, 150, 60)), (60, 180, 62, (236, 184, 70)), (-120, -84, 30, (60, 56, 80))):
            c, e = math.cos(.7), math.sin(.7)
            d.line([x + a * c * s, y - (200 + a * e) * s, x + b * c * s, y - (200 + b * e) * s], fill=col, width=int(w * s))
    else:
        raise SystemExit(f"unknown prop {k}")


_snaps = {}
_adrift = {}
_holes = {}


_cloth = {}


def cloth(w, h, look, bites, patch, crease, way):
    """flat sheet as an image, front and underside. bites = the four bites of one single bite through a carpet folded twice"""
    key = (w, h, look, bites, patch, crease, way)
    if key in _cloth:
        return _cloth[key]
    out = []
    for back in (False, True):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        q = ImageDraw.Draw(im)
        m = min(w, h) / 100
        if look == "carpet":
            c = [(186, 44, 62), (244, 190, 80), (40, 70, 130), (250, 232, 200)]
            if back:
                c = [tuple(int(v * .55 + 78) for v in e) for e in c]
            q.rectangle([0, 0, w, h], fill=c[3])
            q.rectangle([3 * m, 3 * m, w - 3 * m, h - 3 * m], fill=c[2])
            q.rectangle([10 * m, 10 * m, w - 10 * m, h - 10 * m], fill=c[1])
            q.rectangle([13 * m, 13 * m, w - 13 * m, h - 13 * m], fill=c[0])
            cx, cy = w / 2, h / 2
            for r, e in ((30, 1), (26, 2), (16, 3), (11, 0)):
                q.polygon([(cx - r * 1.5 * m, cy), (cx, cy - r * m), (cx + r * 1.5 * m, cy), (cx, cy + r * m)], fill=c[e])
            for sx in (-1, 1):
                for sy in (-1, 1):
                    a, b = cx + sx * (w / 2 - 34 * m), cy + sy * (h / 2 - 25 * m)
                    q.polygon([(a - 9 * m, b), (a, b - 7 * m), (a + 9 * m, b), (a, b + 7 * m)], fill=c[1])
        else:
            c = {"letter": (252, 248, 236), "cloth": (250, 250, 250), "fan": (240, 130, 160)}[look]
            q.rectangle([0, 0, w, h], fill=tuple(int(v * .84) for v in c) if back else c)
            if look == "letter" and not back:
                for i in range(9):
                    q.rectangle([w * .12, h * (.1 + i * .09), w * (.88 if i % 3 else .7), h * (.1 + i * .09) + 2.6 * m], fill=(120, 130, 170))
            elif look == "cloth":
                n = 8
                for i in range(n):
                    for j in range(round(n * h / w)):
                        if (i + j) % 2:
                            g = h / round(n * h / w)
                            q.rectangle([i * w / n, j * g, (i + 1) * w / n - 1, (j + 1) * g - 1], fill=(150, 190, 170) if back else (96, 170, 130))
        if crease:
            e = max(3, int(3 * m))
            ln = {"quarter": [(w / 2, 0, w / 2, h), (0, h / 2, w, h / 2)], "fan": [(w * i / 4, 0, w * i / 4, h) for i in (1, 2, 3)],
                  "thirds": [(0, h * i / 3, w, h * i / 3) for i in (1, 2)]}[way]
            for a, b, a2, b2 in ln:
                n = 8
                for i in range(n):
                    g0, g1 = (i + .15) / n, (i + .75) / n
                    q.line([a + (a2 - a) * g0, b + (b2 - b) * g0, a + (a2 - a) * g1, b + (b2 - b) * g1], fill=INK, width=e)
        if bites:
            r = h * .115
            for sx in (0, 1):
                for sy in (-1, 1):
                    a, b = sx * w, h / 2 + sy * h * .27
                    for dx, dy, k in ((0, 0, 1), (0, -.62, .72), (0, .62, .72), (.62, -.3, .58), (.62, .34, .58)):
                        g = a + (dx if sx == 0 else -dx) * r
                        z = b + sy * dy * r
                        col = tuple(int(v * .8) for v in (90, 170, 120)) + (255,) if patch else (0, 0, 0, 0)
                        q.ellipse([g - k * r, z - k * r, g + k * r, z + k * r], fill=col)
        out.append(im if not back else im.transpose(Image.FLIP_LEFT_RIGHT))
    _cloth[key] = out
    return out


def foldable(d, x, y, w, h, look, way, f, bites=False, patch=False, crease=False):
    """a sheet that is folded: quarter = in half and in half again, thirds = like a letter, fan = zigzag in four strips"""
    w, h = int(w) // 12 * 12, int(h) // 12 * 12
    front, back = cloth(w, h, look, bites, patch, crease, way)

    def put(im, a, b, ww, hh):
        ww, hh = int(ww), int(hh)
        if ww > 1 and hh > 1:
            im = im.resize((ww, hh), Image.BILINEAR)
            rgb = Image.new("RGB", im.size, INK)
            ed = im.getchannel("A").point(lambda v: 255 if v > 127 else 0)
            inner = ed.filter(ImageFilter.MinFilter(7)) if min(ww, hh) > 14 else ed
            e2 = Image.new("L", im.size, 0)
            e2.paste(inner.crop((3, 3, ww - 3, hh - 3)), (3, 3)) if min(ww, hh) > 14 else None
            rgb.paste(im.convert("RGB"), (0, 0), e2)
            d._image.paste(rgb, (int(a), int(b)), ed)

    back0 = back.transpose(Image.FLIP_LEFT_RIGHT)  # underside, seen through the sheet from above
    if f <= 0:
        return put(front, x - w / 2, y - h / 2, w, h)
    if way == "quarter":
        f1, f2 = min(1, f * 2), max(0, f * 2 - 1)
        a, b = x - w / 2 + w / 4 * f1, y - h / 2 + h / 4 * f2
        c1, c2 = math.cos(math.pi * f1), math.cos(math.pi * f2)
        half = Image.new("RGBA", (w // 2, h), (0, 0, 0, 0))
        if f1 < 1:
            put(front.crop((0, 0, w // 2, h)), a, b, w / 2, h)
            if c1 > 0:
                put(front.crop((w // 2, 0, w, h)), a + w / 2, b, w / 2 * c1, h)
            else:
                put(back0.crop((w // 2, 0, w, h)).transpose(Image.FLIP_LEFT_RIGHT), a + w / 2 + w / 2 * c1, b, -w / 2 * c1, h)
            return
        half = back0.crop((w // 2, 0, w, h)).transpose(Image.FLIP_LEFT_RIGHT)
        under = back0.crop((0, h // 2, w // 2, h)).transpose(Image.FLIP_TOP_BOTTOM)
        put(half.crop((0, 0, w // 2, h // 2)), a, b, w / 2, h / 2)
        if c2 > 0:
            put(half.crop((0, h // 2, w // 2, h)), a, b + h / 2, w / 2, h / 2 * c2)
        else:
            put(under, a, b + h / 2 + h / 2 * c2, w / 2, -h / 2 * c2)
    elif way == "thirds":
        f1, f2 = min(1, f * 2), max(0, f * 2 - 1)
        c1, c2 = math.cos(math.pi * f1), math.cos(math.pi * f2)
        u = h // 3
        b = y - h / 2
        put(front.crop((0, u, w, 2 * u)), x - w / 2, b + u, w, u)
        if c1 > 0:
            put(front.crop((0, 2 * u, w, h)), x - w / 2, b + 2 * u, w, u * c1)
        else:
            put(back0.crop((0, 2 * u, w, h)).transpose(Image.FLIP_TOP_BOTTOM), x - w / 2, b + 2 * u + u * c1, w, -u * c1)
        if c2 > 0:
            put(front.crop((0, 0, w, u)), x - w / 2, b + u - u * c2, w, u * c2)
        else:
            put(back0.crop((0, 0, w, u)).transpose(Image.FLIP_TOP_BOTTOM), x - w / 2, b + u, w, -u * c2)
    else:
        g = f * 1.22
        cw, dy = w / 4 * math.cos(g), h * .1 * math.sin(g)
        base = front.getpixel((w // 2, h // 2))[:3]
        for i in range(4):
            a, b0, b1 = x + (i - 2) * cw, y - h / 2 + dy * (i % 2), y - h / 2 + dy * ((i + 1) % 2)
            pts = [(a, b0), (a + cw, b1), (a + cw, b1 + h), (a, b0 + h)]
            col = tuple(int(v * (1 if i % 2 else 1 - .3 * math.sin(g))) for v in base)
            d.polygon(pts, fill=col, outline=INK, width=4)
            for q in (.12, .84):
                d.polygon([(a + 3, b0 + h * q), (a + cw - 3, b1 + h * q), (a + cw - 3, b1 + h * (q + .05)), (a + 3, b0 + h * (q + .05))], fill=(255, 232, 238))


def wall_hole(d, x, y, char, s, rubble=True):
    """a person ran through the wall: hole with exactly the outline of char, x = centre, y = foot, s = scale"""
    key = (x, y, s, json.dumps(char, sort_keys=True))
    if key not in _holes:
        key_col = (255, 0, 255)
        lay = Image.new("RGB", (W, H), key_col)
        character_at(ImageDraw.Draw(lay), char, x, y, s)
        m = Image.fromarray((np.any(np.array(lay) != key_col, axis=2) * 255).astype(np.uint8))
        _holes[key] = (m, m.filter(ImageFilter.MaxFilter(2 * int(5 * s) + 1)))
    m, edge = _holes[key]
    d._image.paste((236, 226, 214), (0, 0), edge)  # broken plaster
    out = R.base_image("day", 3).copy()
    od = ImageDraw.Draw(out)
    od.rectangle([0, y - 150 * s, W, H], fill=(98, 168, 92))
    od.rectangle([0, y - 150 * s, W, y - 150 * s + 14], fill=(126, 196, 110))
    od.rectangle([0, 0, W, y - 150 * s - 1], fill=(150, 214, 250))
    d._image.paste(out, (0, 0), m)
    if rubble:
        rnd = random.Random(4)
        for _ in range(11):
            a, q = x + rnd.randint(-150, 150) * s, rnd.randint(12, 26) * s
            b = y + rnd.randint(0, 26) * s
            d.rectangle([a, b - q * .6, a + q, b], fill=rnd.choice(((236, 226, 214), (206, 196, 190), (74, 92, 150))), outline=INK, width=2)


def character_at(sd, c, px, foot, scale):
    """draw a character on another canvas at pixel px, foot"""
    c = dict(c)
    c.update({"x": px / W, "y": foot, "scale": scale, "still": True})
    character(sd, c, 0)


# ---------------------------------------------------------------- frame
def ease(a):
    a = min(1, max(0, a))
    return 1 - (1 - a) ** 3


def world(spec, t, local, dur):
    img = background(spec.get("bg", "night"), spec.get("seed", 3)).copy()
    d = ImageDraw.Draw(img)
    d._image = img
    if spec.get("rain"):
        wet_ground(d, spec)
    for p in spec.get("props", []):
        if not p.get("front"):
            prop(d, p, t, local, dur)
    for c in spec.get("chars", []):
        character(d, c, t)
    if spec.get("rain"):
        rain(d, spec, t)
    for p in spec.get("props", []):
        if p.get("front"):
            prop(d, p, t, local, dur)
    if spec.get("no_yellow"):
        drain(img, spec, local)
        for p in spec.get("props", []):
            if p.get("keep"):  # not touched, keeps its real colours
                prop(d, p, t, local, dur)
    if spec.get("snowfall"):
        rnd = random.Random(9)
        for i in range(46):
            sx, sp, sz = rnd.randint(0, W), rnd.randint(90, 200), rnd.choice((6, 8, 10))
            yy = (rnd.randint(0, 1300) + t * sp) % 1300
            d.rectangle([sx, yy, sx + sz, yy + sz], fill=(255, 255, 255))
    for c in ([spec["circle"]] if isinstance(spec.get("circle"), dict) else spec.get("circle", [])):
        a = ease((local - c.get("at", .25)) / .3)
        if a > 0:
            r = c.get("r", 110) * (1.6 - .6 * a)
            cx, cy = c["x"] * W, c["y"]
            for col, w in (((255, 255, 255), 22), ((230, 40, 50), 13)):
                d.ellipse([cx - r - (w - 13) / 2, cy - r - (w - 13) / 2, cx + r + (w - 13) / 2, cy + r + (w - 13) / 2], outline=col, width=w)
    # camera
    z, fx, fy = 1 + .035 * local / max(dur, .1) + .05 * max(0, 1 - local * FPS / 6), W / 2, H / 2
    if spec.get("zoom"):
        q = spec["zoom"]
        a = ease((local - q.get("at", 0)) / q.get("time", .45))
        z = 1 + (q.get("z", 2) - 1) * a + .03 * local / max(dur, .1)
        fx, fy = W / 2 + (q["x"] * W - W / 2) * a, H / 2 + (q["y"] + q.get("shift", 150) / q.get("z", 2) - H / 2) * a
    if spec.get("shake"):
        fx += math.sin(t * 70) * 9 * max(0, 1 - local / .5)
    if z > 1.0001:
        cw, ch = W / z, H / z
        x0, y0 = min(max(fx - cw / 2, 0), W - cw), min(max(fy - ch / 2, 0), H - ch)
        img = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    return img


def overlay(img, spec, t, local, dur, vdur, case_no, last=False):
    d = ImageDraw.Draw(img)
    f1, f2 = font(44), font(38)
    hi = highlight(spec, local)
    head = "WEIRD TOWN CRIMES"
    d.text((W / 2, 222), head, font=f1, fill=(255, 236, 160) if hi == YELLOW else (255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(20, 12, 40))
    lab = f"CASE #{case_no}"
    tw = d.textlength(lab, font=f2)
    d.rectangle([W / 2 - tw / 2 - 22, 258, W / 2 + tw / 2 + 22, 314], fill=(214, 54, 54))
    d.text((W / 2, 286), lab, font=f2, fill=(255, 255, 255), anchor="mm")
    n = spec.get("countdown")
    if n and local >= vdur:
        k = local - vdur
        left = n - int(k)
        if left >= 1:
            frac = k - int(k)
            cy = spec.get("cd_y", 450)
            r = 96
            cx = spec.get("cd_x", .5) * W
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 12, 40))
            d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (1 - frac), fill=hi, width=16)
            d.text((cx, cy), str(left), font=font(int(120 + 30 * max(0, 1 - frac * 6))), fill=(255, 255, 255), anchor="mm")
    if spec.get("stamp") and local > spec.get("stamp_at", .3):
        a = ease((local - spec.get("stamp_at", .3)) / .16)
        f = font(int(spec.get("stamp_size", 150) * (1.7 - .7 * a)))
        tw = d.textlength(spec["stamp"], font=f)
        lay = Image.new("RGBA", (int(tw + 120), 260), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([8, 20, tw + 112, 240], radius=22, fill=(255, 255, 255, 235), outline=(214, 40, 50, 255), width=16)
        ld.text(((tw + 120) / 2, 130), spec["stamp"], font=f, fill=(214, 40, 50, 255), anchor="mm")
        lay = lay.rotate(9, expand=True, resample=Image.BICUBIC)
        img.paste(lay, (int(W / 2 - lay.width / 2), int(spec.get("stamp_y", 520) - lay.height / 2)), lay)
    if last:
        lab = f"FOLLOW FOR CASE #{case_no + 1}"
        f = font(46)
        tw = d.textlength(lab, font=f)
        d.rectangle([W / 2 - tw / 2 - 26, 334, W / 2 + tw / 2 + 26, 410], fill=YELLOW, outline=(20, 12, 40), width=6)
        d.text((W / 2, 372), lab, font=f, fill=INK, anchor="mm")
    if spec.get("card"):
        lines = spec["card"]
        for i, l in enumerate(lines):
            f = font(104 if i == 0 else 66)
            while d.textlength(l, font=f) > 940:
                f = font(f.size - 4)
            d.text((W / 2, 470 + i * 118), l, font=f, fill=(255, 236, 160) if i == 0 else (255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(20, 12, 40))


def caption(img, text, local, vdur, speaker=None, hi=YELLOW):
    d = ImageDraw.Draw(img)
    f = font(74)
    words = text.split()
    wt = [len(w) + 2 + (4 if w[-1] in ".!?," else 0) for w in words]
    acc, cum = 0, []
    for w in wt:
        cum.append(acc / sum(wt) * vdur)
        acc += w
    active = max([i for i, c in enumerate(cum) if c <= local + .02] or [0])
    if local > vdur + .15:
        active = -1
    lines = R.wrap(words, f, 880, d)
    y = 1455 - len(lines) * 47
    if speaker:
        sf = font(38)
        tw = d.textlength(speaker, font=sf)
        d.rectangle([W / 2 - tw / 2 - 18, y - 62, W / 2 + tw / 2 + 18, y - 8], fill=hi)
        d.text((W / 2, y - 35), speaker, font=sf, fill=INK, anchor="mm")
    i = 0
    for ln in lines:
        x = (W - d.textlength(" ".join(ln), font=f)) / 2
        for w in ln:
            d.text((x, y), w, font=f, fill=hi if i == active else (255, 255, 255), stroke_width=9, stroke_fill=(20, 12, 40))
            x += d.textlength(w + " ", font=f)
            i += 1
        y += 94


def frame(case, i, t, local, dur, vdur):
    s = case["scenes"][i]
    img = world(s, t, local, dur)
    overlay(img, s, t, local, dur, vdur, case["case"], i == len(case["scenes"]) - 1)
    if s.get("text") and not s.get("no_caption"):
        caption(img, s["text"], local, vdur, s.get("speaker"), highlight(s, local))
    return img


# ---------------------------------------------------------------- audio
def pluck(f0, sr, n, amp):
    tt = np.arange(n) / sr
    return (amp * np.exp(-tt * 9) * (np.sin(2 * np.pi * f0 * tt) + .45 * np.sin(4 * np.pi * f0 * tt) + .2 * np.sin(6 * np.pi * f0 * tt))).astype(np.float32)


def build_audio(case, voices, sr, starts, vdurs, total):
    n = int(total * sr) + sr
    mix = np.zeros(n, dtype=np.float32)

    def add(sig, at):
        a = int(at * sr)
        if a < n:
            mix[a:a + len(sig)] += sig[:n - a]
    for v, st in zip(voices, starts):
        if len(v):
            add(v / (np.max(np.abs(v)) + 1e-6) * .82, st)
    # sneaky pizzicato line in A minor, 132 bpm, eighth notes
    beat = 60 / 132 / 2
    bars = [[110, 0, 164.8, 0, 130.8, 0, 164.8, 155.6], [110, 0, 164.8, 0, 130.8, 123.5, 116.5, 0],
            [146.8, 0, 220, 0, 174.6, 0, 220, 207.7], [164.8, 0, 207.7, 0, 246.9, 0, 207.7, 0]]
    quiet = []
    for i, s in enumerate(case["scenes"]):
        if s.get("countdown") or s.get("bg") == "dark":
            quiet.append((starts[i] + (vdurs[i] if s.get("countdown") else 0), starts[i + 1] if i + 1 < len(starts) else total))
    k = 0
    while k * beat < total:
        at = k * beat
        note = bars[(k // 8) % 4][k % 8]
        if note and not any(a <= at < b for a, b in quiet):
            add(pluck(note, sr, int(.42 * sr), .085), at)
            if k % 4 == 2:
                add(pluck(note * 4, sr, int(.2 * sr), .022), at)
        k += 1
    for i, s in enumerate(case["scenes"]):
        st = starts[i]
        if i:
            m = int(.06 * sr)
            tt = np.arange(m) / sr
            add((np.sin(2 * np.pi * (480 + 3600 * tt) * tt) * np.exp(-tt * 48) * .09).astype(np.float32), st)
        for j in range(s.get("countdown", 0)):
            add(pluck(880, sr, int(.12 * sr), .2), st + vdurs[i] + j)
            add(pluck(660, sr, int(.1 * sr), .1), st + vdurs[i] + j + .5)
        for j, at in enumerate(s.get("thud", [])):  # something heavy falls over
            m = int(.22 * sr)
            tt = np.arange(m) / sr
            noise = np.random.RandomState(j).randn(m) * np.exp(-tt * 70) * .1
            add((np.sin(2 * np.pi * (82 + 5 * (j % 3)) * tt) * np.exp(-tt * 18) * .32 + noise).astype(np.float32), st + at)
        for j, at in enumerate(s.get("rattle", [])):  # something is shaken for half a second
            m = int(.55 * sr)
            tt = np.arange(m) / sr
            noise = np.diff(np.random.RandomState(j).randn(m + 1)) * np.exp(-((tt * 12) % 1) * 5) * np.minimum(1, (m - np.arange(m)) / (.05 * sr))
            add((noise * .06).astype(np.float32), st + at)
        for j, at in enumerate(s.get("whoosh", [])):  # somebody rushes past
            m = int(.3 * sr)
            tt = np.arange(m) / sr
            noise = np.convolve(np.random.RandomState(j).randn(m), np.ones(9) / 9, "same") * np.sin(np.pi * tt / .3) ** 2
            add((noise * .2).astype(np.float32), st + at)
        if s.get("ring") is not None:  # old telephone, rings twice from this second on
            m = int(.42 * sr)
            tt = np.arange(m) / sr
            bell = (np.sin(2 * np.pi * 1180 * tt) + np.sin(2 * np.pi * 1490 * tt)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 22 * tt))) * np.minimum(1, (m - np.arange(m)) / (.08 * sr))
            for a in (0, .55):
                add((bell * .055).astype(np.float32), st + s["ring"] + a)
        if s.get("circle"):
            for h, a in ((1046.5, 0), (1568, .09)):
                add(pluck(h, sr, int(.5 * sr), .13), st + .25 + a)
        if s.get("stamp"):
            m = int(.25 * sr)
            tt = np.arange(m) / sr
            noise = np.random.RandomState(1).randn(m) * np.exp(-tt * 60) * .16
            add((np.sin(2 * np.pi * 75 * tt) * np.exp(-tt * 16) * .5 + noise).astype(np.float32), st + s.get("stamp_at", .3) + .1)
    return np.clip(mix, -.97, .97)


def validate(case):
    for k in ("case", "slug", "title", "description", "scenes"):
        if k not in case:
            raise SystemExit(f"missing {k}")
    if len(case["title"]) > 90:
        raise SystemExit("title longer than 90 characters")


def main():
    case = json.load(open(sys.argv[1]))
    validate(case)
    sc = case["scenes"]
    if sys.argv[2] == "--stills":
        out = sys.argv[3]
        os.makedirs(out, exist_ok=True)
        for i, s in enumerate(sc):
            dur = 3.0
            v = 1.0 if s.get("countdown") else 2.0
            frame(case, i, 10 + i, 2.2, dur, v).save(os.path.join(out, f"{i:02d}.png"))
        return
    out_path = sys.argv[2]
    from kokoro_onnx import Kokoro
    k = Kokoro(R.MODEL, R.VOICES)
    sr, voices = 24000, []
    for s in sc:
        if s.get("text"):
            v, sr = k.create(s.get("say", s["text"]), voice=s.get("voice", "am_adam"), speed=s.get("speed", 1.1), lang="en-us")
            v = v.astype(np.float32)
            on = np.flatnonzero(np.abs(v) > .01)
            v = v[max(0, on[0] - 240):on[-1] + 1200] if len(on) else v
        else:
            v = np.zeros(0, dtype=np.float32)
        voices.append(v)
    starts, durs, vdurs, t = [], [], [], 0.0
    for i, (s, v) in enumerate(zip(sc, voices)):
        vd = len(v) / sr
        dur = vd + s.get("countdown", 0) + s.get("hold", .22) + (.35 if i == len(sc) - 1 else 0)
        starts.append(t)
        vdurs.append(vd)
        durs.append(dur)
        t += dur
    total = t
    mix = build_audio(case, voices, sr, starts, vdurs, total)
    wav = out_path + ".wav"
    with wave.open(wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((mix[:int(total * sr)] * 32767).astype(np.int16).tobytes())
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-ar", "44100", "-movflags", "+faststart", "-shortest", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    si = 0
    for fi in range(int(total * FPS)):
        t = fi / FPS
        while si + 1 < len(starts) and t >= starts[si + 1]:
            si += 1
        proc.stdin.write(frame(case, si, t, t - starts[si], durs[si], vdurs[si]).tobytes())
    proc.stdin.close()
    rc = proc.wait()
    os.remove(wav)
    if rc:
        raise SystemExit("ffmpeg failed")
    print(f"done {out_path} {total:.1f}s")
    print("scene starts:", " ".join(f"{s:.1f}" for s in starts))


if __name__ == "__main__":
    main()
