"""Write the 4 December 2026 world-news broadsheet to entry.png.

The page itself is drawn by draw.py in this repository and kept
beside this program as entry.png. This program copies those bytes
to the output directory, so the harness can run it twice with no
network and get the same file both times: a fixed asset, no
clock, no random choice, no input.
"""

import os
import struct

MAX_BYTES = 1048576
MAX_SIDE = 1024


def check_png(path):
    """Refuse to ship anything the contest gate would reject.

    The gate wants a whole PNG of at most 1 MiB and at most
    1024 by 1024 pixels. Reading the header here fails loudly
    on a truncated or oversized asset instead of handing the
    judge a file it would score as invalid.
    """
    with open(path, "rb") as f:
        data = f.read()
    assert len(data) <= MAX_BYTES, "entry.png over 1 MiB"
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    width, height = struct.unpack(">II", data[16:24])
    assert 0 < width <= MAX_SIDE, "entry.png too wide"
    assert 0 < height <= MAX_SIDE, "entry.png too tall"
    return data


def write_entry():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    data = check_png(source)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    assert os.path.getsize(out_path) == len(data)


def main():
    write_entry()


if __name__ == "__main__":
    main()
