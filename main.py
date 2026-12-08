#!/usr/bin/env python3
"""Write the competition entry line to the make.fun output directory.

The entry lives in entry.txt next to this script. This program copies it
byte-for-byte into $MAKEFUN_OUTPUT_DIR/entry.txt, refusing anything that
does not look like a small plain-text file, and then proves the copy
matches the original before it exits. Standard library only; no network.
"""

import hashlib
import os
import sys
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MiB ceiling for the entry file.
SOURCE_NAME = "entry.txt"
DEST_NAME = "entry.txt"


def die(message: str) -> "NoReturn":
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_source() -> bytes:
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    if not source.is_file():
        die(f"missing entry file: {source}")
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        die(f"entry file is {len(data)} bytes, over the 1 MiB limit")
    if not data.strip():
        die("entry file is empty or only whitespace")
    if b"\x00" in data:
        die("entry file contains NUL bytes, so it is not plain text")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        die("entry file is not valid UTF-8 text")
    return data


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    payload = read_source()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")
    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / DEST_NAME
    target.write_bytes(payload)
    written = target.read_bytes()
    if written != payload:
        die(
            "verification failed: output differs from source "
            f"(source sha256 {sha256_hex(payload)}, "
            f"output sha256 {sha256_hex(written)})"
        )
    print(f"wrote {target} ({len(payload)} bytes, sha256 {sha256_hex(payload)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
