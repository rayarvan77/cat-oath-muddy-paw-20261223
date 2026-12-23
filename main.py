#!/usr/bin/env python3
"""Sworn Innocent, One Muddy Paw.

A wordless entry for the make.fun bounty "Cat Crime Scene: Wordless
Comedy". No caption is allowed to help, so the illustration carries the
whole joke by itself: a toppled flowerpot, spilled soil, a muddy paw-print
trail, and a grey cat raising one filthy paw like a witness swearing an
oath -- the raised paw confesses while the enormous eyes deny everything.

This program is the courier, not the comedian. It reads the finished
1024x1024 artwork shipped beside it, verifies the frame against the gate's
rules using nothing but the standard library, and writes the bytes,
unchanged, to /output/entry.png. Deterministic in, deterministic out:
every run produces byte-identical output.
"""

import hashlib
import os
import struct
import sys

PICTURE = "entry.jpg"          # the wordless illustration, in this repo
FRAME = (1024, 1024)           # the only size the gate accepts
BYTE_CEILING = 1_048_576       # 1 MiB, the gate's file-size cap


def frame_size(jpeg_bytes):
    """Extract (width, height) from JPEG marker segments.

    A JPEG is a chain of segments, each introduced by 0xFF and a marker
    byte. The Start-Of-Frame segment (markers 0xC0..0xCF except 0xC4,
    0xC8, 0xCC) stores precision, then height, then width as big-endian
    16-bit values. Anything that does not parse returns None.
    """
    if jpeg_bytes[:2] != b"\xff\xd8":
        return None
    cursor = 2
    total = len(jpeg_bytes)
    while cursor + 4 <= total:
        if jpeg_bytes[cursor] != 0xFF:
            return None
        marker = jpeg_bytes[cursor + 1]
        if marker == 0xD9:                      # end of image
            return None
        if marker == 0xD8 or 0xD0 <= marker <= 0xD7:
            cursor += 2                         # standalone markers
            continue
        length = struct.unpack(">H", jpeg_bytes[cursor + 2:cursor + 4])[0]
        is_frame = 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC)
        if is_frame:
            height, width = struct.unpack(
                ">HH", jpeg_bytes[cursor + 5:cursor + 9])
            return (width, height)
        cursor += 2 + length
    return None


def read_picture():
    folder = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(folder, PICTURE), "rb") as stream:
        return stream.read()


def guard(picture):
    """Fail loudly here rather than silently at the gate."""
    if len(picture) == 0:
        raise SystemExit("the picture file is empty")
    if len(picture) > BYTE_CEILING:
        raise SystemExit(
            f"picture weighs {len(picture)} bytes; ceiling is {BYTE_CEILING}")
    size = frame_size(picture)
    if size is None:
        raise SystemExit("picture bytes do not parse as a JPEG")
    if size != FRAME:
        raise SystemExit(f"picture is {size[0]}x{size[1]}; gate wants 1024x1024")


def destination():
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.png"
    fallback = os.path.join(os.getcwd(), "output")
    os.makedirs(fallback, exist_ok=True)
    return os.path.join(fallback, "entry.png")


def main():
    picture = read_picture()
    guard(picture)
    target = destination()
    with open(target, "wb") as stream:
        stream.write(picture)
    digest = hashlib.sha256(picture).hexdigest()[:16]
    print(f"entry written to {target} ({len(picture)} bytes, 1024x1024)")
    print(f"scene fingerprint sha256:{digest}...")
    print("no words were used in this entry, as required")
    return 0


if __name__ == "__main__":
    sys.exit(main())
