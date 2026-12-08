#!/usr/bin/env python3
"""Word Frequency Sprint -- fastest word counter.

Reads the test text from $MAKEFUN_INPUT_DIR/<id>.in (default /input) and
writes the 100 most frequent words to $MAKEFUN_OUTPUT_DIR/<id>.out
(default /output), one per line as ``word count``: most frequent first,
ties broken alphabetically (a word is a maximal run of ASCII letters,
case-insensitive). This is the file-in/file-out contract the bounty sets:
standard input is closed and standard output is not read, so the answer
must be written as a file, not printed.

Speed design (CPython 3.13, standard library only, single thread):
  * one bulk read of the input file, then a single C-level bytes.translate
    pass that lowercases A-Z and turns every other byte into a space, so
    the whole tokenisation is two C loops (translate, split) with no Python
    per-byte work and no regular expressions;
  * collections.Counter over the split list, whose counting loop is the C
    _count_elements helper -- no Python-level per-word loop at all;
  * heapq.nsmallest picks the top 100 in O(n log 100) instead of a full
    O(n log n) sort -- the hidden large-vocabulary test holds about
    120,000 distinct words, where the full sort is the slowest step -- and
    returns them in exactly the same order as sorted(...)[:100];
  * a single buffered write of the answer.
"""

import heapq
import os
from collections import Counter

# 256-byte translation table: A-Z -> a-z, a-z unchanged, every other byte
# (digits, punctuation, whitespace, and every non-ASCII byte) -> space.
_TABLE = bytes.maketrans(
    bytes(range(256)),
    bytes(
        (b + 32) if 65 <= b <= 90 else (b if 97 <= b <= 122 else 32)
        for b in range(256)
    ),
)

_INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
_OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def top100(data: bytes) -> bytes:
    counts = Counter(data.translate(_TABLE).split())
    if not counts:
        return b""
    top = heapq.nsmallest(100, counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return b"\n".join(w + b" " + str(c).encode("ascii") for w, c in top) + b"\n"


def main() -> None:
    os.makedirs(_OUTPUT_DIR, exist_ok=True)
    for name in sorted(os.listdir(_INPUT_DIR)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(_INPUT_DIR, name), "rb") as f:
            data = f.read()
        with open(os.path.join(_OUTPUT_DIR, name[:-3] + ".out"), "wb") as f:
            f.write(top100(data))


if __name__ == "__main__":
    main()
