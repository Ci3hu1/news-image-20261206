"""Tests for news-image-20261206 v5. Run: python3 -m unittest discover -s tests -v"""

import ast
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STORIES = REPO / "STORIES.md"
RENDER = REPO / "render_poster.py"
MAIN = REPO / "main.py"
ENTRY = REPO / "entry.png"

NUM_RE = re.compile(r"\d[\d,\.]*\s*(?:bn|m|k|%|/)?\d*")


def read_text(path):
    return path.read_text(encoding="utf-8")


def squish(text):
    text = re.sub(r"\d{1,2}:\d{2}", "", text)
    return text.lower().replace(" ", "").replace(",", "").replace("$", "").replace("\u20ac", "").replace("\u00a3", "")


def code_literals(path):
    """Short string literals from a file, skipping docstrings."""
    src = read_text(path)
    tree = ast.parse(src)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            val = node.value
            if len(val) <= 80 and val.strip():
                found.append(val)
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
        doc = tree.body[0].value.value
        if doc in found:
            found.remove(doc)
    return found


class TestStories(unittest.TestCase):
    def test_story_table_counts(self):
        text = read_text(STORIES)
        headings = re.findall(r"^### \d+\. ", text, re.M)
        self.assertEqual(len(headings), 30, "expected 30 story headings")
        regions = set(re.findall(r"^### \d+\. .*? \u2014 (.*?) \u2014 ", text, re.M))
        self.assertEqual(len(regions), 7, f"expected 7 regions, got {regions}")
        self.assertIn("30 stories, 7 regions, 6 continents, 30 pictured", text)
        self.assertIn("11 qualifiers", text)
        self.assertIn("Regions: Mideast 6, Europe 16, Africa 3, Asia-Pacific 2", text)
        posters = re.findall(r"^Poster: ", text, re.M)
        self.assertEqual(len(posters), 30, "expected 30 Poster lines")

    def test_all_stories_dated_edition_day(self):
        text = read_text(STORIES)
        for m in re.finditer(r"^### .*?, (.*)$", text, re.M):
            self.assertIn("6 December 2026", m.group(1), f"story not dated 6 December 2026: {m.group(0)}")

    def test_no_one_detail_section(self):
        self.assertNotIn("## One detail", read_text(STORIES))

    def test_left_out_present(self):
        text = read_text(STORIES)
        self.assertIn("## Left Out", text)
        self.assertIn("Fort Hood execution", text)
        left_out = text.split("## Left Out", 1)[1].split("## Date check", 1)[0]
        items = re.findall(r"^- ", left_out, re.M)
        self.assertEqual(len(items), 9, f"expected 9 left-out items, got {len(items)}")

    def test_no_out_of_range_dates_in_bodies(self):
        # The v2 judge warned on date mentions outside 22 Nov - 6 Dec 2026
        # inside story bodies (context / forward references).
        text = read_text(STORIES)
        months = ("January|February|March|April|May|June|July|August|September|October|November|December")
        for m in re.finditer(r"(\d{1,2})\s+(" + months + r")(?:\s+(\d{4}))?", text):
            day, mon, year = int(m.group(1)), m.group(2), m.group(3)
            if year is None:
                continue
            if year != "2026":
                self.fail(f"out-of-range year in body: {m.group(0)!r}")
            if mon == "December" and day > 6:
                self.fail(f"out-of-range December date in body: {m.group(0)!r}")
            if mon in ("January", "February", "March", "April", "May", "June",
                       "July", "August", "September", "October"):
                self.fail(f"out-of-range month in body: {m.group(0)!r}")


class TestNumbersGate(unittest.TestCase):
    def test_every_code_number_is_in_stories(self):
        record = squish(read_text(STORIES))
        bad = []
        for path in (RENDER, MAIN):
            for lit in code_literals(path):
                if re.search(r"\.(png|jpe?g|webp|py|md|tar\.gz|json)\b", lit, re.IGNORECASE):
                    continue
                lit = re.sub(r"\d{1,2}:\d{2}(:\d{2})?", " ", lit)
                for tok in NUM_RE.findall(lit):
                    key = squish(tok)
                    if key and key not in record:
                        bad.append(f"{path.name}: {lit!r} -> token {tok!r}")
        self.assertEqual(bad, [], "\n".join(bad))

    def test_edition_date_literal_in_code(self):
        self.assertIn("06 December 2026", read_text(RENDER))
        self.assertIn("06 December 2026", read_text(MAIN))


class TestV5Structure(unittest.TestCase):
    def test_twelve_numbered_scenes_and_pins(self):
        src = read_text(RENDER)
        self.assertIn('"WHY IT MATTERS"', src)
        self.assertIn('"DAY IN UTC"', src)
        self.assertIn("MIDEAST 6", src)
        self.assertIn("DATE CHECK", src)
        sys.path.insert(0, str(REPO))
        import render_poster
        self.assertEqual(len(render_poster.SCENES), 12, "expected 12 featured scenes")
        numbers = sorted(s for s, *_ in render_poster.SCENES)
        self.assertEqual(len(set(numbers)), 12, "scene story numbers must be unique")
        for num in numbers:
            self.assertIn(f"### {num}. ", read_text(STORIES), f"scene {num} has no story heading")
        self.assertEqual(len(render_poster.MAIN_PINS) + len(render_poster.INSET_PINS), 30,
                         "map pins must cover all 30 stories")
        inset_numbers = sorted(n for n, *_ in render_poster.INSET_PINS)
        self.assertEqual(len(inset_numbers), 16, "expected 16 Europe inset pins")
        self.assertIn(30, inset_numbers, "Gukesh (30) must be pinned in the Europe inset")

    def test_timeline_hours_from_stories(self):
        # Every timeline hour must trace to a time printed in STORIES.md.
        text = read_text(STORIES)
        self.assertIn("08:00", text, "Cyprus polls open time missing from STORIES.md")
        self.assertIn("18:00", text, "Cyprus polls close time missing from STORIES.md")
        self.assertIn("15:00 CET", text, "Gukesh start time missing from STORIES.md")
        sys.path.insert(0, str(REPO))
        import render_poster
        self.assertEqual(len(render_poster.TIMELINE), 3, "expected 3 timeline events")
        hours = sorted(h for h, *_ in render_poster.TIMELINE)
        self.assertEqual(hours, [6, 14, 16], f"unexpected timeline hours: {hours}")

    def test_stats_strip_present(self):
        sys.path.insert(0, str(REPO))
        import render_poster
        self.assertEqual(len(render_poster.STATS), 4, "expected 4 stats cells")
        tops = [top for top, _, _ in render_poster.STATS]
        self.assertIn("30 STORIES", tops)
        self.assertIn("GUKESH 5.5-3.5", tops)
        self.assertIn("KOREA 103.5 MM", tops)
        self.assertIn("1.15M VOTERS", tops)


class TestMainStdlibOnly(unittest.TestCase):
    def test_main_imports_stdlib_only(self):
        tree = ast.parse(read_text(MAIN))
        allowed = {"os", "shutil", "sys", "pathlib"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], allowed, f"non-stdlib import: {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                self.assertIn((node.module or "").split(".")[0], allowed, f"non-stdlib import: {node.module}")

    def test_main_copies_entry(self):
        tmp = Path("/tmp/ni06v5-main-test-out")
        if tmp.exists():
            shutil.rmtree(tmp)
        env = dict(os.environ)
        env["MAKEFUN_OUTPUT_DIR"] = str(tmp)
        proc = subprocess.run([sys.executable, str(MAIN)], env=env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = tmp / "entry.png"
        self.assertTrue(out.exists())
        self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(),
                         hashlib.sha256(ENTRY.read_bytes()).hexdigest())


class TestRender(unittest.TestCase):
    def test_render_deterministic_in_memory(self):
        # Render twice in memory and compare bytes. The suite must NOT
        # overwrite entry.png in place (v2's test did, dirtying the tree).
        sys.path.insert(0, str(REPO))
        import render_poster
        digests = []
        for _ in range(2):
            buf = io.BytesIO()
            render_poster.render().save(buf, format="PNG")
            digests.append(hashlib.sha256(buf.getvalue()).hexdigest())
        self.assertEqual(digests[0], digests[1], "render is not deterministic")
        self.assertEqual(digests[0], hashlib.sha256(ENTRY.read_bytes()).hexdigest(),
                         "in-memory render differs from shipped entry.png")

    def test_size_format(self):
        from PIL import Image
        img = Image.open(ENTRY)
        self.assertEqual(img.size, (1024, 1024))
        self.assertLessEqual(ENTRY.stat().st_size, 1024 * 1024,
                             f"entry.png too big: {ENTRY.stat().st_size} bytes")

    def test_300px_laplacian(self):
        from PIL import Image, ImageFilter
        img = Image.open(ENTRY).convert("L").resize((300, 300), Image.LANCZOS)
        lap = img.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], 1, 0))
        px = list(lap.getdata())
        mean = sum(px) / len(px)
        var = sum((v - mean) ** 2 for v in px) / len(px)
        self.assertGreater(var, 1200, f"300px Laplacian variance too low: {var:.1f}")


class TestHeadingsAndTags(unittest.TestCase):
    def test_every_heading_parses_cleanly(self):
        # Each heading must carry a number, a title, a region, a status
        # and a source, in that order, and numbers must run 1..30.
        text = read_text(STORIES)
        pat = re.compile(
            r"^### (\d+)\. (.+?) \u2014 (.+?) \u2014 (CONFIRMED|CLAIM) \u2014 "
            r"(.+?), 6 December 2026$",
            re.M,
        )
        rows = pat.findall(text)
        self.assertEqual(len(rows), 30, f"expected 30 parseable headings, got {len(rows)}")
        nums = sorted(int(r[0]) for r in rows)
        self.assertEqual(nums, list(range(1, 31)), "story numbers must run 1..30")
        regions = {r[2] for r in rows}
        self.assertEqual(regions, {"Mideast", "Africa", "Asia-Pacific", "Europe",
                                   "N. America", "LatAm", "Oceania"})
        for num, title, region, status, source in rows:
            self.assertTrue(title.strip(), f"story {num} has an empty title")
            self.assertTrue(source.strip(), f"story {num} has an empty source")

    def test_timeline_hours_are_valid_utc_hours(self):
        # Every timeline event must sit on a real UTC hour of the day,
        # and its label must name something the stories actually cover.
        sys.path.insert(0, str(REPO))
        import render_poster
        text = read_text(STORIES)
        self.assertTrue(render_poster.TIMELINE, "timeline must not be empty")
        for hour, label, side, _dx in render_poster.TIMELINE:
            self.assertIsInstance(hour, int)
            self.assertGreaterEqual(hour, 0, f"timeline hour {hour} is below 0")
            self.assertLessEqual(hour, 23, f"timeline hour {hour} is above 23")
            self.assertIn(side, ("above", "below"))
            key = label.split()[0].title()
            self.assertIn(key, text, f"timeline label {label!r} has no story behind it")

    def test_every_featured_card_carries_a_verification_tag(self):
        # No featured card may ship without a verification tag and a
        # source, and the source must be one the stories cite.
        sys.path.insert(0, str(REPO))
        import render_poster
        text = read_text(STORIES)
        lowered = text.lower()
        allowed_tags = {"VERIFIED", "REPORTED SUNDAY"}
        self.assertEqual(len(render_poster.SCENES), 12)
        for num, line, tag, source, _icon, _col in render_poster.SCENES:
            self.assertIn(tag, allowed_tags, f"scene {num} has an unknown tag {tag!r}")
            self.assertTrue(source.strip(), f"scene {num} has no source")
            self.assertIn(source.lower(), lowered,
                          f"scene {num} source {source!r} is not cited in STORIES.md")
            self.assertIn(f"### {num}. ", text, f"scene {num} has no story heading")


if __name__ == "__main__":
    unittest.main()
