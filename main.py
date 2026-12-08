#!/usr/bin/env python3
"""Word Frequency Sprint -- fastest word counter.

Reads one English text on standard input and writes the 100 most frequent
words, one per line as ``word count``: most frequent first, ties broken
alphabetically (a word is a maximal run of ASCII letters, case-insensitive).

Speed design (CPython 3.13, standard library only, single thread):
  * one bulk read of stdin, then a single C-level bytes.translate pass that
    lowercases A-Z and turns every other byte into a space, so the whole
    tokenisation is two C loops (translate, split) with no Python per-byte
    work and no regular expressions;
  * collections.Counter over the split list, whose counting loop is the C
    _count_elements helper -- no Python-level per-word loop at all;
  * one C sort of the (word, count) pairs with key (-count, word), sliced
    to the top 100, and a single buffered write of the answer.
"""

import sys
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

_READ = sys.stdin.buffer.read
_WRITE = sys.stdout.buffer.write


def main() -> None:
    counts = Counter(_READ().translate(_TABLE).split())
    if not counts:
        return
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:100]
    _WRITE(
        b"\n".join(w + b" " + str(c).encode("ascii") for w, c in top) + b"\n"
    )


if __name__ == "__main__":
    main()
