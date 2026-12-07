"""Founder-local independent HFX-001 comparison. No network or original runner."""
import argparse
from datetime import datetime
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

SEAL = "bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5"
RESULT = "ee7f9d669d922edc489bf096e5a47befabae5e63e1cc552497270ea66cea2fcd"
START = datetime.fromisoformat("2026-09-01T00:00:00+00:00")
SLOTS = 90 * 24 * 12
COST = dict(A_constant=D("75.73"), B_btc=D("52.67521448"),
            fee_0=D("2.67521448"), fee_20=D("22.67521448"))

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
        return h.hexdigest()

def inventory(root):
    body = (root / "seal.json").read_bytes()
    require(sha256(body).hexdigest() == SEAL, "wrong seal")
    manifest = json.loads(body)
    files = list(root.iterdir())
    require(all(p.is_file() and not p.is_symlink() for p in files), "invalid entry")
    require({p.name for p in files} == set(manifest) | {"seal.json"}, "manifest membership")
    require(all(digest(root / n) == h for n, h in manifest.items()), "file digest")
    return manifest

def slot(timestamp):
    dt = datetime.fromisoformat(timestamp)
    seconds = (dt - START).total_seconds()
    require(timestamp.endswith("Z") and seconds % 300 == 0, "timestamp grid")
    return int(seconds // 300)

def endpoints(root, manifest):
    report = json.loads((root / "report.json").read_bytes(), parse_float=D)
    require((report["symbol"], report["status"], report["report_version"]) ==
            ("BTC/USD", "collected", 5), "report identity")
    require([slot(report["window"][k]) for k in ("start_utc", "end_utc")] == [0, SLOTS], "period")
    require(report["bars"]["present"] == 25910 and report["bars"]["raw_defective_rows"] == 0, "report bars")
    require(abs(D(report["quotes"]["latencies_seconds"]["10"]["spread_bps"]["p50"]) -
                COST["fee_0"]) <= D("0.00000001"), "spread")
    grid = [None] * SLOTS
    previous = -1
    with (root / "requests.jsonl").open(encoding="utf8") as index:
        for line in index:
            entry = json.loads(line)
            url = urlsplit(entry["url"])
            if (url.scheme, url.netloc, url.path) != ("https", "data.alpaca.markets", "/v1beta3/crypto/us/bars"):
                continue
            q = parse_qs(url.query)
            if q["limit"] == ["1"]:
                continue
            require(q["timeframe"] == ["5Min"] and q["symbols"] == ["BTC/USD"] and
                    entry["status"] == 200 and entry.get("error_class") is None, "bar query")
            a, b = slot(q["start"][0]), slot(q["end"][0])
            require(0 <= a < SLOTS and a % 864 == 0 and b == a + 864, "chunk")
            name = entry["file"]
            require(name in manifest, "unsealed response")
            raw = (root / name).read_bytes()
            require(sha256(raw).hexdigest() == manifest[name], "bar digest")
            rows = json.loads(raw, parse_float=D)["bars"] or {}
            for row in rows.get("BTC/USD", []):
                i = slot(row["t"])
                if i == b:
                    continue
                require(a <= i < b and i > previous, "bar order")
                op, hi, lo, cl = [D(row[k]) for k in "ohlc"]
                require(0 < lo <= min(op, cl) <= max(op, cl) <= hi, "bar prices")
                grid[i], previous = (op, cl), i
    require(sum(v is not None for v in grid) == 25910, "bar count")
    return grid

def horizon(grid, width):
    count = len(grid) // width
    values = []
    for i in range(0, len(grid), width):
        first, last = grid[i], grid[i + width - 1]
        if first is not None and last is not None:
            values.append(abs(last[1] / first[0] - 1) * 10000)
    n = len(values)
    require(n * 100 >= count * 95, "insufficient coverage")
    top = (n + 9) // 10
    cells = {}
    for label, sample in (("all", values), ("top", sorted(values, reverse=True)[:top])):
        mean = sum(sample, D(0)) / len(sample)
        cell = {"mean_abs_bp": format(mean, ".2f")}
        for arm, cost in COST.items():
            cell[arm] = {"capture": format(cost / mean, ".4f") if mean else "INF",
                         "pass": cost <= mean / 10}
        cells[label] = cell
    return dict(expected=count, valid=n, top_count=top, cells=cells)

def classify(horizons, arm):
    for label, verdict in (("all", "FEASIBLE"), ("top", "NARROW")):
        if any(h["cells"][label][arm]["pass"] for h in horizons.values()):
            return verdict
    return "STOP"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--result", type=Path, required=True)
    p.add_argument("--authorized-verifier", required=True)
    args = p.parse_args()
    require(args.authorized_verifier == digest(Path(__file__)), "verifier pin")
    raw = args.result.read_bytes()
    require(sha256(raw).hexdigest() == RESULT, "published result digest")
    reference = json.loads(raw)
    output = Path.home() / "HFX001_INDEPENDENT_RETURN.json"
    with output.open("x", encoding="ascii") as out:
        try:
            manifest = inventory(args.archive)
            grid = endpoints(args.archive, manifest)
            with localcontext() as ctx:
                ctx.prec = 50
                horizons = {f"{h}h": horizon(grid, h*12) for h in (1, 4, 24)}
            arms = {key: classify(horizons, key) for key in ("A_constant", "B_btc")}
            inventory(args.archive)
            checks = {"coverage_means_captures_passes": horizons == reference["horizons"],
                      "arm_verdicts": arms == reference["by_arm"],
                      "frozen_verdict": arms["B_btc"] == reference["verdict"] == "STOP",
                      "cost_model": (arms["A_constant"] != arms["B_btc"]) == reference["cost_model_changed_verdict"]}
            report = dict(status="PASS" if all(checks.values()) else "HOLD", checks=checks,
                          horizons=horizons, by_arm=arms, seal=SEAL, reference=RESULT,
                          verifier=args.authorized_verifier)
        except Exception as exc:
            report = {"status":"REFUSED", "error_type":type(exc).__name__}
        json.dump(report, out, sort_keys=True, indent=2)
    print(report["status"], output.name, digest(output))
    return int(report["status"] != "PASS")

if __name__ == "__main__":
    raise SystemExit(main())
