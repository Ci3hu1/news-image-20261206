"""Tests for the News Image 20261206 v5 poster (fresh rewrite)."""

import ast
import hashlib
import io
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import render_poster

STORIES = (REPO / "STORIES.md").read_text(encoding="utf-8")
ENTRY = REPO / "entry.png"
MAIN = REPO / "main.py"
RENDERER = REPO / "render_poster.py"

NUMBER_RE = re.compile(r"\d[\d,\.]*\s*(?:bn|m|k|%|/)?\d*")
TIME_RE = re.compile(r"\b\d{1,2}:\d{2}\b")


def _normalise(text):
    return re.sub(r"[\s,$€£]+", "", text.lower())


def _string_literals(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            found.append(node.value)
    return found


class TestEntryFile(unittest.TestCase):
    def test_entry_exists_and_fits_caps(self):
        self.assertTrue(ENTRY.exists())
        self.assertLessEqual(ENTRY.stat().st_size, 1048576)
        with Image.open(ENTRY) as img:
            self.assertEqual(img.size, (1024, 1024))
            self.assertEqual(img.format, "PNG")


class TestDeterminism(unittest.TestCase):
    def test_render_twice_in_memory_matches_shipped(self):
        digests = []
        for _ in range(2):
            buf = io.BytesIO()
            render_poster.render_entry().save(buf, format="PNG")
            digests.append(hashlib.sha256(buf.getvalue()).hexdigest())
        self.assertEqual(digests[0], digests[1])
        shipped = hashlib.sha256(ENTRY.read_bytes()).hexdigest()
        self.assertEqual(digests[0], shipped)


class TestMainEntrypoint(unittest.TestCase):
    def test_main_imports_stdlib_only(self):
        tree = ast.parse(MAIN.read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        allowed = set(sys.stdlib_module_names)
        self.assertTrue(imported <= allowed, imported - allowed)

    def test_main_copies_entry_byte_identical(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            env = {"MAKEFUN_OUTPUT_DIR": tmp, "PATH": os.environ.get("PATH", "")}
            result = subprocess.run(
                [sys.executable, "-S", str(MAIN)],
                env=env, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            out = Path(tmp) / "entry.png"
            self.assertTrue(out.exists())
            self.assertEqual(out.read_bytes(), ENTRY.read_bytes())


class TestNumbersAndDates(unittest.TestCase):
    def test_numbers_consistent_with_stories(self):
        normalised = _normalise(STORIES)
        for path in (RENDERER, MAIN):
            for literal in _string_literals(path):
                if len(literal) > 80 or "http" in literal:
                    continue
                cleaned = TIME_RE.sub("", literal)
                for token in NUMBER_RE.findall(cleaned):
                    token = _normalise(token)
                    if token:
                        self.assertIn(token, normalised, (path, literal, token))

    def test_edition_date_literal_present(self):
        for path in (RENDERER, MAIN):
            self.assertIn("06 December 2026", Path(path).read_text(encoding="utf-8"))

    def test_story_headings_all_dated_today(self):
        headings = [ln for ln in STORIES.splitlines() if ln.startswith("### ")]
        self.assertEqual(len(headings), 30)
        for heading in headings:
            self.assertIn("6 December 2026", heading)

    def test_no_stale_dates_in_story_bodies(self):
        start = STORIES.index("### 1.")
        bodies = STORIES[start:].split("## Left Out")[0]
        self.assertNotIn("4 December", bodies)
        self.assertNotIn("5 December", bodies)

    def test_story_region_counts(self):
        headings = [ln for ln in STORIES.splitlines() if ln.startswith("### ")]
        regions = {ln.split(" — ")[1] for ln in headings}
        self.assertEqual(len(regions), 7)
        self.assertIn("30 stories", STORIES)
        self.assertIn("7 regions", STORIES)


class TestContent(unittest.TestCase):
    def test_twelve_cards_numbered_and_tagged(self):
        self.assertEqual(len(render_poster.CARDS), 12)
        numbers = sorted(c[0] for c in render_poster.CARDS)
        self.assertEqual(numbers, [2, 6, 7, 8, 9, 12, 13, 15, 20, 27, 29, 30])
        for number, headline, deck, tag, source, region in render_poster.CARDS:
            self.assertIn(tag, ("VERIFIED", "REPORTED SUNDAY", "CLAIM"))
            self.assertTrue(source)
            self.assertIn(region, render_poster.REGION_COLOURS)

    def test_headlines_and_decks_fit_one_line(self):
        headline_font = ImageFont.truetype(render_poster.BOLD_PATH, 24)
        deck_font = ImageFont.truetype(render_poster.BOLD_PATH, 20)
        for number, headline, deck, tag, source, region in render_poster.CARDS:
            self.assertLessEqual(headline_font.getlength(headline), 218, headline)
            self.assertLessEqual(deck_font.getlength(deck), 218, deck)

    def test_timeline_hours_are_utc(self):
        for hour, label in render_poster.TIMELINE:
            self.assertIsInstance(hour, int)
            self.assertGreaterEqual(hour, 0)
            self.assertLessEqual(hour, 24)
            self.assertNotIn("WIB", label)
            self.assertEqual(label.split()[0], "%02d:00" % hour)

    def test_no_placeholders(self):
        for path in (RENDERER, MAIN):
            text = Path(path).read_text(encoding="utf-8")
            self.assertNotIn("TODO", text)
            self.assertNotIn("FIXME", text)
            self.assertNotIn("lorem", text.lower())


class TestLegibility(unittest.TestCase):
    def test_300px_sharpness(self):
        with Image.open(ENTRY) as img:
            small = img.convert("L").resize((300, 300), Image.LANCZOS)
            small = small.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
            lap = small.filter(
                ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], 1, 0)
            )
            pixels = list(lap.getdata())
            mean = sum(pixels) / len(pixels)
            variance = sum((p - mean) ** 2 for p in pixels) / len(pixels)
        self.assertGreater(variance, 1200)


if __name__ == "__main__":
    unittest.main()
