# Edition: 06 December 2026
# News Image 20261206 v2 entrypoint — stdlib only.
# Copies the pre-rendered entry.png next to this file into the output
# directory. No third-party imports: the grader runs Python stdlib only.

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, out_dir / "entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
