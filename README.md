# Word Frequency Sprint: Fastest Word Counter

[![Make.fun Competition](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/competition.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
[![Make.fun Rank](https://make.fun/repos/tovant28-gif/word-frequency-sprint/rank.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
[![Make.fun Reward](https://make.fun/repos/tovant28-gif/word-frequency-sprint/reward.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)

A single Python 3.13 program (`main.py`, standard library only) built for the
[Word Frequency Sprint: Fastest Word Counter](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
bounty on [make.fun](https://make.fun). It reads the test text from
`$MAKEFUN_INPUT_DIR/<id>.in` (default `/input`) and writes the 100 most
frequent words to `$MAKEFUN_OUTPUT_DIR/<id>.out` (default `/output`), one
per line as `word count`: most frequent first, ties broken alphabetically.
A word is a maximal run of ASCII letters (A–Z, a–z); counting is
case-insensitive and words are printed in lowercase. (File in / file out is
the bounty contract: standard input is closed and standard output is not
read, so the answer must be written as a file, not printed.)

## Usage

```sh
mkdir -p in out
cp text.in in/
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/text.out
```

## How it is fast

Everything hot runs in C, with no Python-level per-byte or per-word loop:

1. **One bulk read** of the input file, then a single `bytes.translate` pass over a
   256-byte table that lowercases A–Z and turns every other byte (digits,
   punctuation, whitespace, non-ASCII bytes) into a space.
2. **`bytes.split()`** tokenises in C; **`collections.Counter`** counts the
   list with its C `_count_elements` helper.
3. **`heapq.nsmallest(100, ...)`** picks the top 100 in O(n log 100) instead
   of a full O(n log n) sort, in exactly the same order as
   `sorted(...)[:100]` — on the 2 MB / ~120,000-distinct-word workload this
   is about twice as fast as the full sort, and ~9% faster on the 8 MB
   practice text.
4. A single buffered write of the answer per input file.

Chunked/streaming variants (16 KiB–1 MiB blocks, `buffer.read` and `os.read`)
were benchmarked and are all slower than the whole-file pass on this
workload: the per-chunk Python loop and repeated `Counter.update` calls cost
more than the one big C pass saves.

## Tests

Verified against all three kit examples (`ex1-brief`, `p1-practice`,
`p2-edges`) — byte-exact matches with the reference outputs — via the
file-in/file-out contract (`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`) on
Python 3.13.18, the grader's runtime. `nsmallest` was verified to give
byte-identical output to the full sort on a tie-heavy generated text
(2 MB, ~120,000 distinct words, flat frequencies). Empty input and input
with no letters produce an (empty) `.out` file.

Local benchmarks (CPU time, Python 3.13.18, shared VM — indicative only):

| Input | Size | Time (nsmallest) | Full sort |
| --- | --- | --- | --- |
| `p1-practice.in` (kit) | 8.0 MB | ~0.37–0.42 s | ~0.44–0.46 s |
| Generated flat-frequency text | 2.0 MB, ~120k distinct | ~0.12–0.13 s | ~0.26–0.29 s |

## License

MIT — see [LICENSE](LICENSE).
