"""News Image 20261206 v1 — stdlib-only entrypoint.

The grader runs Python 3.13 with the standard library only and no
network, so this file imports nothing beyond the standard library and
does no rendering at all. The poster was drawn at build time by
render_poster.py and ships in this repository as entry.png; this
program only places a copy of it where the grader collects output,
under the name entry.png. Copying a fixed file means two runs write
identical bytes: nothing here reads a clock, the network, or any
randomness.
"""

# Edition date: 6 December 2026 — the masthead draws "6 December 2026".

import os
import shutil
import sys
from pathlib import Path

SHIPPED_POSTER = "entry.png"


def _output_dir():
    """Directory the grader collects output from."""
    for var in ("MAKEFUN_OUTPUT_DIR", "MAKEFUN_OUTPUT"):
        value = os.environ.get(var)
        if value:
            return Path(value)
    fallback = Path("/output")
    try:
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback
    except OSError:
        local = Path(__file__).resolve().parent / "output"
        local.mkdir(parents=True, exist_ok=True)
        return local


def _copy_poster():
    here = Path(__file__).resolve().parent
    poster = here / SHIPPED_POSTER
    if not poster.is_file():
        print("shipped poster missing: " + str(poster), file=sys.stderr)
        raise SystemExit("shipped poster missing")
    dest_dir = _output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / SHIPPED_POSTER
    shutil.copyfile(poster, dest)
    # The grader reads the output as another user, so the copy must
    # stay world-readable whatever umask the run inherits.
    os.chmod(dest, 0o644)


if __name__ == "__main__":
    _copy_poster()
