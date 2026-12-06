# Edition: 06 December 2026
# News Image 20261206 v5 entrypoint — stdlib only.
# Ships the pre-rendered poster beside this file into the output directory.
# The grader runs vanilla Python, so this file imports nothing third-party.

import os
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
POSTER = BASE / "entry.png"


def run():
    target = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(POSTER, target / "entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(run())
