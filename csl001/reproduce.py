"""CSL-001-PRE: reproduces every figure in CSL001_PRELIMINARY.md that comes from files already published in this repository.

Descriptive, exposed data. No network, no selection rule, no parameter search. Run from the repository root: python3 -I -B csl001/reproduce.py
"""
import json
import statistics as st
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(name):
    return json.loads((ROOT / name).read_text())["rows"]


E07, E13, E17 = rows("E07_DISCOVERY_SUMMARY.json"), rows("E13_DISCOVERY_SUMMARY.json"), rows("E17_DISCOVERY_RESULT.json")


def medians(pairs):
    d = defaultdict(list)
    for k, v in pairs:
        d[k].append(v)
    return {k: st.median(v) for k, v in d.items()}


def ranks(v):
    out = [0] * len(v)
    for r, i in enumerate(sorted(range(len(v)), key=v.__getitem__)):
        out[i] = r
    return out


a = medians((r["symbol"], r["cost_bps"]) for r in E07)                                  # session 05:35Z
b = medians((r["symbol"], r["cost_bps"]) for r in E13 if r["horizon"] == "15")          # session 21:43Z
k = sorted(set(a) & set(b))
x, y, n = ranks([a[s] for s in k]), ranks([b[s] for s in k]), len(k)
print(f"1. modeled round-trip cost by instrument, later session: {min(b.values()):.1f} to {max(b.values()):.1f} bp; BTC {b['BTC/USD']:.1f}")
print(f"   constant 75.73 bp = median of {sum(r['group'] == 'QUALIFIED' and r['horizon'] == '15' for r in E13)} rows:",
      round(st.median(r["cost_bps"] for r in E13 if r["group"] == "QUALIFIED" and r["horizon"] == "15"), 2))
print(f"2. cost rank agreement between sessions: {n} instruments, Spearman {1 - 6 * sum((i - j) ** 2 for i, j in zip(x, y)) / (n * (n * n - 1)):.3f},",
      f"median change {st.median(abs(a[s] - b[s]) for s in k):.1f} bp, largest {max(abs(a[s] - b[s]) for s in k):.1f} bp")
for h in ("5", "15", "30"):
    g = [(r["gross_bps"][h], r["cost_bps"]) for r in E07 if r["gross_bps"].get(h) is not None] + \
        [(r["gross_bps"], r["cost_bps"]) for r in E13 if r["horizon"] == h and r["gross_bps"] is not None]
    print(f"3. {h:>2} min: moves larger than cost in EITHER direction {sum(abs(m) > c for m, c in g)}/{len(g)};",
          f"mean |move| / mean cost {st.mean(abs(m) for m, _ in g) / st.mean(c for _, c in g):.3f}")
depth = medians((r["symbol"], r["entry_depth_usd"]) for r in E17 if r["notional"] == 25 and r.get("entry_depth_usd"))
print("4. displayed ask depth, median USD:", {s: round(v) for s, v in sorted(depth.items(), key=lambda t: t[1])})
q, p0, p1 = F("0.000220568"), F("46169.75"), F("46581.72")                             # RT04/RT04-X, published in Sentinel_EAR
friction = q * (p1 - p0) - F("0.04")
print(f"5. one real trip: price move {float((p1 / p0 - 1) * 10000):.1f} bp; unattributed friction {float(friction / (q * p0) * 10000):.1f} bp;",
      f"one cent is {float(F(1, 100) / (q * p0) * 10000):.1f} bp")
for c, label in ((F("75.73"), "constant"), (F("52.6"), "BTC")):
    print(f"6. {label} cost {float(c)} bp: mean |move| needed at a 55% hit rate {float(c / F(1, 10)):.0f} bp, at 60% {float(c / F(1, 5)):.0f} bp")
print("7. E27 exposed relative result, median:", round(json.loads((ROOT / "E30R_PREFLIGHT.json").read_text())["baseline_median"] / 150 * 1e4, 1), "bp (cost cancels)")
