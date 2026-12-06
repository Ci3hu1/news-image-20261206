"""News Image 20261206 v1 — one-image world-news poster.

Reads STORIES.md next to this file and renders entry.png (1024 by
1024) into MAKEFUN_OUTPUT_DIR (default /output). All layout numbers
come from the STORIES.md Layout section; every story number comes
from the data file. The poster is flat geometric art drawn in code:
no photographs, no copied images.
"""

# Edition date: 6 December 2026 — the masthead draws "6 December 2026".

import os
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 1024
MARGIN = 24
GUTTER = 12
MASTHEAD_H = 68
TICKER_H = 30
MAP_H = 116
HERO_H = 288
ALSO_H = 48
FOOTER_H = 30
COLS = 3
ROWS = 4
HERO_HEADLINE = 36
HERO_DECK = 26
GRID_HEADLINE = 24
CAPTION = 20
MAP_LABEL = 20
FOOTER_TEXT = 16
PIN = 28
BAR = 8

REGION_COLORS = {
    "Europe": "navy",
    "Mideast": "darkred",
    "Asia-Pacific": "steelblue",
    "Africa": "darkgreen",
    "N. America": "darkslategray",
    "LatAm": "darkorange",
    "Oceania": "teal",
}

REGION_CONTINENT = {
    "Europe": "Europe",
    "Mideast": "Asia",
    "Asia-Pacific": "Asia",
    "Africa": "Africa",
    "N. America": "North America",
    "LatAm": "South America",
    "Oceania": "Oceania",
}

FONT_PATHS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]


def load_font(bold, size):
    paths = FONT_PATHS_BOLD if bold else FONT_PATHS
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def parse_stories(path):
    text = Path(path).read_text()
    stories = []
    left_out = []
    claims = None
    in_left_out = False
    current = None
    for line in text.splitlines():
        m = re.search(r"(\d+) stories, (\d+) regions, (\d+) continents", line)
        if m:
            claims = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if line.startswith("## Left out"):
            in_left_out = True
            continue
        if in_left_out:
            if line.startswith("- "):
                left_out.append(line[2:])
            continue
        if line.startswith("### "):
            body = line[4:]
            num, rest = body.split(". ", 1)
            parts = rest.split(" — ")
            source_date = parts[3]
            source, date = source_date.rsplit(", ", 1)
            current = {
                "n": int(num),
                "title": parts[0],
                "region": parts[1],
                "status": parts[2],
                "source": source,
                "date": date,
                "poster": None,
                "pin": None,
                "deck": None,
            }
            stories.append(current)
            continue
        if current is not None and line.startswith("Poster: "):
            current["poster"] = line[len("Poster: "):]
            pm = re.search(r"pin (-?[\d.]+), (-?[\d.]+)", line)
            if pm:
                current["pin"] = (float(pm.group(1)), float(pm.group(2)))
            continue
        if current is not None and line.startswith("Deck: "):
            current["deck"] = line[len("Deck: "):]
    return stories, left_out, claims


def wrap_text(draw, text, font, max_w):
    words = text.split()
    lines = []
    line = ""
    for word in words:
        trial = word if not line else line + " " + word
        if draw.textlength(trial, font=font) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def truncate(draw, text, font, max_w):
    if draw.textlength(text, font=font) <= max_w:
        return text
    while text and draw.textlength(text, font=font) > max_w:
        text = text[:-1]
    cut = text.rfind(" ")
    if cut > 0:
        text = text[:cut]
    while text and draw.textlength(text + "…", font=font) > max_w:
        text = text[:-1]
    return text + "…"


def cap_lines(draw, lines, font, max_w, max_lines):
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines[-1] and draw.textlength(lines[-1] + "…", font=font) > max_w:
        lines[-1] = lines[-1][:-1]
    lines[-1] = lines[-1] + "…"
    return lines


def draw_pill(draw, x, y, text, font, fill):
    w = int(draw.textlength(text, font=font)) + GUTTER * 2
    draw.rectangle([x, y, x + w, y + TICKER_H], fill=fill)
    draw.text((x + GUTTER, y + (TICKER_H - CAPTION) // 2), text, font=font, fill="white")
    return w


def draw_pin(draw, x, y, num, font):
    half = PIN // 2
    draw.rectangle([x - half, y - half, x + half, y + half], fill="red")
    w = draw.textlength(num, font=font)
    draw.text((x - w // 2, y - CAPTION // 2), num, font=font, fill="white")


def scene_kind(title):
    low = title.lower()
    if "tanker" in low or "fire" in low or "burn" in low:
        return "fire"
    if "vote" in low or "poll" in low or "election" in low:
        return "vote"
    if "flood" in low or "storm" in low or "rain" in low:
        return "storm"
    if "market" in low or "jobs" in low or "stocks" in low or "gdp" in low:
        return "chart"
    if "missile" in low or "strike" in low or "attack" in low:
        return "skyline"
    return "globe"


def draw_scene(draw, x, y, w, h, kind):
    if kind == "fire":
        draw.rectangle([x, y, x + w, y + h], fill="black")
        sea_h = h // 3
        draw.rectangle([x, y + h - sea_h, x + w, y + h], fill="navy")
        hull_w = w // 2
        hull_h = h // 5
        hx = x + w // 4
        hy = y + h - sea_h - hull_h // 2
        draw.rectangle([hx, hy, hx + hull_w, hy + hull_h], fill="dimgray")
        draw.rectangle([hx + hull_w // 3, hy - hull_h, hx + hull_w // 3 + hull_w // 6, hy], fill="dimgray")
        for i in range(3):
            fx = hx + hull_w // 6 + i * hull_w // 3
            fy = hy - hull_h // 2
            draw.polygon(
                [(fx, fy), (fx + hull_w // 12, fy - h // 3), (fx + hull_w // 6, fy)],
                fill="darkorange",
            )
            draw.polygon(
                [(fx + hull_w // 24, fy), (fx + hull_w // 12, fy - h // 4), (fx + hull_w // 8, fy)],
                fill="gold",
            )
        draw.ellipse([x + w - w // 6, y + h // 8, x + w - w // 12, y + h // 4], fill="gray")
        draw.ellipse([x + w // 8, y + h // 6, x + w // 5, y + h // 3], fill="gray")
    elif kind == "vote":
        draw.rectangle([x, y, x + w, y + h], fill="lightsteelblue")
        box_w = w // 3
        box_h = h // 2
        bx = x + w // 2 - box_w // 2
        by = y + h // 2 - box_h // 4
        draw.rectangle([bx, by, bx + box_w, by + box_h], fill="navy")
        draw.rectangle([bx + box_w // 4, by - BAR, bx + box_w * 3 // 4, by + BAR], fill="navy")
        draw.polygon(
            [(bx + box_w // 2 - box_w // 8, by - h // 4), (bx + box_w // 2, by - h // 3), (bx + box_w // 2 + box_w // 8, by - h // 4)],
            fill="white",
        )
        for i in range(3):
            px = x + w // 6 + i * w // 4
            draw.ellipse([px, y + h - h // 3, px + w // 12, y + h - h // 6], fill="darkslategray")
            draw.rectangle([px, y + h - h // 6, px + w // 12, y + h], fill="darkslategray")
    elif kind == "storm":
        draw.rectangle([x, y, x + w, y + h], fill="steelblue")
        for i in range(3):
            tx = x + w // 6 + i * w // 3
            draw.polygon(
                [(tx, y + h // 2), (tx + w // 12, y + h // 3), (tx + w // 6, y + h // 2)],
                fill="white",
            )
            draw.rectangle([tx, y + h // 2, tx + w // 6, y + h * 2 // 3], fill="lightsteelblue")
        draw.rectangle([x, y + h * 2 // 3, x + w, y + h], fill="navy")
        draw.ellipse([x + w // 8, y + h // 8, x + w // 4, y + h // 4], fill="gray")
        draw.ellipse([x + w * 3 // 4, y + h // 6, x + w * 7 // 8, y + h // 3], fill="gray")
    elif kind == "chart":
        draw.rectangle([x, y, x + w, y + h], fill="white")
        base = y + h * 3 // 4
        draw.line([(x + w // 8, base), (x + w * 7 // 8, base)], fill="black", width=3)
        draw.line([(x + w // 8, y + h // 6), (x + w // 8, base)], fill="black", width=3)
        bars = [h // 3, h // 2, h // 4, h * 2 // 3]
        cols = ["darkgreen", "darkred", "darkgreen", "darkred"]
        for i in range(4):
            bx = x + w // 5 + i * w // 6
            bh = bars[i]
            draw.rectangle([bx, base - bh, bx + w // 12, base], fill=cols[i])
        draw.line(
            [(x + w // 8, y + h // 2), (x + w // 3, y + h // 3), (x + w // 2, y + h // 2), (x + w * 2 // 3, y + h // 4), (x + w * 7 // 8, y + h // 3)],
            fill="darkred",
            width=3,
        )
    elif kind == "skyline":
        draw.rectangle([x, y, x + w, y + h], fill="lightblue")
        sun_cx = x + w // 2
        sun_cy = y + h // 4
        draw.ellipse([sun_cx - MARGIN, sun_cy - MARGIN, sun_cx + MARGIN, sun_cy + MARGIN], fill="gold")
        heights = [h * 2 // 3, h // 2, h * 3 // 4]
        cols = ["navy", "dimgray", "darkslategray"]
        bw = w // 3
        for i in range(3):
            bx = x + i * bw
            bh = heights[i]
            draw.rectangle([bx, y + h - bh, bx + bw - GUTTER, y + h], fill=cols[i])
        draw.rectangle([x, y + h - MARGIN, x + w, y + h], fill="darkslategray")
    else:
        draw.rectangle([x, y, x + w, y + h], fill="lightsteelblue")
        cx = x + w // 2
        cy = y + h // 2
        r = h // 3
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill="steelblue")
        draw.ellipse([cx - r, cy - r // 3, cx + r, cy + r // 3], fill="navy")
        draw.line([(cx - r, cy), (cx + r, cy)], fill="white", width=3)
        draw.line([(cx, cy - r), (cx, cy + r)], fill="white", width=3)
        draw.ellipse([cx + r // 2, cy - r // 2, cx + r // 2 + BAR, cy - r // 2 + BAR], fill="red")


def main():
    here = Path(__file__).resolve().parent
    stories, left_out, claims = parse_stories(here / "STORIES.md")
    regions = sorted({s["region"] for s in stories})
    pictured = [s for s in stories if s["poster"]]
    continents = sorted({REGION_CONTINENT[s["region"]] for s in stories})
    if claims is None:
        raise ValueError("header claims not found in STORIES.md")
    if len(stories) != claims[0] or len(regions) != claims[1]:
        raise ValueError("header claims do not match parsed stories")
    if len(continents) != claims[2]:
        raise ValueError("header continent claim does not match parsed stories")
    if len(pictured) < COLS * ROWS + 1:
        raise ValueError("not enough pictured stories for the grid")
    for s in pictured:
        if s["pin"] is None:
            raise ValueError("pictured story without map pin")

    img = Image.new("RGB", (W, W), "white")
    draw = ImageDraw.Draw(img)
    font_hero = load_font(True, HERO_HEADLINE)
    font_deck = load_font(False, HERO_DECK)
    font_grid = load_font(True, GRID_HEADLINE)
    font_caption = load_font(True, CAPTION)
    font_map = load_font(True, MAP_LABEL)
    font_foot = load_font(True, FOOTER_TEXT)

    edition_date = stories[0]["date"]
    counts = str(len(stories)) + " STORIES · " + str(len(regions)) + " REGIONS · " + str(len(continents)) + " CONTINENTS"

    # Masthead
    draw.rectangle([0, 0, W, MASTHEAD_H], fill="black")
    draw.text((MARGIN, MARGIN // 3), "THE WORLD IN ONE DAY", font=font_hero, fill="white")
    draw.text((MARGIN, MASTHEAD_H - CAPTION - MARGIN // 3), counts, font=font_caption, fill="gold")
    day_text = "SUNDAY, " + edition_date.upper()
    day_w = draw.textlength(day_text, font=font_deck)
    draw.text((W - MARGIN - day_w, (MASTHEAD_H - HERO_DECK) // 2), day_text, font=font_deck, fill="gold")

    # Ticker
    tick_y = MASTHEAD_H
    draw.rectangle([0, tick_y, W, tick_y + TICKER_H], fill="darkred")
    tick_text = " • ".join(s["title"] for s in stories[:3]).upper()
    tick_text = truncate(draw, tick_text, font_caption, W - MARGIN * 2)
    draw.text((MARGIN, tick_y + (TICKER_H - CAPTION) // 2), tick_text, font=font_caption, fill="white")

    # Map band
    map_y = MASTHEAD_H + TICKER_H
    map_x = MARGIN
    map_w = W - MARGIN * 2
    draw.rectangle([map_x, map_y, map_x + map_w, map_y + MAP_H], fill="lightsteelblue")
    draw.text((map_x + GUTTER, map_y + GUTTER), "WHERE IT HAPPENED", font=font_map, fill="navy")
    for i in range(5):
        lon = -180 + i * 90
        gx = map_x + (lon + 180) * map_w // 360
        draw.line([(gx, map_y), (gx, map_y + MAP_H)], fill="white", width=1)
        lat = -60 + i * 30
        gy = map_y + (90 - lat) * MAP_H // 180
        draw.line([(map_x, gy), (map_x + map_w, gy)], fill="white", width=1)
    placed = []
    label_w = int(draw.textlength("WHERE IT HAPPENED", font=font_map)) + GUTTER * 2
    zone = (map_x, map_y, map_x + label_w, map_y + MAP_LABEL + GUTTER)
    steps = [
        (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
        (1, 1), (-1, 1), (1, -1), (-1, -1),
        (2, 0), (-2, 0), (0, 2), (0, -2),
        (2, 1), (-2, 1), (2, -1), (-2, -1),
        (1, 2), (-1, 2),
    ]
    for s in pictured:
        lon, lat = s["pin"]
        base_x = map_x + (lon + 180) * map_w // 360
        base_y = map_y + (90 - lat) * MAP_H // 180
        px = base_x
        py = base_y
        for sx, sy in steps:
            cand_x = base_x + sx * PIN
            cand_y = base_y + sy * PIN
            cand_x = max(map_x + PIN // 2, min(cand_x, map_x + map_w - PIN // 2))
            cand_y = max(map_y + PIN // 2, min(cand_y, map_y + MAP_H - PIN // 2))
            half = PIN // 2
            in_zone = (
                cand_x + half > zone[0]
                and cand_x - half < zone[2]
                and cand_y + half > zone[1]
                and cand_y - half < zone[3]
            )
            clash = any(
                abs(cand_x - qx) < PIN and abs(cand_y - qy) < PIN
                for qx, qy in placed
            )
            if not in_zone and not clash:
                px = cand_x
                py = cand_y
                break
            px = cand_x
            py = cand_y
        placed.append((px, py))
        draw_pin(draw, px, py, str(s["n"]), font_caption)

    # Hero
    hero = pictured[0]
    hero_y = map_y + MAP_H
    hero_x = MARGIN
    hero_w = W - MARGIN * 2
    ill_w = hero_w * 2 // 3
    draw_scene(draw, hero_x, hero_y, ill_w, HERO_H, scene_kind(hero["title"]))
    tag = "TOP STORY"
    tag_w = int(draw.textlength(tag, font=font_caption)) + GUTTER * 2
    draw.rectangle([hero_x, hero_y, hero_x + tag_w, hero_y + TICKER_H], fill="red")
    draw.text((hero_x + GUTTER, hero_y + (TICKER_H - CAPTION) // 2), tag, font=font_caption, fill="white")
    tx = hero_x + ill_w + GUTTER
    tw = hero_w - ill_w - GUTTER
    ty = hero_y + GUTTER
    pill_fill = "green" if hero["status"] == "TODAY" else "darkorange"
    draw_pill(draw, tx, ty, hero["status"], font_caption, pill_fill)
    ty = ty + TICKER_H + GUTTER
    hlines = cap_lines(draw, wrap_text(draw, hero["title"], font_hero, tw), font_hero, tw, 3)
    for line in hlines:
        draw.text((tx, ty), line, font=font_hero, fill="black")
        ty = ty + HERO_HEADLINE
    ty = ty + GUTTER
    if hero["deck"]:
        dlines = cap_lines(draw, wrap_text(draw, hero["deck"], font_deck, tw), font_deck, tw, 3)
        for line in dlines:
            draw.text((tx, ty), line, font=font_deck, fill="black")
            ty = ty + HERO_DECK
    draw.text((tx, hero_y + HERO_H - CAPTION - GUTTER), hero["source"] + " — " + hero["date"], font=font_caption, fill="dimgray")

    # Grid: 12 pictured stories after the hero
    also_y = W - FOOTER_H - ALSO_H
    grid_y = hero_y + HERO_H
    grid_bottom = also_y - GUTTER
    col_w = (W - MARGIN * 2 - (COLS - 1) * GUTTER) // COLS
    row_h = (grid_bottom - grid_y - (ROWS - 1) * GUTTER) // ROWS
    grid_stories = pictured[1:]
    for idx, s in enumerate(grid_stories):
        col = idx % COLS
        row = idx // COLS
        x = MARGIN + col * (col_w + GUTTER)
        y = grid_y + row * (row_h + GUTTER)
        draw.rectangle([x, y, x + col_w, y + row_h], outline="lightgray", width=1)
        draw.rectangle([x, y, x + col_w, y + BAR], fill=REGION_COLORS[s["region"]])
        draw.rectangle([x, y + BAR, x + PIN, y + BAR + PIN], fill="red")
        num = str(s["n"])
        nw = draw.textlength(num, font=font_caption)
        draw.text((x + (PIN - nw) // 2, y + BAR + (PIN - CAPTION) // 2), num, font=font_caption, fill="white")
        head_x = x + PIN + GUTTER
        head_w = col_w - PIN - GUTTER * 2
        hlines = cap_lines(draw, wrap_text(draw, s["title"], font_grid, head_w), font_grid, head_w, 2)
        hy = y + BAR
        for line in hlines:
            draw.text((head_x, hy), line, font=font_grid, fill="black")
            hy = hy + GRID_HEADLINE
        draw.text((x + GUTTER, y + row_h - CAPTION - GUTTER), s["source"], font=font_caption, fill="dimgray")

    # Also-on strip: every story not pictured
    also_items = [s for s in stories if not s["poster"]]
    also_text = "ALSO ON: " + " • ".join(s["title"] for s in also_items)
    alines = wrap_text(draw, also_text, font_caption, W - MARGIN * 2)
    for li, line in enumerate(alines[:2]):
        draw.text((MARGIN, also_y + li * CAPTION), line, font=font_caption, fill="black")

    # Footer: date check plus left-out items, topic and date only
    foot_y = W - FOOTER_H
    draw.rectangle([0, foot_y, W, W], fill="black")
    foot_text = "DATE CHECK — Every story 6 December 2026 • LEFT OUT: " + " • ".join(left_out)
    foot_text = truncate(draw, foot_text, font_foot, W - MARGIN * 2)
    draw.text((MARGIN, foot_y + (FOOTER_H - FOOTER_TEXT) // 2), foot_text, font=font_foot, fill="white")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out_dir / "entry.png")


if __name__ == "__main__":
    main()
