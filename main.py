#!/usr/bin/env python3
"""Emit the committed fridge entry image to the make.fun output directory.

The artwork lives beside this script as entry.png (rendered from
design/fridge.html). Before copying, verify it really is a PNG and
that its IHDR declares exactly 1024x1024, so a corrupted or swapped
asset fails loudly instead of producing an invalid submission.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024  # competition gate: whole file must fit in 1 MiB


def check_png(path: Path) -> None:
    with path.open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or not header.startswith(PNG_MAGIC):
        raise SystemExit(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise SystemExit(f"{path} has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit(
            f"{path} is {width}x{height}, expected "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise SystemExit(f"{path} is {size} bytes, over the 1 MiB limit")


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        raise SystemExit(f"missing artwork: {source}")
    check_png(source)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    destination = out_dir / "entry.png"
    shutil.copyfile(source, destination)
    print(f"wrote {destination} ({destination.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
