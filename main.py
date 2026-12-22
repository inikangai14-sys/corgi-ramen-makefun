#!/usr/bin/env python3
"""Corgi Ramen entry: ship the finished PNG to the grader output path.

The artwork is rendered ahead of time (see render_art.py, which needs
Pillow) and committed next to this file as entry.png. The grader only
has the standard library, so this program simply copies those bytes,
unchanged, to the output directory. Copying byte-for-byte keeps every
run identical.
"""

import os
import shutil
import sys
from pathlib import Path


def output_dir() -> Path:
    """Where the grader wants the picture.

    MAKEFUN_OUTPUT_DIR wins when the harness sets it; otherwise the
    competition contract is /output.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"missing shipped artwork: {source}", file=sys.stderr)
        return 1
    # Fail loudly rather than ship a truncated picture to the gate.
    with source.open("rb") as handle:
        if handle.read(8) != b"\x89PNG\r\n\x1a\n":
            print(f"shipped artwork is not a PNG: {source}", file=sys.stderr)
            return 1
    destination_dir = output_dir()
    destination_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination_dir / "entry.png")
    print(f"wrote {destination_dir / 'entry.png'} ({source.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
