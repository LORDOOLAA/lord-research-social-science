"""Three different idioms, so three things to read.

A swallowed exception, a missing value replaced by a constant, and a random draw
inside one arm of a conditional expression: one lead each, and none of them is a
repeat of another.
"""
import random


def load(path):
    try:
        return open(path).read()
    except Exception:
        pass


def counts(rows):
    f = {}
    for row in rows:
        f[row["k"]] = f.get(row["k"], 0) + 1
    return f


def jitter(xs, cov):
    rng = random.Random(7)
    jit = [0.0 for _ in xs] if cov == "z" else [rng.uniform(-0.1, 0.1) for _ in xs]
    return jit
