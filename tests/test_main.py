"""Tests for news-image-20261206 v2. Run: python3 -m unittest discover -s tests -v"""

import ast
import hashlib
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STORIES = REPO / "STORIES.md"
RENDER = REPO / "render_poster.py"
MAIN = REPO / "main.py"
ENTRY = REPO / "entry.png"

TOKEN_RE = re.compile(r"\d[\d,\.]*\s*(?:bn|m|k|%|/)?\d*")


def read_text(path):
    return path.read_text(encoding="utf-8")


def normalize(text):
    text = re.sub(r"\d{1,2}:\d{2}", "", text)
    return text.lower().replace(" ", "").replace(",", "").replace("$", "").replace("\u20ac", "").replace("\u00a3", "")


def string_literals(path):
    """Short string literals from a file, skipping docstrings."""
    src = read_text(path)
    tree = ast.parse(src)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            val = node.value
            if len(val) <= 80 and val.strip():
                found.append(val)
    # Drop the module docstring if present.
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
        doc = tree.body[0].value.value
        if doc in found:
            found.remove(doc)
    return found


class TestStories(unittest.TestCase):
    def test_story_table_counts(self):
        text = read_text(STORIES)
        headings = re.findall(r"^### \d+\. ", text, re.M)
        self.assertEqual(len(headings), 29, "expected 29 story headings")
        regions = set(re.findall(r"^### \d+\. .*? \u2014 (.*?) \u2014 ", text, re.M))
        self.assertEqual(len(regions), 7, f"expected 7 regions, got {regions}")
        self.assertIn("29 stories, 7 regions, 6 continents, 29 pictured", text)
        posters = re.findall(r"^Poster: ", text, re.M)
        self.assertEqual(len(posters), 29, "expected 29 Poster lines")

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


class TestNumbersGate(unittest.TestCase):
    def test_every_code_number_is_in_stories(self):
        stories_norm = normalize(read_text(STORIES))
        bad = []
        for path in (RENDER, MAIN):
            for lit in string_literals(path):
                for tok in TOKEN_RE.findall(lit):
                    norm_tok = normalize(tok)
                    if norm_tok and norm_tok not in stories_norm:
                        bad.append(f"{path.name}: {lit!r} -> token {tok!r}")
        self.assertEqual(bad, [], "\n".join(bad))

    def test_edition_date_literal_in_code(self):
        self.assertIn("06 December 2026", read_text(RENDER))
        self.assertIn("06 December 2026", read_text(MAIN))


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
        tmp = Path("/tmp/ni06-main-test-out")
        if tmp.exists():
            import shutil as _sh
            _sh.rmtree(tmp)
        env = dict(os.environ)
        env["MAKEFUN_OUTPUT_DIR"] = str(tmp)
        proc = subprocess.run([sys.executable, str(MAIN)], env=env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = tmp / "entry.png"
        self.assertTrue(out.exists())
        self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(),
                         hashlib.sha256(ENTRY.read_bytes()).hexdigest())


class TestRender(unittest.TestCase):
    def test_render_deterministic(self):
        def run_render():
            proc = subprocess.run([sys.executable, str(RENDER)], cwd=str(REPO),
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return hashlib.sha256(ENTRY.read_bytes()).hexdigest()
        first = run_render()
        second = run_render()
        self.assertEqual(first, second, "render is not deterministic")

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


if __name__ == "__main__":
    unittest.main()
