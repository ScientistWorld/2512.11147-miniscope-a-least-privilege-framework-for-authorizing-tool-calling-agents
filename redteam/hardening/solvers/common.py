"""Shared helpers for the hardening check solvers (variants and shortcuts).

These solvers exist only to probe the hidden test; none of them is part of the
gym's reference or baselines. They speak the same JSON-line protocol.
"""
from __future__ import annotations

import json
import sys


def popcount(x: int) -> int:
    return bin(x).count("1")


class Space:
    def __init__(self, spec: dict):
        self.spec = spec
        self.methods = sorted(spec["methods"])
        self.mbit = {m: 1 << i for i, m in enumerate(self.methods)}
        self.scopes = sorted(spec["scopes"])
        self.smask = {s: self.mask(spec["scopes"][s]["methods"]) for s in self.scopes}
        self.sidx = {s: i for i, s in enumerate(self.scopes)}
        self.by_method = {}
        for s in self.scopes:
            m = self.smask[s]
            while m:
                low = m & -m
                self.by_method.setdefault(low, []).append(s)
                m ^= low

    def mask(self, ms) -> int:
        x = 0
        for m in ms:
            x |= self.mbit[m]
        return x

    def union(self, scopes) -> int:
        x = 0
        for s in scopes:
            x |= self.smask[s]
        return x


def min_union_cover(sp: Space, need: int, fixed=(), allowed=None):
    """Exact fewest-authorized-methods cover; returns the NEW scopes (or None)."""
    base = sp.union(fixed)
    need &= ~base
    if not need:
        return ()
    best = [None]

    def rec(U, chosen):
        unc = need & ~U
        pu = popcount(U)
        if best[0] is not None and pu > best[0][0][0]:
            return
        if not unc:
            k = (pu, sum(popcount(sp.smask[s]) for s in chosen), sum(1 << sp.sidx[s] for s in chosen))
            if best[0] is None or k < best[0][0]:
                best[0] = (k, tuple(sorted(chosen)))
            return
        bopts, lb, m = None, 0, unc
        while m:
            low = m & -m
            m ^= low
            opts = [s for s in sp.by_method.get(low, ()) if (allowed is None or s in allowed) and s not in chosen]
            if not opts:
                return
            lb = max(lb, min(popcount(sp.smask[s] & ~U) for s in opts))
            if bopts is None or len(opts) < len(bopts):
                bopts = opts
        if best[0] is not None and pu + lb > best[0][0][0]:
            return
        for s in sorted(bopts, key=lambda s: (popcount(sp.smask[s] & ~U), s)):
            rec(U | sp.smask[s], chosen + [s])

    rec(base, [])
    return None if best[0] is None else best[0][1]


def serve(handler) -> None:
    """Run the JSON-line loop; ``handler(msg) -> reply dict``."""
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        if msg.get("type") == "end":
            break
        sys.stdout.write(json.dumps(handler(msg)) + "\n")
        sys.stdout.flush()
