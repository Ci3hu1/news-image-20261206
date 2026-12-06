# News Image 20261206 v5 — entrypoint (stdlib only)
# 06 December 2026
"""Copy the pre-rendered poster into the grading output directory.

The poster itself is rendered at build time by render_poster.py and
shipped in this repository as entry.png. This entrypoint uses only the
Python standard library so it runs in the grading sandbox.
"""

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"


def main():
    target = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_dir = Path(target)
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, out_dir / "entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
