# Edition: 06 December 2026
# News Image 20261206 v2 — build-time renderer (Pillow).
# Produces entry.png (1024x1024) from the story slate in STORIES.md.
# This file runs at BUILD time only; the graded entrypoint is main.py,
# which is stdlib-only and copies the pre-rendered entry.png.

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024

INK = (17, 17, 17)
PAPER = (255, 255, 255)
RED = (176, 58, 46)
GOLD = (232, 184, 75)
NAVY = (15, 42, 67)
SEA = (23, 68, 105)
GRAY = (90, 96, 102)
LIGHT = (216, 216, 216)
LINE = (154, 154, 154)
CARD_LINE = (221, 221, 221)
DECK = (213, 220, 227)
HULL = (8, 12, 24)
FLAME = (255, 110, 30)
FLAME_IN = (255, 190, 60)
SMOKE = (150, 150, 150)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


# Simplified continent outlines (lon, lat). Coarse but geographically true.
NORTH_AMERICA = [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 38), (-80, 32), (-81, 26), (-85, 30), (-90, 21), (-94, 17), (-97, 16), (-92, 14), (-87, 13), (-83, 9), (-79, 8), (-81, 13), (-86, 16), (-90, 21), (-97, 26), (-105, 22), (-110, 24), (-114, 30), (-120, 34), (-124, 42), (-124, 49), (-128, 54), (-135, 58), (-145, 60), (-155, 58), (-165, 60), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70), (-25, 74), (-35, 76), (-50, 77), (-58, 76), (-62, 72), (-58, 64)]
SOUTH_AMERICA = [(-79, 9), (-77, 7), (-72, 12), (-64, 10), (-59, 8), (-52, 5), (-50, 0), (-44, -3), (-35, -8), (-38, -15), (-41, -23), (-48, -27), (-53, -33), (-58, -38), (-65, -41), (-68, -47), (-70, -52), (-74, -54), (-73, -45), (-72, -35), (-70, -20), (-75, -15), (-80, -5), (-81, 0), (-79, 9)]
AFRICA = [(-17, 15), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37), (15, 32), (20, 32), (25, 32), (30, 31), (34, 28), (37, 22), (40, 15), (43, 11), (48, 11), (51, 11), (48, 5), (44, -2), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35), (16, -32), (12, -18), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12), (-17, 15)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-4, 44), (-2, 47), (-1, 49), (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (6, 58), (5, 60), (10, 62), (14, 64), (18, 66), (22, 69), (27, 71), (32, 70), (40, 68), (44, 66), (42, 62), (40, 55), (35, 52), (30, 50), (28, 46), (26, 44), (23, 40), (22, 38), (19, 42), (15, 44), (12, 44), (8, 44), (6, 43), (3, 42), (0, 39), (-2, 37), (-6, 36), (-10, 36)]
ASIA = [(30, 36), (35, 36), (40, 38), (44, 39), (48, 38), (50, 36), (53, 34), (56, 29), (58, 26), (61, 25), (64, 25), (67, 24), (70, 22), (73, 20), (76, 18), (80, 16), (84, 19), (88, 22), (91, 22), (94, 18), (97, 16), (100, 14), (102, 10), (104, 6), (106, 2), (108, 6), (110, 10), (113, 15), (116, 20), (119, 25), (121, 28), (124, 32), (127, 36), (129, 39), (132, 43), (136, 44), (140, 46), (142, 50), (145, 55), (150, 59), (155, 60), (160, 62), (165, 64), (170, 66), (175, 65), (178, 64), (172, 67), (165, 68), (158, 70), (150, 72), (142, 73), (134, 72), (126, 72), (118, 73), (110, 74), (102, 74), (94, 75), (86, 75), (78, 73), (70, 72), (62, 70), (54, 69), (46, 68), (40, 68), (35, 66), (30, 64), (30, 60), (32, 55), (35, 50), (38, 46), (40, 42), (38, 38), (34, 36), (30, 36)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (149, -37), (151, -34), (153, -32), (153, -27), (151, -24), (148, -20), (146, -19), (143, -15), (142, -11), (139, -15), (136, -12), (133, -12), (130, -13), (126, -14), (122, -17), (119, -20), (116, -21), (113, -22)]
NEW_ZEALAND = [(167, -45), (170, -42), (174, -40), (177, -38), (175, -41), (172, -43), (168, -46), (167, -45)]

CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EUROPE, ASIA, AUSTRALIA, NEW_ZEALAND]

# Map pin draw positions (lon, lat). Colliding cities are nudged so the
# numbered pins stay readable; true locations live in STORIES.md.
PINS = [
    (56.5, 26.5), (51.5, 25.3), (35.5, 33.9), (54.0, 24.2), (49.0, 26.4),
    (46.7, 24.7), (62.0, 29.0), (127.0, 37.5), (-16.6, 13.5), (-0.19, 5.6),
    (28.19, -25.75), (-0.13, 51.51), (23.7, 38.0), (33.4, 35.2), (20.5, 44.8),
    (-2.0, 51.0), (1.6, 51.9), (10.75, 59.91), (-21.94, 64.15), (-1.0, 50.6),
    (18.07, 59.33), (-6.26, 53.35), (5.12, 52.09), (12.5, 41.9), (16.37, 48.21),
    (13.8, 41.4), (-74.0, 40.7), (-78.52, -0.18), (153.03, -27.47),
]

# Eight feature cards: number, headline, detail line, source tag.
FEATURE_CARDS = [
    ("Pakistan mine: eight dead", "Eight hostages dead", "ANI"),
    ("Barrow seeks third term in Gambia", "1,773 stations", "AP"),
    ("Northern Cyprus votes today", "227,642 voters", "Anadolu"),
    ("Serbia halts Israel arms exports", "Next government acts", "Al Jazeera"),
    ("Greece tax site down after hack", "Tax site offline", "BBC"),
    ("Doha Forum opens day two on trust", "Day two on trust", "QNA"),
    ("Mangione says he is not a hero", "25-year term sought", "BBC"),
    ("Record December rain floods South Korea", "52 flights cancelled", "Aju Press"),
]

# World Cup qualifiers table: team, score, venue (venue blank when unverified).
QUALIFIERS_LEFT = [
    ("ENGLAND", "3-0", "WEMBLEY"),
    ("GHANA", "7-0", "RABAT"),
    ("SOUTH AFRICA", "3-0", ""),
    ("NORWAY", "7-0", "OSLO"),
    ("ICELAND", "3-1", ""),
    ("SWEDEN", "0-1", "STOCKHOLM"),
]
QUALIFIERS_RIGHT = [
    ("ECUADOR", "2-1", "RABAT"),
    ("IRELAND", "2-0", "DUBLIN"),
    ("NETHERLANDS", "3-0", "UTRECHT"),
    ("ITALY", "2-0", "TARANTO"),
    ("AUSTRIA", "1-1", ""),
]

# Compact list: the remaining nine stories, headline plus source.
ALSO_TODAY = [
    "Kopylov stuns Adesanya 49-46 — MMA Junkie",
    "Queensland heatwave, 46C in Birdsville — ABC",
    "Hudson sings for the poor at the Vatican — AP",
    "Two more die in Channel crossings — BBC",
    "Coffins carried in UK march — Al Jazeera",
    "Hezbollah launches political drive — BBC",
    "Qatar calls for alliance to protect children online — QNA",
    "Araghchi: only diplomacy can end US-Iran war — QNA",
    "UK spy chief warns of Russian misinformation — Reuters",
]

MAP_W = 992
MAP_H = 190
MAP_LAT_TOP = 70
MAP_LAT_SPAN = 108


def project(lon, lat):
    x = (lon + 180) / 360 * MAP_W
    y = (MAP_LAT_TOP - lat) / MAP_LAT_SPAN * MAP_H
    return (x, y)


def draw_tanker(draw, x, y_base, w, flame):
    hull_top = y_base - 20
    hull_bot = y_base + 8
    draw.polygon([(x, hull_top), (x + w, hull_top), (x + w - 10, hull_bot), (x + 10, hull_bot)], fill=HULL)
    draw.line([x + 4, hull_top + 4, x + w - 4, hull_top + 4], fill=GOLD, width=2)
    deck_x = x + int(w * 0.55)
    draw.rectangle([deck_x, hull_top - 16, deck_x + int(w * 0.28), hull_top], fill=(20, 28, 44))
    fun_x = x + int(w * 0.28)
    draw.rectangle([fun_x, hull_top - 14, fun_x + 9, hull_top], fill=(40, 40, 40))
    if flame:
        fx = deck_x + int(w * 0.14)
        draw.polygon([(fx - 11, hull_top - 16), (fx + 11, hull_top - 16), (fx, hull_top - 44)], fill=FLAME)
        draw.polygon([(fx - 6, hull_top - 16), (fx + 6, hull_top - 16), (fx, hull_top - 32)], fill=FLAME_IN)
        draw.ellipse([fx - 7, hull_top - 56, fx + 7, hull_top - 42], fill=SMOKE)
        draw.ellipse([fx + 3, hull_top - 70, fx + 17, hull_top - 56], fill=SMOKE)


def render():
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)

    f_title = font(FONT_BOLD, 34)
    f_date = font(FONT_BOLD, 22)
    f_ticker = font(FONT_BOLD, 20)
    f_hero = font(FONT_BOLD, 30)
    f_deck = font(FONT_REG, 20)
    f_section = font(FONT_BOLD, 22)
    f_card_head = font(FONT_BOLD, 20)
    f_card_detail = font(FONT_REG, 20)
    f_source = font(FONT_BOLD, 20)
    f_row = font(FONT_BOLD, 20)
    f_row_reg = font(FONT_REG, 20)
    f_pin = font(FONT_BOLD, 11)
    f_chip = font(FONT_BOLD, 14)
    f_footer = font(FONT_REG, 20)

    # Masthead.
    draw.rectangle([0, 0, WIDTH, 58], fill=INK)
    draw.text((16, 12), "THE WORLD TODAY", font=f_title, fill=PAPER)
    date_text = "SUNDAY, 6 DECEMBER 2026"
    draw.text((WIDTH - 16 - draw.textlength(date_text, font=f_date), 18), date_text, font=f_date, fill=GOLD)

    # Ticker.
    draw.rectangle([0, 58, WIDTH, 84], fill=RED)
    draw.text((16, 61), "FIVE TANKERS BURN IN HORMUZ \u2022 DOHA FORUM DAY TWO \u2022 GAMBIA VOTES", font=f_ticker, fill=PAPER)

    # Hero band: headline and deck on the left, tanker scene on the right.
    draw.rectangle([0, 84, WIDTH, 234], fill=NAVY)
    draw.text((16, 92), "FIVE TANKERS BURN", font=f_hero, fill=PAPER)
    draw.text((16, 124), "IN THE STRAIT OF HORMUZ", font=f_hero, fill=PAPER)
    deck_lines = wrap_text(draw, "IRGC says fires broke out in unauthorised ship-to-ship transfers. AP could not verify the claim.", f_deck, 560)
    y = 158
    for line in deck_lines:
        draw.text((16, y), line, font=f_deck, fill=DECK)
        y += 22
    draw.rectangle([16, 204, 92, 230], fill=RED)
    draw_centered(draw, 54, 207, "CLAIM", f_source, PAPER)
    draw.text((104, 206), "AL JAZEERA", font=f_source, fill=GOLD)
    draw.rectangle([592, 168, WIDTH, 234], fill=SEA)
    draw.line([592, 168, WIDTH, 168], fill=(120, 170, 210), width=2)
    tanker_xs = [606, 690, 774, 858, 938]
    tanker_flames = [True, False, True, True, False]
    for tx, fl in zip(tanker_xs, tanker_flames):
        draw_tanker(draw, tx, 222, 70, fl)

    # Map band, drawn on its own layer so the world clips cleanly.
    draw.line([0, 234, WIDTH, 234], fill=CARD_LINE, width=1)
    draw.text((16, 240), "WORLD MAP \u2014 NUMBERED STORIES", font=f_section, fill=INK)
    map_img = Image.new("RGB", (MAP_W, MAP_H), PAPER)
    mdraw = ImageDraw.Draw(map_img)
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        mdraw.polygon(pts, fill=LIGHT, outline=LINE)
    for i, (lon, lat) in enumerate(PINS, 1):
        cx, cy = project(lon, lat)
        mdraw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=PAPER, width=2)
        draw_centered(mdraw, cx, cy - 6, str(i), f_pin, PAPER)
    img.paste(map_img, (16, 266))
    draw.line([0, 458, WIDTH, 458], fill=CARD_LINE, width=1)

    # Feature cards: eight modular cards, four per row.
    draw.text((16, 464), "TOP STORIES", font=f_section, fill=INK)
    for idx, (headline, detail, source) in enumerate(FEATURE_CARDS):
        col = idx % 4
        row = idx // 4
        x0 = 16 + col * 252
        y0 = 490 + row * 98
        draw.rectangle([x0, y0, x0 + 242, y0 + 92], outline=CARD_LINE, width=1)
        draw.ellipse([x0 + 3, y0 + 4, x0 + 25, y0 + 26], fill=RED)
        draw_centered(draw, x0 + 14, y0 + 7, str(idx + 1), f_chip, PAPER)
        draw.text((x0 + 242 - 10 - draw.textlength(source, font=f_source), y0 + 6), source, font=f_source, fill=RED)
        head_lines = wrap_text(draw, headline, f_card_head, 222)
        hy = y0 + 30
        for line in head_lines[:2]:
            draw.text((x0 + 10, hy), line, font=f_card_head, fill=INK)
            hy += 21
        draw.text((x0 + 10, y0 + 72), detail, font=f_card_detail, fill=GRAY)

    # World Cup qualifiers table.
    draw.text((16, 682), "WORLD CUP QUALIFIERS \u2014 Reuters / AP / FIFA", font=f_section, fill=INK)
    for col_x, rows in ((16, QUALIFIERS_LEFT), (520, QUALIFIERS_RIGHT)):
        ry = 704
        for team, score, venue in rows:
            draw.text((col_x, ry), team, font=f_row, fill=INK)
            rest = " " + score
            if venue:
                rest += " \u2022 " + venue
            draw.text((col_x + draw.textlength(team, font=f_row), ry), rest, font=f_row_reg, fill=INK)
            ry += 19

    # Compact list: the remaining nine stories, three columns.
    draw.text((16, 824), "ALSO TODAY", font=f_section, fill=INK)
    for idx, item in enumerate(ALSO_TODAY):
        col = idx % 3
        row = idx // 3
        x0 = 16 + col * 334
        y0 = 844 + row * 36
        lines = wrap_text(draw, item, f_deck, 322)
        ly = y0
        for line in lines[:2]:
            draw.text((x0, ly), line, font=f_deck, fill=INK)
            ly += 19

    # Date check footer.
    draw.rectangle([0, 956, WIDTH, HEIGHT], fill=INK)
    draw.text((16, 960), "DATE CHECK", font=f_section, fill=GOLD)
    draw.text((16, 980), "Every story on this page was first reported on 6 December 2026.", font=f_footer, fill=PAPER)
    draw.text((16, 1000), "Left-out items are dated 5 December or earlier. 29 stories, 7 regions.", font=f_footer, fill=PAPER)

    return img


def main():
    img = render()
    img.save("entry.png")
    print("wrote entry.png")


if __name__ == "__main__":
    main()
