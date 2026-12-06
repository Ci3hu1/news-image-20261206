# News Image 20261206 v5 — poster renderer (fresh rewrite)
# 06 December 2026
"""Build the one-image world-news poster for Sunday 6 December 2026.

Banded vertical layout: masthead, stats strip, Day in UTC timeline,
verified Hormuz hero, twelve numbered story cards with verification tags,
WHY IT MATTERS, a simplified world map with region pins, qualifiers strip
and a DATE CHECK footer. Rendered with Pillow at build time only; the
shipped entrypoint (main.py) is stdlib-only and copies the pre-rendered
entry.png.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024

INK = (13, 22, 38)
INK2 = (10, 18, 32)
PAPER = (246, 244, 238)
WHITE = (255, 255, 255)
AMBER = (245, 183, 49)
RED = (178, 34, 34)
SEA = (10, 32, 56)
LAND = (175, 196, 175)
LAND_LINE = (148, 168, 148)
MAP_BG = (232, 230, 222)
DARK_TEXT = (24, 24, 24)
TAG_GREEN = (22, 120, 60)
TAG_AMBER = (176, 106, 0)
FLAME = (255, 110, 0)
FLAME_CORE = (255, 190, 0)
HULL = (58, 76, 108)

REGION_COLOURS = {
    "Mideast": (178, 34, 34),
    "Europe": (37, 99, 235),
    "Africa": (22, 163, 74),
    "Asia-Pacific": (217, 119, 6),
    "N. America": (124, 58, 237),
    "LatAm": (219, 39, 119),
    "Oceania": (8, 145, 178),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD_PATH = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
PLAIN_PATH = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def _bold(size):
    return ImageFont.truetype(BOLD_PATH, size)


def _plain(size):
    return ImageFont.truetype(PLAIN_PATH, size)


# Twelve featured stories: (story number, headline, deck, tag, source,
# region). Headlines stay short so they fit one 24px bold line.
CARDS = [
    (2, "DOHA FORUM", "TRUST ON AGENDA", "VERIFIED", "QNA", "Mideast"),
    (6, "KOPYLOV WINS", "BEATS ADESANYA", "VERIFIED", "MMA JUNKIE", "Mideast"),
    (7, "PAKISTAN MINE", "8 HOSTAGES DEAD", "VERIFIED", "ANI", "Asia-Pacific"),
    (8, "KOREA RAIN", "RECORD RAINFALL", "VERIFIED", "AJU PRESS", "Asia-Pacific"),
    (9, "GAMBIA VOTES", "THIRD TERM BID", "VERIFIED", "AP", "Africa"),
    (12, "ENGLAND 3-0", "WORLD CUP 7TH", "VERIFIED", "AP", "Europe"),
    (13, "GREECE HACK", "TAX SITE OFFLINE", "REPORTED SUNDAY", "BBC", "Europe"),
    (15, "SERBIA HALTS", "EXPORTS TO END", "VERIFIED", "AL JAZEERA", "Europe"),
    (20, "2 DEAD AT SEA", "IN THE CHANNEL", "REPORTED SUNDAY", "BBC", "Europe"),
    (27, "MANGIONE", "TERM PLEA FILED", "VERIFIED", "BBC", "N. America"),
    (29, "HEATWAVE 46°", "BIRDSVILLE 46°", "VERIFIED", "ABC", "Oceania"),
    (30, "GUKESH 5.5-3.5", "GAME 10 DECIDES", "VERIFIED", "CHESS.COM", "Europe"),
]

# Day-in-UTC timeline: (UTC hour, label). Cyprus poll hours are EET (UTC+2)
# converted to UTC; the chess start is CET (UTC+1) converted to UTC.
TIMELINE = [
    (6, "06:00 CYPRUS POLLS OPEN"),
    (14, "14:00 GUKESH GAME 10"),
    (16, "16:00 CYPRUS POLLS CLOSE"),
]

# Stats strip cells: (line one, line two, background colour).
STATS = [
    ("MIDEAST 6", "FIVE TANKERS BURN", (146, 32, 32)),
    ("EUROPE 16", "GUKESH TRAILS 5.5-3.5", (30, 64, 120)),
    ("AFRICA 3", "GHANA 7-0 • SA 3-0", (34, 94, 58)),
    ("30 STORIES", "7 REGIONS • 6 CONTINENTS", (122, 90, 10)),
]

# Regional breakdown, in the order shown beside the map.
BREAKDOWN = [
    ("Mideast", 6),
    ("Europe", 16),
    ("Africa", 3),
    ("Asia-Pacific", 2),
    ("N. America", 1),
    ("LatAm", 1),
    ("Oceania", 1),
]

WHY_LINES = [
    "HORMUZ — FIVE TANKERS BURNED; AP COULD NOT VERIFY THE CLAIM.",
    "DOHA — TRUST IN GLOBAL GOVERNANCE ON THE AGENDA.",
    "RIYADH — KOPYLOV BEAT ADESANYA ON POINTS.",
]

QUALIFIERS_TOP = "ENGLAND 3-0 • GHANA 7-0 • SOUTH AFRICA 3-0 • NORWAY 7-0 • ICELAND 3-1"
QUALIFIERS_BOTTOM = "SWEDEN 0-1 • IRELAND 2-0 • NETHERLANDS 3-0 • ITALY 2-0 • AUSTRIA 1-1 • ECUADOR 2-1"

FOOTER_LINES = [
    "30 STORIES FIRST REPORTED 6 DECEMBER 2026",
    "9 LEFT-OUT ITEMS DATED 4–5 DECEMBER",
    "SOURCES: AP • REUTERS • BBC • AL JAZEERA • QNA • FIFA • CHESS.COM",
]

# Simplified continent outlines as (longitude, latitude) points.
NORTH_AMERICA = [
    (-168, 65), (-152, 58), (-140, 60), (-130, 54), (-124, 48), (-124, 40),
    (-120, 34), (-112, 28), (-106, 22), (-97, 16), (-90, 14), (-83, 9),
    (-79, 9), (-83, 12), (-88, 15), (-92, 18), (-97, 22), (-97, 26),
    (-90, 30), (-84, 30), (-81, 25), (-80, 32), (-75, 37), (-70, 42),
    (-66, 45), (-59, 47), (-55, 52), (-60, 55), (-65, 60), (-70, 58),
    (-78, 62), (-85, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70),
    (-158, 71), (-168, 66),
]
GREENLAND = [
    (-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-30, 76),
    (-45, 76), (-55, 74), (-58, 70), (-53, 66), (-48, 62),
]
SOUTH_AMERICA = [
    (-79, 9), (-77, 7), (-72, 12), (-64, 10), (-60, 8), (-55, 6),
    (-51, 4), (-50, 0), (-44, -3), (-38, -5), (-35, -9), (-40, -20),
    (-48, -27), (-52, -33), (-58, -38), (-65, -41), (-68, -50), (-70, -54),
    (-73, -50), (-73, -40), (-71, -30), (-70, -20), (-77, -12), (-81, -6),
    (-81, 0), (-80, 5),
]
AFRICA = [
    (-17, 15), (-16, 20), (-11, 27), (-6, 33), (-2, 35), (5, 37), (10, 37),
    (15, 32), (20, 32), (25, 32), (30, 31), (32, 31), (35, 28), (37, 22),
    (39, 18), (43, 12), (48, 11), (51, 10), (46, 5), (42, 0), (40, -5),
    (39, -12), (35, -18), (32, -26), (28, -33), (20, -35), (17, -30),
    (15, -20), (13, -12), (12, -5), (9, 4), (4, 6), (-8, 5), (-13, 8),
    (-17, 12),
]
EUROPE = [
    (-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49),
    (0, 51), (3, 53), (7, 54), (8, 57), (10, 59), (5, 60), (5, 62),
    (12, 64), (18, 66), (25, 70), (30, 70), (28, 66), (24, 60), (21, 55),
    (19, 54), (18, 50), (14, 45), (12, 44), (8, 44), (3, 43), (0, 40),
    (-2, 37), (-6, 36), (-9, 37),
]
ASIA = [
    (30, 70), (35, 68), (45, 68), (55, 69), (65, 69), (75, 72), (85, 73),
    (95, 75), (105, 76), (115, 73), (125, 72), (135, 71), (145, 70),
    (155, 69), (162, 66), (170, 66), (178, 65), (170, 60), (162, 58),
    (158, 52), (150, 59), (142, 55), (140, 50), (135, 45), (130, 42),
    (127, 40), (122, 38), (120, 32), (115, 25), (110, 20), (108, 15),
    (105, 10), (103, 7), (100, 8), (98, 12), (95, 16), (92, 21), (88, 22),
    (85, 19), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (62, 25),
    (57, 27), (54, 29), (50, 30), (48, 30), (44, 29), (40, 32), (36, 36),
    (32, 36), (30, 36), (27, 37),
]
BRITAIN = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)]
JAPAN = [
    (130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
    (141, 41), (142, 44), (144, 44), (141, 42), (139, 38), (137, 35),
    (134, 34), (131, 33),
]
INDONESIA = [
    (95, 5), (98, 3), (100, 0), (102, -3), (105, -5), (108, -7),
    (112, -7), (114, -8), (118, -9), (120, -10), (122, -9), (125, -9),
    (128, -8), (130, -5), (132, -3), (135, -3), (138, -4), (140, -5),
    (141, -8), (138, -8), (135, -8), (132, -7), (128, -7), (124, -5),
    (120, -3), (118, 0), (116, 2), (114, 3), (110, 0), (108, 2),
    (105, 0), (102, 2), (100, 5),
]
NEW_ZEALAND = [
    (167, -45), (170, -43), (173, -41), (175, -38), (177, -37),
    (175, -40), (172, -42), (168, -46),
]
CONTINENTS = [
    ASIA, NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EUROPE,
    BRITAIN, JAPAN, INDONESIA, NEW_ZEALAND,
]

# Featured-story map pins: (story number, lon, lat, x offset, y offset).
# Offsets separate pins that would otherwise sit on top of each other.
STORY_PINS = [
    (2, 51.5, 25.3, 10, -8),
    (6, 46.7, 24.6, -8, 7),
    (7, 62.0, 28.9, 10, 7),
    (8, 127.0, 37.5, 0, 0),
    (9, -16.6, 13.5, 0, 0),
    (12, -0.1, 51.5, -8, -6),
    (13, 23.7, 38.0, 4, 10),
    (15, 20.5, 44.8, 10, -8),
    (20, -1.5, 50.5, -14, 10),
    (27, -74.0, 40.7, 0, 0),
    (29, 153.0, -27.5, 0, 0),
    (30, 6.1, 46.2, 9, 4),
]

# Large region pins: (region, lon, lat, story count).
REGION_PINS = [
    ("Mideast", 75.0, 47.0, 6),
    ("Europe", -28.0, 60.0, 16),
    ("Africa", 20.0, 5.0, 3),
    ("Asia-Pacific", 115.0, 5.0, 2),
    ("N. America", -105.0, 48.0, 1),
    ("LatAm", -60.0, -15.0, 1),
    ("Oceania", 130.0, -35.0, 1),
]

# Europe inset pins: (lon, lat, x offset, y offset). London appears three
# times (three stories) and Rome/Vatican share a city, so they are nudged.
INSET_PINS = [
    (-0.1, 51.5, 0, 0),
    (-0.1, 51.5, 7, 0),
    (-0.1, 51.5, 0, 7),
    (23.7, 38.0, 0, 0),
    (33.4, 35.2, 0, 0),
    (20.5, 44.8, 0, 0),
    (10.7, 59.9, 0, 0),
    (-21.9, 64.1, 0, 0),
    (-1.5, 50.5, -5, 5),
    (18.1, 59.3, 0, 0),
    (-6.3, 53.3, 0, 0),
    (5.1, 52.1, 0, 0),
    (12.5, 41.9, 0, 0),
    (16.4, 48.2, 0, 0),
    (12.45, 41.9, 9, 7),
    (6.1, 46.2, 0, 0),
]


def _project(lon, lat, x0, y0, scale, lat_top, lon0=-180.0):
    return (x0 + (lon - lon0) * scale, y0 + (lat_top - lat) * scale)


def _text_centred(draw, cx, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2.0, y), text, font=font, fill=fill)


def _text_right(draw, right, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text((right - w, y), text, font=font, fill=fill)


def _draw_masthead(draw):
    draw.rectangle([0, 0, W, 52], fill=INK)
    draw.text((24, 10), "THE WORLD TODAY", font=_bold(32), fill=WHITE)
    _text_right(draw, 1000, 16, "SUNDAY, 6 DECEMBER 2026", _bold(18), AMBER)


def _draw_stats(draw):
    for i, (line_one, line_two, bg) in enumerate(STATS):
        x0 = i * 256
        draw.rectangle([x0, 52, x0 + 256, 96], fill=bg)
        draw.text((x0 + 16, 58), line_one, font=_bold(20), fill=WHITE)
        draw.text((x0 + 16, 80), line_two, font=_plain(13), fill=WHITE)


def _draw_timeline(draw):
    draw.rectangle([0, 96, W, 160], fill=PAPER)
    draw.text((24, 100), "DAY IN UTC", font=_bold(16), fill=DARK_TEXT)
    _text_right(draw, 1000, 102, "ALL TIMES UTC", _plain(13), DARK_TEXT)
    axis_y = 138
    draw.line([24, axis_y, 1000, axis_y], fill=(120, 118, 110), width=2)
    tick_font = _plain(12)
    for hour in (0, 6, 12, 18, 24):
        tx = 24 + (hour / 24.0) * 976.0
        draw.line([tx, axis_y - 5, tx, axis_y + 5], fill=(120, 118, 110), width=2)
        label = "%02d:00" % hour
        _text_centred(draw, tx, 142, label, tick_font, DARK_TEXT)
    label_font = _bold(13)
    for hour, label in TIMELINE:
        mx = 24 + (hour / 24.0) * 976.0
        if hour == 16:
            draw.line([mx, 116, mx, axis_y - 6], fill=RED, width=2)
            _text_centred(draw, mx, 100, label, label_font, DARK_TEXT)
        else:
            draw.line([mx, 134, mx, axis_y - 6], fill=RED, width=2)
            _text_centred(draw, mx, 120, label, label_font, DARK_TEXT)
        draw.ellipse([mx - 6, axis_y - 6, mx + 6, axis_y + 6], fill=RED)


def _draw_tanker(draw, x, y, size):
    """One burning tanker silhouette; (x, y) is the hull's top-left."""
    w = int(150 * size)
    h = int(22 * size)
    draw.rectangle([x, y, x + w, y + h], fill=HULL)
    draw.polygon([(x + w, y), (x + w + int(18 * size), y + h),
                  (x + w, y + h)], fill=HULL)
    draw.rectangle([x + int(18 * size), y - int(12 * size),
                    x + int(52 * size), y], fill=HULL)
    draw.rectangle([x + int(96 * size), y - int(16 * size),
                    x + int(108 * size), y], fill=HULL)
    draw.line([x - 6, y + h + 3, x + w + int(24 * size), y + h + 3],
              fill=(120, 150, 190), width=2)
    for fx, fh in ((30, 40), (58, 52), (86, 36)):
        fx = x + int(fx * size)
        fh = int(fh * size)
        draw.polygon([(fx - 9, y - 12), (fx, y - 12 - fh),
                      (fx + 9, y - 12)], fill=FLAME)
        draw.polygon([(fx - 4, y - 12), (fx, y - 12 - fh // 2),
                      (fx + 4, y - 12)], fill=FLAME_CORE)
    draw.ellipse([x + int(100 * size), y - int(30 * size),
                  x + int(116 * size), y - int(14 * size)], fill=(150, 150, 150))


def _draw_hero(draw):
    draw.rectangle([0, 160, W, 284], fill=SEA)
    draw.line([48, 272, 620, 272], fill=(60, 90, 130), width=2)
    draw.text((48, 172), "FIVE TANKERS BURN", font=_bold(40), fill=WHITE)
    chip_x, chip_y = 532, 176
    draw.rounded_rectangle([chip_x, chip_y, chip_x + 88, chip_y + 30],
                           radius=6, fill=RED)
    _text_centred(draw, chip_x + 44, chip_y + 6, "CLAIM", _bold(16), WHITE)
    draw.text((48, 224), "IRGC: FIRES DURING UNAUTHORISED TRANSFERS",
              font=_plain(18), fill=WHITE)
    draw.text((48, 248), "AL JAZEERA 06:34 WIB • AP COULD NOT CONFIRM",
              font=_plain(16), fill=(200, 210, 225))
    _draw_tanker(draw, 660, 232, 1.0)
    _draw_tanker(draw, 820, 246, 0.8)
    _draw_tanker(draw, 905, 222, 0.62)


def _draw_card(draw, x, y, card):
    number, headline, deck, tag, source, region = card
    colour = REGION_COLOURS[region]
    draw.rounded_rectangle([x, y, x + 238, y + 105], radius=6,
                           fill=WHITE, outline=(210, 208, 200))
    draw.rectangle([x + 6, y, x + 232, y + 6], fill=colour)
    draw.text((x + 10, y + 12), headline, font=_bold(24), fill=DARK_TEXT)
    draw.text((x + 10, y + 42), deck, font=_bold(20), fill=(60, 60, 60))
    tag_colour = TAG_GREEN if tag == "VERIFIED" else TAG_AMBER
    draw.text((x + 10, y + 70), tag + " — " + source, font=_bold(13),
              fill=tag_colour)
    bx, by = x + 216, y + 84
    draw.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill=colour)
    _text_centred(draw, bx, by - 8, str(number), _bold(15), WHITE)


def _draw_featured(draw):
    cols = (24, 270, 516, 762)
    rows = (284, 397, 510)
    for i, card in enumerate(CARDS):
        _draw_card(draw, cols[i % 4], rows[i // 4], card)


def _draw_why(draw):
    draw.rectangle([0, 616, W, 680], fill=INK)
    draw.text((24, 620), "WHY IT MATTERS", font=_bold(14), fill=AMBER)
    for i, line in enumerate(WHY_LINES):
        draw.text((24, 636 + i * 14), line, font=_plain(14), fill=WHITE)


def _draw_map(draw):
    draw.rectangle([0, 680, W, 868], fill=MAP_BG)
    scale = 1.23
    x0, y0, lat_top = 24, 692, 72
    for shape in CONTINENTS:
        pts = [_project(lon, lat, x0, y0, scale, lat_top) for lon, lat in shape]
        draw.polygon(pts, fill=LAND, outline=LAND_LINE)
    for region, lon, lat, count in REGION_PINS:
        cx, cy = _project(lon, lat, x0, y0, scale, lat_top)
        colour = REGION_COLOURS[region]
        draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=colour,
                     outline=WHITE, width=2)
        _text_centred(draw, cx, cy - 8, str(count), _bold(15), WHITE)
    pin_font = _bold(11)
    for number, lon, lat, dx, dy in STORY_PINS:
        cx, cy = _project(lon, lat, x0, y0, scale, lat_top)
        cx += dx
        cy += dy
        region = next(c[5] for c in CARDS if c[0] == number)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8],
                     fill=REGION_COLOURS[region], outline=WHITE, width=1)
        _text_centred(draw, cx, cy - 6, str(number), pin_font, WHITE)
    draw.text((490, 694), "REGIONS", font=_bold(15), fill=DARK_TEXT)
    for i, (region, count) in enumerate(BREAKDOWN):
        ry = 716 + i * 17
        draw.rectangle([490, ry, 502, ry + 12], fill=REGION_COLOURS[region])
        draw.text((508, ry - 2), region + " — " + str(count),
                  font=_bold(15), fill=DARK_TEXT)
    draw.text((24, 852), "BIG PIN = REGION TOTAL • SMALL PIN = FEATURED STORY",
              font=_plain(12), fill=DARK_TEXT)
    draw.text((490, 852), "INSET: ALL 16 EUROPE STORIES",
              font=_plain(12), fill=DARK_TEXT)
    draw.rectangle([730, 690, 1000, 858], fill=WHITE,
                   outline=(190, 188, 180), width=2)
    draw.text((742, 696), "EUROPE — 16 STORIES", font=_bold(13), fill=DARK_TEXT)
    ix0, iy0, iscale = 742, 712, 3.79
    eu_pts = [_project(lon, lat, ix0, iy0, iscale, 72, -25) for lon, lat in EUROPE]
    draw.polygon(eu_pts, fill=LAND, outline=LAND_LINE)
    for lon, lat, dx, dy in INSET_PINS:
        px, py = _project(lon, lat, ix0, iy0, iscale, 72, -25)
        px += dx
        py += dy
        draw.ellipse([px - 5, py - 5, px + 5, py + 5],
                     fill=REGION_COLOURS["Europe"], outline=WHITE, width=1)


def _draw_qualifiers(draw):
    draw.rectangle([0, 868, W, 908], fill=INK)
    _text_centred(draw, 512, 872, QUALIFIERS_TOP, _bold(16), WHITE)
    _text_centred(draw, 512, 890, QUALIFIERS_BOTTOM, _bold(16), WHITE)


def _draw_footer(draw):
    draw.rectangle([0, 908, W, H], fill=INK2)
    draw.text((24, 920), "DATE CHECK", font=_bold(20), fill=AMBER)
    for i, line in enumerate(FOOTER_LINES):
        draw.text((24, 946 + i * 20), line, font=_plain(16), fill=WHITE)


def render_entry():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    _draw_masthead(draw)
    _draw_stats(draw)
    _draw_timeline(draw)
    _draw_hero(draw)
    _draw_featured(draw)
    _draw_why(draw)
    _draw_map(draw)
    _draw_qualifiers(draw)
    _draw_footer(draw)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    render_entry().save(os.path.join(here, "entry.png"))


if __name__ == "__main__":
    main()
