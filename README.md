# Word Frequency Sprint: Fastest Word Counter

[![Make.fun Competition](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/competition.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
[![Make.fun Rank](https://make.fun/repos/tovant28-gif/word-frequency-sprint/rank.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
[![Make.fun Reward](https://make.fun/repos/tovant28-gif/word-frequency-sprint/reward.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)

A single Python 3.13 program (`main.py`, standard library only) built for the
[Word Frequency Sprint: Fastest Word Counter](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
bounty on [make.fun](https://make.fun). It reads one English text on standard
input and writes the 100 most frequent words, one per line as `word count`:
most frequent first, ties broken alphabetically. A word is a maximal run of
ASCII letters (A–Z, a–z); counting is case-insensitive and words are printed
in lowercase.

## Usage

```sh
python3 main.py < text.txt
```

## How it is fast

Everything hot runs in C, with no Python-level per-byte or per-word loop:

1. **One bulk read** of stdin, then a single `bytes.translate` pass over a
   256-byte table that lowercases A–Z and turns every other byte (digits,
   punctuation, whitespace, non-ASCII bytes) into a space.
2. **`bytes.split()`** tokenises in C; **`collections.Counter`** counts the
   list with its C `_count_elements` helper.
3. **One C sort** of the `(word, count)` pairs with key `(-count, word)`,
   sliced to the top 100, and a single buffered write of the answer.

Chunked/streaming variants (16 KiB–1 MiB blocks, `buffer.read` and `os.read`)
were benchmarked and are all slower than the whole-file pass on this
workload: the per-chunk Python loop and repeated `Counter.update` calls cost
more than the one big C pass saves.

## Tests

Verified against all three kit examples (`ex1-brief`, `p1-practice`,
`p2-edges`) — byte-exact matches with the reference outputs, on both
Python 3.12 and Python 3.13. Empty input and input with no letters produce
no output.

Local benchmarks (CPU time, best of runs, shared VM — indicative only):

| Input | Size | Time |
| --- | --- | --- |
| `p1-practice.in` (kit) | 8.0 MB | ~0.49 s (py3.12) / ~0.55 s (py3.13) |
| Generated Zipf text | 22.8 MB | ~1.10 s (py3.12) / ~1.72 s (py3.13) |

## License

MIT — see [LICENSE](LICENSE).
