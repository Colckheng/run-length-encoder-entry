"""Local test harness: generates cases, runs main.py in a subprocess with
temporary input/output dirs, and compares against a reference implementation.
"""
import os
import random
import subprocess
import sys
import tempfile
import time


def ref(data: bytes) -> bytes:
    if data.endswith(b"\r\n"):
        data = data[:-2]
    elif data.endswith(b"\n") or data.endswith(b"\r"):
        data = data[:-1]
    out = []
    i = 0
    n = len(data)
    while i < n:
        j = i + 1
        while j < n and data[j] == data[i]:
            j += 1
        out.append(data[i : i + 1] + str(j - i).encode())
        i = j
    return b"".join(out) + b"\n"


def gen_cases():
    rnd = random.Random(12345)
    cases = {}
    cases["ex1"] = b"aaabbc\n"
    cases["ex2"] = b"abcd\n"
    cases["ex3"] = b"zzzzzzzzzz\n"
    cases["ex4"] = b"abba\n"
    cases["single"] = b"a\n"
    cases["no_lf"] = b"aaabbc"
    cases["crlf"] = b"aaabbc\r\n"
    cases["cr_only"] = b"aaabbc\r"
    cases["all_one_run"] = b"a" * 900000 + b"\n"
    cases["alt"] = b"ab" * 450000 + b"\n"
    # Many short runs, 900k chars
    letters = b"abcdefghijklmnopqrstuvwxyz"
    buf = bytearray()
    while len(buf) < 900000:
        c = letters[rnd.randrange(26)]
        ln = rnd.choice([1, 1, 1, 2, 2, 3, 4, 5, 8, 20])
        buf.extend(bytes([c]) * ln)
    cases["rand_short"] = bytes(buf[:900000]) + b"\n"
    # Alternating runs of length 1 and 2 (max run count)
    buf = bytearray()
    i = 0
    while len(buf) < 900000:
        buf.append(letters[(i * 7) % 26])
        if i % 2 == 0:
            buf.append(letters[(i * 7) % 26])
        i += 1
    cases["alt12"] = bytes(buf[:900000]) + b"\n"
    # moderate runs
    buf = bytearray()
    while len(buf) < 900000:
        c = letters[rnd.randrange(26)]
        buf.extend(bytes([c]) * rnd.randint(1, 200))
    cases["rand_mixed"] = bytes(buf[:900000]) + b"\n"
    return cases


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    cases = gen_cases()
    with tempfile.TemporaryDirectory() as td:
        ind = os.path.join(td, "in")
        outd = os.path.join(td, "out")
        os.makedirs(ind)
        for k, v in cases.items():
            with open(os.path.join(ind, k + ".in"), "wb") as f:
                f.write(v)
        env = dict(os.environ, RLE_INPUT_DIR=ind, RLE_OUTPUT_DIR=outd)
        t0 = time.perf_counter()
        cmd = [sys.executable]
        if sys.version_info >= (3, 11):
            cmd.append("-P")
        cmd += ["-s", os.path.join(here, "main.py")]
        subprocess.run(cmd, env=env, check=True, cwd=here)
        elapsed = time.perf_counter() - t0
        ok = True
        for k, v in cases.items():
            with open(os.path.join(outd, k + ".out"), "rb") as f:
                got = f.read()
            exp = ref(v)
            if got != exp:
                ok = False
                print(f"FAIL {k}: got {got[:60]!r} exp {exp[:60]!r}")
            else:
                print(f"ok   {k} ({len(v)} bytes in, {len(got)} bytes out)")
        print(f"total subprocess time: {elapsed:.3f}s")
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
