"""End-to-end benchmark: runs main.py as a subprocess (like the judge) on
single large test files and reports wall-clock time incl. interpreter startup.
"""
import os
import random
import subprocess
import sys
import tempfile
import time


def gen_rand_short(n=900000):
    rnd = random.Random(42)
    letters = b"abcdefghijklmnopqrstuvwxyz"
    buf = bytearray()
    while len(buf) < n:
        c = letters[rnd.randrange(26)]
        ln = rnd.choice([1, 1, 1, 2, 2, 3, 4, 5, 8, 20])
        buf.extend(bytes([c]) * ln)
    return bytes(buf[:n])


CASES = {
    "rand_short_900k": gen_rand_short(),
    "max_runs_900k": b"ab" * 450000,
    "all_one_run_900k": b"a" * 900000,
    "alt12_900k": None,
}


def alt12():
    letters = b"abcdefghijklmnopqrstuvwxyz"
    buf = bytearray()
    i = 0
    while len(buf) < 900000:
        c = letters[(i * 7) % 26]
        buf.append(c)
        if i % 2 == 0:
            buf.append(c)
        i += 1
    return bytes(buf[:900000])


CASES["alt12_900k"] = alt12()

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    python = sys.argv[1] if len(sys.argv) > 1 else sys.executable
    cmd = [python]
    if sys.version_info >= (3, 11):
        cmd.append("-P")
    cmd += ["-s", os.path.join(HERE, "main.py")]
    print("interpreter:", python)
    for name, data in CASES.items():
        with tempfile.TemporaryDirectory() as td:
            ind = os.path.join(td, "in")
            outd = os.path.join(td, "out")
            os.makedirs(ind)
            os.makedirs(outd)
            with open(os.path.join(ind, "t.in"), "wb") as f:
                f.write(data + b"\n")
            env = dict(os.environ, RLE_INPUT_DIR=ind, RLE_OUTPUT_DIR=outd)
            times = []
            for _ in range(5):
                t0 = time.perf_counter()
                subprocess.run(cmd, env=env, check=True, cwd=td)
                times.append(time.perf_counter() - t0)
            outsize = os.path.getsize(os.path.join(outd, "t.out"))
            print(f"{name:20s} best={min(times)*1000:6.1f}ms  median={sorted(times)[2]*1000:6.1f}ms  out={outsize}B")


if __name__ == "__main__":
    main()
