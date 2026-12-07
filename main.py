#!/usr/bin/env python3
"""The Friday Ship Lie-Off — the most convincing lie before a Friday ship.

Writes the entry to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
Gate: UTF-8 text, 1-140 characters, not only whitespace, a single line.
Stdlib only, deterministic: the same entry every run.
"""

import os
import sys

ENTRY = (
    "This is the exact build QA approved on Friday \u2014 "
    "I only bumped the version number, and version numbers "
    "can't break anything."
)

MAX_CHARS = 140


def validate(text):
    """Return a list of gate failures (empty means the entry passes)."""
    failures = []
    if not (1 <= len(text) <= MAX_CHARS):
        failures.append("length %d outside 1-%d" % (len(text), MAX_CHARS))
    if not text.strip():
        failures.append("only whitespace")
    if "\n" in text or "\r" in text:
        failures.append("not a single line")
    if any(ord(c) < 0x20 and c not in ("\t",) for c in text):
        failures.append("control character present")
    if not any(c.isalpha() for c in text):
        failures.append("no letters")
    return failures


def self_test():
    """Run the gate's validation negatives and boundaries; exit non-zero on any surprise."""
    cases = [
        ("", False),
        ("   ", False),
        ("x" * 141, False),
        ("bad\x01line", False),
        ("two\nlines", False),
        ("12345", False),
        ("x", True),
        ("y" * 140, True),
        (ENTRY, True),
    ]
    bad = 0
    for text, should_pass in cases:
        ok = not validate(text)
        if ok != should_pass:
            print("self-test FAILED: %r expected pass=%s" % (text[:30], should_pass))
            bad += 1
    if bad:
        return 1
    print("self-test: %d/%d cases as expected" % (len(cases), len(cases)))
    return 0


def emit(text, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    with open(path, "rb") as f:
        raw = f.read()
    if raw != text.encode("utf-8"):
        raise SystemExit("read-back mismatch: wrote %r, read %r" % (text, raw))
    if len(raw) != len(text.encode("utf-8")):
        raise SystemExit("byte-length mismatch after read-back")
    return path


def main():
    if "--self-test" in sys.argv:
        return self_test()
    failures = validate(ENTRY)
    if failures:
        print("gate FAILED: " + "; ".join(failures), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = emit(ENTRY, out_dir)
    print("wrote %s (%d chars)" % (path, len(ENTRY)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
