"""Tests for News Image 20261206 v1.

render_poster.py is the build-time PIL renderer. main.py is the
stdlib-only entrypoint: it only copies the pre-rendered entry.png, so
it is also exercised under a stdlib-only interpreter with no
site-packages on its path.
"""
import ast
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import render_poster as poster

# sha256 of the shipped entry.png; refreshed after every re-render.
ENTRY_SHA = "a69347d38df727d6b3e33367414f8f84fc99a2143a5fcc14c15d3a48619159f2"


def _render(out_dir):
    os.environ["MAKEFUN_OUTPUT_DIR"] = str(out_dir)
    poster.main()
    return Path(out_dir) / "entry.png"


def test_story_table():
    stories, left_out, claims = poster.parse_stories(ROOT / "STORIES.md")
    assert len(stories) == 16
    assert len({s["region"] for s in stories}) == 6
    pictured = [s for s in stories if s["poster"]]
    assert len(pictured) == 13
    assert claims == (16, 6, 5)
    assert all(s["date"] == "6 December 2026" for s in stories)
    assert all(s["pin"] is not None for s in pictured)
    assert len(left_out) >= 6
    assert "## One detail" not in (ROOT / "STORIES.md").read_text()


def test_no_hex_colours():
    for name in ("main.py", "render_poster.py"):
        src = (ROOT / name).read_text()
        assert re.search(r"#[0-9a-fA-F]{6}", src) is None, name


def test_every_code_number_is_in_stories():
    text = (ROOT / "STORIES.md").read_text()
    for name in ("main.py", "render_poster.py", "tests/test_main.py"):
        tree = ast.parse((ROOT / name).read_text())
        missing = []
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, (int, float))
                and not isinstance(node.value, bool)
            ):
                token = str(node.value)
                if token not in text:
                    missing.append(token)
        assert not missing, name + " numbers missing from STORIES.md: " + str(
            sorted(set(missing))
        )


def test_main_uses_stdlib_only():
    tree = ast.parse((ROOT / "main.py").read_text())
    allowed = {"os", "shutil", "sys", "pathlib"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.split(".")[0] in allowed, alias.name
        elif isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] in allowed, node.module


def _run_main_clean(out_dir, with_env=True):
    env = {"PATH": "/usr/bin:/bin"}
    if with_env:
        env["MAKEFUN_OUTPUT_DIR"] = str(out_dir)
    return subprocess.run(
        [sys.executable, "-S", str(ROOT / "main.py")],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_main_copies_poster_with_env():
    out_dir = Path(tempfile.mkdtemp())
    result = _run_main_clean(out_dir)
    assert result.returncode == 0, result.stderr
    out = out_dir / "entry.png"
    assert out.is_file()
    assert hashlib.sha256(out.read_bytes()).hexdigest() == ENTRY_SHA
    assert out.read_bytes() == (ROOT / "entry.png").read_bytes()


def test_main_copies_poster_twice_identical():
    first = Path(tempfile.mkdtemp())
    second = Path(tempfile.mkdtemp())
    r0 = _run_main_clean(first)
    r1 = _run_main_clean(second)
    assert r0.returncode == 0, r0.stderr
    assert r1.returncode == 0, r1.stderr
    assert (first / "entry.png").read_bytes() == (second / "entry.png").read_bytes()


def test_render_is_deterministic():
    first = Path(tempfile.mkdtemp())
    second = Path(tempfile.mkdtemp())
    p0 = _render(first)
    p1 = _render(second)
    assert p0.read_bytes() == p1.read_bytes()


def test_poster_size_and_format():
    out_dir = Path(tempfile.mkdtemp())
    path = _render(out_dir)
    assert path.stat().st_size <= 1048576
    with Image.open(path) as im:
        assert im.size == (1024, 1024)


def _laplacian_variance(gray):
    kernel = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=float)
    padded = np.pad(gray, 1, mode="edge")
    out = np.zeros_like(gray, dtype=float)
    for di in range(3):
        for dj in range(3):
            out += kernel[di, dj] * padded[di:di + gray.shape[0], dj:dj + gray.shape[1]]
    return float(out.var())


def test_readable_at_300px():
    out_dir = Path(tempfile.mkdtemp())
    path = _render(out_dir)
    with Image.open(path) as im:
        small = im.convert("L").resize((300, 300))
    gray = np.asarray(small, dtype=float)
    assert _laplacian_variance(gray) > 1200


def run_all():
    tests = [
        test_story_table,
        test_no_hex_colours,
        test_every_code_number_is_in_stories,
        test_main_uses_stdlib_only,
        test_main_copies_poster_with_env,
        test_main_copies_poster_twice_identical,
        test_render_is_deterministic,
        test_poster_size_and_format,
        test_readable_at_300px,
    ]
    for t in tests:
        t()
        print("PASS " + t.__name__)
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    run_all()
