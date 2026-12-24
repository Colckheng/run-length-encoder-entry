# Fastest Run-Length Encoder

Pure Python 3.13 (standard library only) solution for the "Fastest Run-Length Encoder" bounty.

`aaabbc` → `a3b2c1`. Encodes 900,000 letters of short random runs in about 225 ms, including Python startup ([benchmark](#benchmark)).

## Entry point

`main.py` at the repository root, run as:

```
python3 -P -s main.py
```

For every `*.in` file in `/input`, it reads the single line of lowercase letters
(stripping a trailing LF, CRLF, or CR, or none), run-length encodes it, and writes
`/output/<id>.out` with the encoded line terminated by a single newline.
Standard input is never read and nothing is written to stdout.

Output format: each maximal run becomes its letter followed by its decimal length
(no leading zeros, length 1 written, no separators). Examples:
`aaabbc -> a3b2c1`, `abcd -> a1b1c1d1`, `zzzzzzzzzz -> z10`, `abba -> a1b2a1`.

For local testing only, the directories can be overridden with the
`RLE_INPUT_DIR` / `RLE_OUTPUT_DIR` environment variables; when unset (as under the
judge) they default to `/input` and `/output`.

## Approach

The encoder avoids per-character Python loops entirely:

1. **Line-ending strip** on the raw bytes (`LF`, `CRLF`, `CR`, or none).
2. **Decode as Latin-1** so every byte maps 1:1 to a character; CPython interns
   single-character Latin-1 strings, so indexing `s[e - 1]` reuses cached objects
   with no allocation.
3. **Find run boundaries in C** with a single regex pass:
   `re.compile(r"(.)(?!\1)")` matches the last character of every maximal run
   (a character not followed by itself). The ending index of each match is the
   exclusive end of a run.
4. **Format runs in one tight loop**: the run's letter is `s[e - 1]`, its length is
   `e - prev`. Lengths below 2048 come from a precomputed table of decimal strings
   (no `str()`/int conversion in the hot path); longer runs fall back to `str(n)`.
5. **Join once** and encode back to ASCII/Latin-1 bytes.

This keeps Python-level work to one very small iteration per run rather than one
per input character, and lets the regex engine scan the 900,000-byte input at C
speed.

## Correctness testing

`test_harness.py` generates test inputs, runs `main.py` in a subprocess with
temporary input/output directories, and compares against a naive reference
implementation. Cases cover the spec examples plus single letter, trailing LF /
CRLF / CR / no line ending, one 900,000-letter run, alternating letters, runs of
length 1–2, random short runs, and mixed run lengths.

```
python test_harness.py
```

## Benchmark

`bench_e2e.py` runs `main.py` as a subprocess (including interpreter startup) on a
single 900,000-letter test file and reports wall-clock time. Measured on the
development machine (Windows, Python 3.10.11, ~60 ms bare interpreter startup):

| Case (900,000 letters)              | Runs   | Output size | Best end-to-end |
|-------------------------------------|--------|-------------|-----------------|
| random short runs (many length 1)   | ~200k  | 387 KB      | ~225 ms         |
| alternating letters (`abab...`)     | 900k   | 1.8 MB      | ~345 ms         |
| alternating run lengths 1 and 2     | ~600k  | 1.2 MB      | ~300 ms         |
| one single run (`aaa...a`)          | 1      | 8 B         | ~89 ms          |

The regex-boundary + cached-number design was chosen after benchmarking several
alternatives (`re.finditer` over full runs, `re.sub` with a callback,
`itertools.groupby`, `findall` plus a second pass, boundary lists with
`zip`) on the same workloads; the final version was the fastest in both
in-process encoding time and full-process time, with the largest gains on inputs
with many short runs and on single-run inputs.

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Colckheng/run-length-encoder-entry/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Colckheng/run-length-encoder-entry/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Bounty: https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58

