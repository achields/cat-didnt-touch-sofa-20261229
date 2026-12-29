#!/usr/bin/env python3
"""Who, me? The cat, the sofa, and the evidence.

A ginger tabby sits beside a cream sofa wearing complete innocence,
while the sofa tells on it four ways: the arm shredded at shoulder
height, a cat-shaped dent in the seat cushion, matching orange fur
everywhere, and a toppled cushion on the floor. One scene, no text,
readable at thumbnail size. This script proves the picture beside it
is a whole 1024x1024 JPEG or PNG under 1 MiB, copies it to the gate
as entry.png, and re-reads the copy byte for byte.
"""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "cat-sofa.jpg"
CAP = 1024 * 1024


def frame_size(blob):
    if blob[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", blob[16:24])
    if blob[:2] != b"\xff\xd8" or blob[-2:] != b"\xff\xd9":
        raise ValueError("cat-sofa.jpg is not a whole JPEG or PNG")
    at = 2
    while at + 9 < len(blob):
        marker = blob[at + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", blob[at + 5 : at + 9])
            return width, height
        step = 2 if marker == 0xD8 or 0xD0 <= marker <= 0xD9 else 2 + struct.unpack(">H", blob[at + 2 : at + 4])[0]
        at += step
    raise ValueError("cat-sofa.jpg has no frame header")


def main():
    blob = PICTURE.read_bytes()
    if len(blob) > CAP:
        print("cat-sofa.jpg is %d bytes, over the 1 MiB cap" % len(blob), file=sys.stderr)
        return 1
    if frame_size(blob) != (1024, 1024):
        print("cat-sofa.jpg must be exactly 1024x1024", file=sys.stderr)
        return 1
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(blob)
    if (out / "entry.png").read_bytes() != blob:
        print("the copied picture differs from cat-sofa.jpg", file=sys.stderr)
        return 1
    print("who, me? entry.png 1024x1024, %d bytes" % len(blob))
    return 0


if __name__ == "__main__":
    sys.exit(main())
