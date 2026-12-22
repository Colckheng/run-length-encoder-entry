import os
import re

_END = re.compile(r"(.)(?!\1)")
_NUM = [None] + [str(i) for i in range(1, 2048)]


def encode(data: bytes) -> bytes:
    # Strip a single trailing line ending (LF, CRLF, CR, or none).
    if data.endswith(b"\n"):
        data = data[:-1]
        if data.endswith(b"\r"):
            data = data[:-1]
    elif data.endswith(b"\r"):
        data = data[:-1]
    if not data:
        return b""
    # Latin-1 maps every byte 1:1 to a single (interned) character.
    s = data.decode("latin-1")
    # Positions just past the last character of every maximal run, found
    # by the regex engine in C; a run's letter is s[end - 1].
    ends = [m.end() for m in _END.finditer(s)]
    nums = _NUM
    parts = []
    append = parts.append
    prev = 0
    for e in ends:
        n = e - prev
        append(s[e - 1])
        append(nums[n] if n < 2048 else str(n))
        prev = e
    return "".join(parts).encode("latin-1")


def main() -> None:
    indir = os.environ.get("RLE_INPUT_DIR", "/input")
    outdir = os.environ.get("RLE_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    for name in os.listdir(indir):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(indir, name), "rb") as f:
            data = f.read()
        out = encode(data)
        with open(os.path.join(outdir, name[:-3] + ".out"), "wb") as f:
            f.write(out + b"\n")


if __name__ == "__main__":
    main()
