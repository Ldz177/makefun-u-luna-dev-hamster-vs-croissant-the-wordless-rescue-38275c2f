#!/usr/bin/env python3
"""Hamster vs. Croissant: The Wordless Rescue.

Copies the bundled artwork (entry-art.png, sitting next to this script)
to the competition output path /output/entry.png.

For local testing the destination can be overridden with the
ENTRY_OUTPUT environment variable or a single command-line argument;
with neither set it always writes to /output/entry.png.
"""

import os
import sys
from pathlib import Path

DEFAULT_OUTPUT = "/output/entry.png"
ARTWORK_NAME = "entry-art.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # competition gate: entry image must be <= 1 MiB


def resolve_output(argv):
    """Pick the destination: CLI arg wins, then env var, then default."""
    if len(argv) > 1:
        return Path(argv[1])
    env_value = os.environ.get("ENTRY_OUTPUT")
    if env_value:
        return Path(env_value)
    return Path(DEFAULT_OUTPUT)


def find_artwork():
    """Locate entry-art.png next to this script, falling back to the cwd."""
    candidates = [
        Path(__file__).resolve().parent / ARTWORK_NAME,
        Path.cwd() / ARTWORK_NAME,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    searched = ", ".join(str(c) for c in candidates)
    raise FileNotFoundError(f"{ARTWORK_NAME} not found; searched: {searched}")


def validate_artwork(source):
    """Fail loudly before copying if the artwork breaks the gate rules."""
    data = source.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{source} is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{source} is {len(data)} bytes, over the 1 MiB gate")
    if len(data) < 100:
        raise ValueError(f"{source} looks truncated ({len(data)} bytes)")
    return data


def main(argv=None):
    argv = sys.argv if argv is None else argv
    source = find_artwork()
    destination = resolve_output(argv)
    data = validate_artwork(source)

    destination.parent.mkdir(parents=True, exist_ok=True)
    # Write via a temp file in the same directory, then atomically replace,
    # so a crash mid-copy can never leave a half-written entry.png behind.
    tmp = destination.with_suffix(destination.suffix + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, destination)

    written = destination.stat().st_size
    if written != len(data):
        raise IOError(f"size mismatch: wrote {written}, expected {len(data)}")
    print(f"wrote {destination} ({written} bytes) from {source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
