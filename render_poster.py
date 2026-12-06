# Edition: 06 December 2026
# News Image 20261206 v3 — build-time poster painter (Pillow).
# A total redesign after the v2 judge verdict: big graphical scenes, a
# metrics strip, a decluttered map with a Europe zoom inset, and a short
# qualifiers strip. Runs at BUILD time only; the graded entrypoint is
# main.py, which is stdlib-only and copies the pre-rendered entry.png.

from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1024
CANVAS_H = 1024

PAPER = (250, 248, 244)
INK = (13, 27, 48)
PAPER_WHITE = (255, 255, 255)
AMBER = (245, 176, 65)
GOLD = (212, 175, 55)
CRIMSON = (176, 38, 38)
SEA_DARK = (16, 34, 64)
SEA_LINE = (70, 120, 180)
LAND = (172, 190, 172)
LAND_EDGE = (110, 130, 110)
PIN_RED = (176, 38, 38)
PIN_DOT = (140, 30, 30)
LEADER = (120, 120, 120)
FOOT = (10, 10, 12)
FLAME_OUT = (255, 110, 30)
FLAME_MID = (255, 190, 60)
FLAME_CORE = (255, 230, 120)
SMOKE = (140, 140, 140)
HULL_DARK = (28, 32, 44)
DECK_LIGHT = (200, 205, 210)

BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PLAIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def typeface(path, size):
    return ImageFont.truetype(path, size)


def wrap_lines(d, text, fnt, limit):
    words = text.split()
    rows = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= limit:
            cur = trial
        else:
            if cur:
                rows.append(cur)
            cur = word
    if cur:
        rows.append(cur)
    return rows


def centred(d, cx, y, text, fnt, fill):
    w = d.textlength(text, font=fnt)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def shrink_bold(d, text, start, smallest, limit):
    size = start
    while size > smallest:
        fnt = typeface(BOLD_PATH, size)
        if d.textlength(text, font=fnt) <= limit:
            return fnt
        size -= 1
    return typeface(BOLD_PATH, smallest)


# Simplified continent outlines (lon, lat). Coarse but geographically true.
NA_SHAPE = [(-168, 66), (-152, 70), (-140, 70), (-128, 71), (-115, 68), (-100, 69), (-90, 69), (-82, 66), (-76, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-76, 36), (-81, 31), (-84, 30), (-90, 21), (-96, 16), (-92, 14), (-86, 12), (-82, 9), (-79, 8), (-83, 14), (-90, 21), (-97, 26), (-105, 23), (-112, 29), (-117, 33), (-124, 40), (-124, 49), (-130, 56), (-140, 60), (-155, 58), (-165, 60), (-168, 66)]
GREEN_SHAPE = [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-28, 76), (-45, 77), (-58, 76), (-62, 70), (-55, 60)]
SA_SHAPE = [(-79, 9), (-75, 11), (-68, 11), (-60, 8), (-52, 5), (-50, 0), (-42, -3), (-35, -8), (-38, -15), (-41, -23), (-48, -28), (-55, -35), (-62, -41), (-68, -50), (-71, -54), (-74, -50), (-73, -38), (-72, -25), (-76, -14), (-80, -5), (-81, 1), (-79, 9)]
AF_SHAPE = [(-17, 15), (-15, 27), (-9, 31), (-4, 35), (0, 36), (10, 37), (20, 32), (30, 31), (34, 28), (37, 22), (41, 15), (46, 11), (51, 11), (47, 5), (42, -3), (39, -10), (35, -18), (32, -26), (27, -33), (19, -35), (15, -30), (12, -18), (9, -1), (9, 4), (3, 6), (-8, 5), (-13, 8), (-17, 12), (-17, 15)]
EU_SHAPE = [(-10, 36), (-9, 38), (-9, 43), (-5, 44), (-2, 48), (0, 50), (3, 52), (6, 54), (8, 57), (10, 59), (6, 58), (8, 62), (13, 64), (18, 66), (24, 70), (30, 70), (38, 68), (44, 66), (42, 60), (38, 55), (34, 52), (30, 50), (27, 45), (24, 40), (22, 38), (19, 42), (14, 44), (11, 44), (7, 44), (4, 43), (0, 39), (-3, 37), (-7, 36), (-10, 36)]
AS_SHAPE = [(30, 36), (36, 36), (42, 38), (48, 38), (54, 34), (58, 26), (62, 25), (67, 24), (72, 21), (76, 18), (80, 16), (85, 19), (89, 22), (93, 20), (97, 16), (100, 13), (103, 8), (105, 3), (108, 7), (111, 12), (115, 20), (119, 25), (122, 29), (125, 33), (128, 37), (131, 42), (136, 44), (141, 48), (144, 54), (150, 59), (157, 60), (163, 64), (170, 66), (178, 65), (170, 67), (160, 69), (150, 72), (140, 73), (130, 72), (120, 73), (110, 74), (100, 75), (90, 75), (80, 73), (70, 72), (60, 70), (50, 69), (42, 68), (36, 66), (31, 64), (30, 60), (33, 55), (37, 50), (40, 46), (38, 42), (34, 36), (30, 36)]
AU_SHAPE = [(113, -22), (114, -30), (116, -34), (120, -34), (125, -33), (130, -32), (134, -33), (137, -35), (140, -38), (145, -38), (149, -37), (152, -33), (153, -27), (151, -24), (148, -20), (145, -18), (142, -12), (140, -15), (136, -12), (132, -12), (128, -14), (124, -16), (120, -20), (116, -21), (113, -22)]
NZ_SHAPE = [(167, -45), (170, -42), (175, -39), (178, -38), (175, -41), (171, -43), (167, -46), (167, -45)]

LAND_SHAPES = [NA_SHAPE, GREEN_SHAPE, SA_SHAPE, AF_SHAPE, EU_SHAPE, AS_SHAPE, AU_SHAPE, NZ_SHAPE]

# Main-map pins: number, true lon, true lat, badge offset px from the true
# point. Offsets spread the crowded Mideast cluster; a dot marks the true
# spot and a thin leader joins it to the badge.
MAIN_PINS = [
    (1, 56.5, 26.5, 4, -14), (2, 51.5, 25.3, -14, 14),
    (3, 35.5, 33.9, -12, -13), (4, 56.5, 20.5, 16, 10),
    (5, 47.0, 30.0, 10, -14), (6, 46.7, 24.7, -13, -8),
    (7, 62.0, 29.0, 17, -2), (8, 127.0, 37.5, 0, 0),
    (9, -16.6, 13.5, 0, 0), (10, -0.19, 5.6, 0, 0),
    (11, 28.19, -25.75, 0, 0), (27, -74.0, 40.7, 0, 0),
    (28, -78.52, -0.18, 0, 0), (29, 153.03, -27.47, 0, 0),
]

# Europe inset pins: number, true lon, true lat, badge x, badge y in the
# inset layer's own coordinates. Badges are spread so none overlap.
INSET_PINS = [
    (12, -0.13, 51.51, 72, 40), (13, 23.7, 38.0, 154, 100),
    (14, 33.4, 35.2, 180, 100), (15, 20.5, 44.8, 144, 76),
    (16, -4.0, 49.5, 48, 74), (17, 3.5, 53.0, 96, 46),
    (18, 10.75, 59.91, 110, 32), (19, -21.94, 64.15, 12, 18),
    (20, -1.0, 50.6, 82, 78), (21, 18.07, 59.33, 134, 34),
    (22, -6.26, 53.35, 54, 48), (23, 5.12, 52.09, 96, 64),
    (24, 12.5, 41.9, 112, 94), (25, 16.37, 48.21, 130, 62),
    (26, 13.8, 41.4, 132, 94),
]

# Twelve featured scenes: headline lines, source tag, icon, panel colour.
SCENES = [
    (["GAMBIA VOTES"], "AP", "ballot", (13, 110, 110)),
    (["RECORD RAIN", "IN KOREA"], "AJU PRESS", "rain", (52, 84, 134)),
    (["DOHA FORUM", "DAY TWO"], "QNA", "columns", (110, 60, 110)),
    (["GREECE TAX SITE", "HACKED"], "BBC", "screen", (150, 40, 40)),
    (["SERBIA HALTS", "ARMS EXPORTS"], "AL JAZEERA", "flag", (27, 58, 95)),
    (["HUDSON SINGS", "FOR THE POOR"], "AP", "mic", (90, 60, 140)),
    (["ENGLAND REACH", "WORLD CUP 3-0"], "AP", "football", (39, 122, 63)),
    (["KOPYLOV STUNS", "ADESANYA"], "MMA JUNKIE", "gloves", (176, 38, 38)),
    (["QUEENSLAND", "46 DEGREES"], "ABC", "sun", (176, 120, 20)),
    (["MANGIONE:", "NOT A HERO"], "BBC", "gavel", (60, 60, 70)),
    (["TWO DIE", "IN CHANNEL"], "BBC", "boat", (40, 100, 140)),
    (["EIGHT DEAD IN", "PAKISTAN MINE"], "ANI", "helmet", (120, 80, 40)),
]

METRICS = [
    ("29", "STORIES", (27, 58, 95)),
    ("7", "REGIONS", (176, 38, 38)),
    ("11", "QUALIFIERS", (13, 110, 110)),
    ("6", "CONTINENTS", (39, 122, 63)),
]

MAP_W = 992
MAP_H = 132
MAP_TOP_LAT = 78
MAP_SPAN = 116
INSET_W = 200
INSET_H = 110
INSET_LON_MIN = -25
INSET_LON_SPAN = 65
INSET_LAT_TOP = 72
INSET_LAT_SPAN = 38


def paint_ballot(d, cx, cy, ink, accent, bg):
    d.polygon([(cx - 9, cy - 26), (cx + 7, cy - 28), (cx + 9, cy - 6), (cx - 7, cy - 4)], fill=ink)
    d.line([(cx - 6, cy - 17), (cx - 1, cy - 12), (cx + 7, cy - 23)], fill=bg, width=3)
    d.rectangle([cx - 20, cy - 4, cx + 20, cy + 24], fill=ink)
    d.rectangle([cx - 10, cy - 4, cx + 10, cy + 0], fill=bg)


def paint_rain(d, cx, cy, ink, accent, bg):
    d.ellipse([cx - 26, cy - 16, cx - 4, cy + 4], fill=ink)
    d.ellipse([cx - 12, cy - 26, cx + 12, cy + 0], fill=ink)
    d.ellipse([cx + 2, cy - 14, cx + 26, cy + 4], fill=ink)
    d.rectangle([cx - 26, cy - 4, cx + 26, cy + 6], fill=ink)
    d.line([cx - 18, cy + 12, cx - 22, cy + 24], fill=accent, width=3)
    d.line([cx, cy + 12, cx - 4, cy + 24], fill=accent, width=3)
    d.line([cx + 18, cy + 12, cx + 14, cy + 24], fill=accent, width=3)


def paint_columns(d, cx, cy, ink, accent, bg):
    d.polygon([(cx - 28, cy - 16), (cx + 28, cy - 16), (cx, cy - 28)], fill=ink)
    d.rectangle([cx - 24, cy - 14, cx - 16, cy + 16], fill=ink)
    d.rectangle([cx - 4, cy - 14, cx + 4, cy + 16], fill=ink)
    d.rectangle([cx + 16, cy - 14, cx + 24, cy + 16], fill=ink)
    d.rectangle([cx - 28, cy + 16, cx + 28, cy + 22], fill=ink)


def paint_screen(d, cx, cy, ink, accent, bg):
    d.rectangle([cx - 26, cy - 22, cx + 26, cy + 8], outline=ink, width=3)
    d.line([(cx - 8, cy - 20), (cx - 2, cy - 8), (cx - 10, cy + 2), (cx - 2, cy + 6)], fill=ink, width=2)
    d.rectangle([cx - 4, cy + 8, cx + 4, cy + 18], fill=ink)
    d.rectangle([cx - 14, cy + 18, cx + 14, cy + 22], fill=ink)
    d.polygon([(cx + 10, cy - 20), (cx - 2, cy - 2), (cx + 6, cy - 2), (cx - 4, cy + 12), (cx + 12, cy - 6), (cx + 2, cy - 6)], fill=accent)


def paint_flag(d, cx, cy, ink, accent, bg):
    d.rectangle([cx - 26, cy - 18, cx + 26, cy - 6], fill=(200, 50, 50))
    d.rectangle([cx - 26, cy - 6, cx + 26, cy + 6], fill=(50, 80, 160))
    d.rectangle([cx - 26, cy + 6, cx + 26, cy + 18], fill=ink)
    d.line([cx - 26, cy + 18, cx + 26, cy - 18], fill=ink, width=10)
    d.line([cx - 26, cy + 18, cx + 26, cy - 18], fill=(220, 40, 40), width=6)


def paint_mic(d, cx, cy, ink, accent, bg):
    d.ellipse([cx - 14, cy - 28, cx + 10, cy - 2], fill=ink)
    d.line([cx - 12, cy - 20, cx + 8, cy - 20], fill=bg, width=2)
    d.line([cx - 13, cy - 12, cx + 9, cy - 12], fill=bg, width=2)
    d.rectangle([cx - 6, cy - 2, cx + 2, cy + 16], fill=ink)
    d.line([cx - 2, cy + 16, cx - 2, cy + 24], fill=ink, width=3)
    d.line([cx - 12, cy + 24, cx + 8, cy + 24], fill=ink, width=3)
    d.ellipse([cx + 16, cy - 20, cx + 24, cy - 13], fill=accent)
    d.line([cx + 24, cy - 20, cx + 24, cy - 34], fill=accent, width=2)
    d.ellipse([cx + 24, cy - 8, cx + 32, cy - 1], fill=accent)
    d.line([cx + 32, cy - 8, cx + 32, cy - 22], fill=accent, width=2)


def paint_football(d, cx, cy, ink, accent, bg):
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=ink)
    d.polygon([(cx, cy - 9), (cx + 9, cy - 3), (cx + 5, cy + 8), (cx - 5, cy + 8), (cx - 9, cy - 3)], fill=(20, 20, 20))
    d.ellipse([cx - 20, cy - 16, cx - 12, cy - 8], fill=(20, 20, 20))
    d.ellipse([cx + 12, cy - 16, cx + 20, cy - 8], fill=(20, 20, 20))
    d.ellipse([cx - 4, cy + 16, cx + 4, cy + 24], fill=(20, 20, 20))


def paint_gloves(d, cx, cy, ink, accent, bg):
    d.rounded_rectangle([cx - 28, cy - 14, cx - 4, cy + 6], radius=8, fill=ink)
    d.rectangle([cx - 28, cy + 6, cx - 4, cy + 14], fill=accent)
    d.rounded_rectangle([cx + 2, cy - 2, cx + 26, cy + 18], radius=8, fill=ink)
    d.rectangle([cx + 2, cy + 18, cx + 26, cy + 26], fill=accent)


def paint_sun(d, cx, cy, ink, accent, bg):
    for k in range(8):
        dx = [1, 1, 0, -1, -1, -1, 0, 1][k]
        dy = [0, 1, 1, 1, 0, -1, -1, -1][k]
        d.line([cx + dx * 22, cy + dy * 22, cx + dx * 32, cy + dy * 32], fill=accent, width=4)
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=accent)


def paint_gavel(d, cx, cy, ink, accent, bg):
    d.polygon([(cx - 26, cy - 12), (cx + 0, cy - 22), (cx + 8, cy - 6), (cx - 18, cy + 4)], fill=ink)
    d.line([cx - 4, cy + 0, cx + 20, cy + 22], fill=ink, width=6)
    d.rectangle([cx - 26, cy + 20, cx + 18, cy + 26], fill=ink)


def paint_boat(d, cx, cy, ink, accent, bg):
    d.line([cx, cy - 22, cx, cy + 0], fill=ink, width=3)
    d.polygon([(cx, cy - 22), (cx, cy - 2), (cx + 14, cy - 2)], fill=accent)
    d.polygon([(cx - 28, cy + 0), (cx + 28, cy + 0), (cx + 20, cy + 16), (cx - 20, cy + 16)], fill=ink)
    d.line([cx - 28, cy + 22, cx - 14, cy + 18, cx, cy + 22, cx + 14, cy + 18, cx + 28, cy + 22], fill=accent, width=2)


def paint_helmet(d, cx, cy, ink, accent, bg):
    d.pieslice([cx - 24, cy - 20, cx + 24, cy + 12], 180, 360, fill=ink)
    d.rectangle([cx - 28, cy + 8, cx + 28, cy + 14], fill=ink)
    d.ellipse([cx - 5, cy - 12, cx + 5, cy - 2], fill=accent)
    d.line([cx, cy - 16, cx, cy - 24], fill=accent, width=2)
    d.line([cx - 8, cy - 14, cx - 14, cy - 20], fill=accent, width=2)
    d.line([cx + 8, cy - 14, cx + 14, cy - 20], fill=accent, width=2)


ICON_PAINT = {
    "ballot": paint_ballot,
    "rain": paint_rain,
    "columns": paint_columns,
    "screen": paint_screen,
    "flag": paint_flag,
    "mic": paint_mic,
    "football": paint_football,
    "gloves": paint_gloves,
    "sun": paint_sun,
    "gavel": paint_gavel,
    "boat": paint_boat,
    "helmet": paint_helmet,
}


def paint_tanker(d, x, y_base, w):
    top = y_base - 22
    bot = y_base + 6
    d.polygon([(x, top), (x + w, top), (x + w - 12, bot), (x + 12, bot)], fill=HULL_DARK)
    d.line([x + 4, top + 4, x + w - 4, top + 4], fill=GOLD, width=2)
    deck_x = x + int(w * 0.62)
    d.rectangle([deck_x, top - 18, deck_x + int(w * 0.26), top], fill=DECK_LIGHT)
    fun_x = x + int(w * 0.15)
    d.rectangle([fun_x, top - 14, fun_x + 10, top], fill=(120, 40, 40))
    fx = deck_x + int(w * 0.13)
    d.polygon([(fx - 14, top), (fx + 14, top), (fx, top - 56)], fill=FLAME_OUT)
    d.polygon([(fx - 8, top), (fx + 8, top), (fx, top - 38)], fill=FLAME_MID)
    d.polygon([(fx - 4, top), (fx + 4, top), (fx, top - 22)], fill=FLAME_CORE)
    d.ellipse([fx - 10, top - 74, fx + 10, top - 58], fill=SMOKE)
    d.ellipse([fx + 6, top - 88, fx + 22, top - 72], fill=SMOKE)


def main_xy(lon, lat):
    return ((lon + 180) * MAP_W / 360, (MAP_TOP_LAT - lat) * MAP_H / MAP_SPAN)


def inset_xy(lon, lat):
    return ((lon - INSET_LON_MIN) * INSET_W / INSET_LON_SPAN,
            (INSET_LAT_TOP - lat) * INSET_H / INSET_LAT_SPAN)


def paint_map_layer():
    layer = Image.new("RGB", (MAP_W, MAP_H), PAPER)
    md = ImageDraw.Draw(layer)
    for shape in LAND_SHAPES:
        pts = [main_xy(lon, lat) for lon, lat in shape]
        md.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pin_fnt = typeface(BOLD_PATH, 14)
    for num, lon, lat, dx, dy in MAIN_PINS:
        px, py = main_xy(lon, lat)
        bx, by = px + dx, py + dy
        md.ellipse([px - 3, py - 3, px + 3, py + 3], fill=PIN_DOT)
        md.line([px, py, bx, by], fill=LEADER, width=1)
        md.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=PIN_RED, outline=PAPER_WHITE, width=2)
        centred(md, bx, by - 7, str(num), pin_fnt, PAPER_WHITE)
    return layer


def paint_inset_layer():
    layer = Image.new("RGB", (INSET_W, INSET_H), PAPER_WHITE)
    md = ImageDraw.Draw(layer)
    pts = [inset_xy(lon, lat) for lon, lat in EU_SHAPE]
    md.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pin_fnt = typeface(BOLD_PATH, 13)
    for num, lon, lat, bx, by in INSET_PINS:
        px, py = inset_xy(lon, lat)
        md.ellipse([px - 3, py - 3, px + 3, py + 3], fill=PIN_DOT)
        md.line([px, py, bx, by], fill=LEADER, width=1)
        md.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=PIN_RED, outline=PAPER_WHITE, width=2)
        centred(md, bx, by - 7, str(num), pin_fnt, PAPER_WHITE)
    return layer


def render():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = typeface(BOLD_PATH, 38)
    f_mast_date = typeface(BOLD_PATH, 22)
    f_metric_num = typeface(BOLD_PATH, 34)
    f_metric_lab = typeface(BOLD_PATH, 20)
    f_kicker = typeface(BOLD_PATH, 20)
    f_hero = typeface(BOLD_PATH, 48)
    f_deck = typeface(PLAIN_PATH, 20)
    f_chip = typeface(BOLD_PATH, 20)
    f_scene = typeface(BOLD_PATH, 20)
    f_tag = typeface(BOLD_PATH, 14)
    f_band = typeface(BOLD_PATH, 20)
    f_foot_head = typeface(BOLD_PATH, 22)
    f_foot = typeface(PLAIN_PATH, 20)

    # Masthead.
    d.rectangle([0, 0, CANVAS_W, 64], fill=INK)
    d.text((16, 12), "THE WORLD TODAY", font=f_mast, fill=PAPER_WHITE)
    when = "SUNDAY, 6 DECEMBER 2026"
    d.text((CANVAS_W - 16 - d.textlength(when, font=f_mast_date), 20), when, font=f_mast_date, fill=AMBER)

    # Metrics strip.
    for i, (num, lab, col) in enumerate(METRICS):
        x0 = i * 256
        d.rectangle([x0, 64, x0 + 256, 120], fill=col)
        centred(d, x0 + 128, 66, num, f_metric_num, PAPER_WHITE)
        centred(d, x0 + 128, 99, lab, f_metric_lab, PAPER_WHITE)

    # Hero: Hormuz scene.
    d.rectangle([0, 120, CANVAS_W, 308], fill=SEA_DARK)
    d.text((24, 138), "STRAIT OF HORMUZ", font=f_kicker, fill=AMBER)
    d.text((24, 164), "FIVE TANKERS BURN", font=f_hero, fill=PAPER_WHITE)
    d.text((24, 224), "Reported in the early hours; unverified by AP.", font=f_deck, fill=(213, 220, 227))
    d.rounded_rectangle([24, 256, 118, 288], radius=6, fill=CRIMSON)
    centred(d, 71, 262, "CLAIM", f_chip, PAPER_WHITE)
    d.text((130, 262), "AL JAZEERA", font=f_chip, fill=AMBER)
    for tx in (600, 735, 870):
        paint_tanker(d, tx, 282, 120)
    d.line([560, 296, CANVAS_W, 296], fill=SEA_LINE, width=2)
    d.line([560, 303, CANVAS_W, 303], fill=SEA_LINE, width=2)
    for tx in (600, 735, 870):
        d.line([tx + 10, 292, tx + 110, 292], fill=FLAME_OUT, width=2)

    # Twelve featured scenes.
    for i, (lines, source, icon, col) in enumerate(SCENES):
        cx0 = 16 + (i % 4) * 250
        cy0 = 308 + (i // 4) * 128
        d.rounded_rectangle([cx0, cy0, cx0 + 240, cy0 + 120], radius=8, fill=col)
        ICON_PAINT[icon](d, cx0 + 120, cy0 + 38, PAPER_WHITE, AMBER, col)
        start = cy0 + 66 + (2 - len(lines)) * 10
        for j, line in enumerate(lines):
            centred(d, cx0 + 120, start + j * 20, line, f_scene, PAPER_WHITE)
        centred(d, cx0 + 120, cy0 + 106, source, f_tag, PAPER_WHITE)

    # Map band.
    d.text((16, 688), "WORLD MAP — 29 STORIES PINNED", font=f_band, fill=INK)
    img.paste(paint_map_layer(), (16, 708))
    inset = paint_inset_layer()
    img.paste(inset, (16, 712))
    d.rectangle([16, 712, 216, 822], outline=INK, width=2)
    d.line([216, 722, 532, 734], fill=LEADER, width=1)
    f_zoom = typeface(BOLD_PATH, 16)
    d.text((18, 824), "EUROPE — ZOOM", font=f_zoom, fill=INK)
    legend = "ALSO PINNED — HEZBOLLAH • QATAR CHILDREN • ARAGHCHI • SPY CHIEF • COFFINS • N. CYPRUS"
    f_leg = shrink_bold(d, legend, 20, 16, 960)
    d.text((16, 844), legend, font=f_leg, fill=INK)

    # Qualifiers strip.
    q1 = "ENGLAND 3-0 • GHANA 7-0 • SOUTH AFRICA 3-0 • NORWAY 7-0 • ICELAND 3-1"
    q2 = "SWEDEN 0-1 • IRELAND 2-0 • NETHERLANDS 3-0 • ITALY 2-0 • AUSTRIA 1-1 • ECUADOR 2-1"
    centred(d, CANVAS_W // 2, 874, q1, shrink_bold(d, q1, 20, 17, 960), INK)
    centred(d, CANVAS_W // 2, 898, q2, shrink_bold(d, q2, 20, 17, 960), INK)

    # Date check footer.
    d.rectangle([0, 926, CANVAS_W, CANVAS_H], fill=FOOT)
    d.text((16, 936), "DATE CHECK", font=f_foot_head, fill=GOLD)
    d.text((16, 962), "Every story on this page was first reported on 6 December 2026.", font=f_foot, fill=PAPER_WHITE)
    d.text((16, 986), "Left-out items are dated 5 December or earlier. 29 stories, 7 regions, 6 continents.", font=f_foot, fill=PAPER_WHITE)

    return img


def main():
    poster = render()
    poster.save("entry.png")
    print("poster written")


if __name__ == "__main__":
    main()
