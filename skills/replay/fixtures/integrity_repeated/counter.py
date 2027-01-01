"""Four call sites of one idiom: a dict.get with a constant default.

The scan reports this as four leads, which is four rows in a report about one
thing to look at.
"""
import json


def tally(paths):
    f = {}
    for path in paths:
        for d in json.load(open(path)):
            f[d] = f.get(d, 0) + 1
    return f


def tally_again(paths):
    g = {}
    for path in paths:
        for n in json.load(open(path)):
            g[n] = g.get(n, 0) + 1
    return g


def tally_third(paths):
    h = {}
    for path in paths:
        for p in json.load(open(path)):
            h[p] = h.get(p, 0) + 1
    return h


def tally_fourth(paths):
    k = {}
    for path in paths:
        for m in json.load(open(path)):
            k[m] = k.get(m, 0) + 1
    return k
