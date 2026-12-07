"""HFX-001: BTC/USD horizon feasibility screen. Offline, one run, magnitudes only. See HFX001_PROTOCOL.md.
Never run on the real archive without the separate founder authorization in protocol section 7.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, getcontext
from hashlib import sha256
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

getcontext().prec = 50
SEAL = "bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5"
ENGINE = {"csl001_alpaca_probe.py": "419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644",
          "csl001_data_probe.py": "34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f"}
START, END = 1788220800, 1795996800                 # 2026-09-01 and 2026-11-30, 00:00 UTC; end exclusive
SLOT, CHUNK, BARS = 300, 3 * 86400, 25910
BARS_URL = "https://data.alpaca.markets/v1beta3/crypto/us/bars?"
SPREAD = Decimal("2.67521448")                      # bp; sealed median quoted spread at +10 s
COSTS = {"A_constant": Decimal("75.73"), "B_btc": SPREAD + 50, "fee_20": SPREAD + 20, "fee_0": SPREAD}
HORIZONS = {"1h": 3600, "4h": 14400, "24h": 86400}
LIMIT, COVERAGE = Decimal("0.10"), Decimal("0.95")
PROTOCOL = Path(__file__).resolve().parent.parent / "HFX001_PROTOCOL.md"


class Refused(Exception):
    """An admission or evidence condition failed. No outcome is produced."""


def need(ok, reason):
    if not ok:
        raise Refused(reason)


def lf_hash(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load(body):
    return json.loads(body, parse_float=Decimal)


def verify(folder, anchor):
    files = {f.name: f for f in folder.iterdir()}
    need(all(f.is_file() and not f.is_symlink() for f in files.values()), "nonregular archive entry")
    body = files.pop("seal.json").read_bytes()
    need(sha256(body).hexdigest() == anchor, "seal does not match the anchor")
    manifest = load(body)
    need(manifest.keys() == files.keys(), "archive files differ from the seal")
    need(all(sha256(files[n].read_bytes()).hexdigest() == d for n, d in manifest.items()), "archive file hash mismatch")


def admit(folder, anchor):
    verify(folder, anchor)
    report = load((folder / "report.json").read_bytes())
    window, bars = report["window"], report["bars"]
    need(report["status"] == "collected" and report["report_version"] == 5, "not a version 5 collection")
    need(report["symbol"] == "BTC/USD" and report["implementation_sha256"] == ENGINE, "wrong symbol or engine")
    need((stamp(window["start_utc"]), stamp(window["end_utc"])) == (START, END), "wrong archive window")
    need((bars["present"], bars["raw_defective_rows"]) == (BARS, 0), "bar counts differ from the protocol")
    spread = Decimal(report["quotes"]["latencies_seconds"]["10"]["spread_bps"]["p50"])
    need(abs(spread - SPREAD) <= Decimal("1e-8"), "sealed spread differs from the protocol")


def stamp(text):
    need(isinstance(text, str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", text), "bad timestamp")
    return int(datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())


def read_bars(folder):
    """Return {slot start: (open, close)} from the sealed five-minute bar responses. Quotes are never parsed."""
    out, last = {}, START - SLOT
    for line in (folder / "requests.jsonl").read_bytes().splitlines():
        entry = load(line)
        query = parse_qs(urlsplit(entry["url"]).query)
        if not entry["url"].startswith(BARS_URL) or query["limit"] == ["1"]:
            continue                                # quotes, the fee page and the history lookup
        need(entry.get("status") == 200 and entry.get("error_class") is None, "failed bar request")
        need(query["timeframe"] == ["5Min"] and query["symbols"] == ["BTC/USD"], "unexpected bar request")
        low, high = stamp(query["start"][0]), stamp(query["end"][0])
        need((low - START) % CHUNK == 0 and START <= low < END and high == min(low + CHUNK, END), "bad bar chunk")
        for row in (load((folder / entry["file"]).read_bytes())["bars"] or {}).get("BTC/USD", []):
            at = stamp(row["t"])
            if at == high:
                continue                            # inclusive request end; owned by the next chunk
            need(low <= at < high and at % SLOT == 0 and at > last, "bar misplaced, duplicated or out of order")
            o, h, l, c = (Decimal(row[k]) for k in "ohlc")
            need(0 < l <= min(o, c) and max(o, c) <= h, "invalid bar prices")
            out[at], last = (o, c), at
    need(len(out) == BARS, "bar rows differ from the sealed count")
    return out


def moves(bars, length):
    """Absolute endpoint moves in bp: first bar's open to last bar's close. The sign is discarded here."""
    pairs = [(bars.get(s), bars.get(s + length - SLOT)) for s in range(START, END, length)]
    return [abs(b[1] / a[0] - 1) * 10000 for a, b in pairs if a and b], len(pairs)


def screen(bars):
    table, verdicts = {}, {}
    for name, length in HORIZONS.items():
        values, expected = moves(bars, length)
        need(len(values) >= COVERAGE * expected, f"INSUFFICIENT: {name} coverage")
        top = sorted(values, reverse=True)[:-(-len(values) // 10)]      # ceil(n / 10) largest
        means = {"all": sum(values) / len(values), "top": sum(top) / len(top)}
        table[name] = {"expected": expected, "valid": len(values), "top_count": len(top), "cells": {
            key: {"mean_abs_bp": f"{m:.2f}", **{arm: {"capture": f"{c / m:.4f}", "pass": c <= LIMIT * m}
                                              for arm, c in COSTS.items()}} for key, m in means.items()}}
    for arm in ("A_constant", "B_btc"):
        passed = {key: any(row["cells"][key][arm]["pass"] for row in table.values()) for key in ("all", "top")}
        verdicts[arm] = "FEASIBLE" if passed["all"] else "NARROW" if passed["top"] else "STOP"
    return {"verdict": verdicts["B_btc"], "by_arm": verdicts, "cost_model_changed_verdict":
            len(set(verdicts.values())) > 1, "horizons": table}


def main(argv=None):
    ap = argparse.ArgumentParser(description="HFX-001 offline screen")
    for flag in ("--archive", "--output"):
        ap.add_argument(flag, type=Path, required=True)
    for flag in ("--protocol-sha256", "--script-sha256"):
        ap.add_argument(flag, required=True, help="copied from the founder authorization")
    args = ap.parse_args(argv)
    try:
        need(lf_hash(PROTOCOL) == args.protocol_sha256, "protocol is not the authorized text")
        need(lf_hash(Path(__file__)) == args.script_sha256, "script is not the authorized code")
        archive, output = args.archive.resolve(), args.output.resolve()
        need(archive != output and archive not in output.parents, "output must be outside the archive")
        need(not output.exists(), "output exists: the one run is already used")
        admit(archive, SEAL)
        bars = read_bars(archive)
        with output.open("x", encoding="utf-8") as stream:              # the run is used from this line on
            try:
                result = {"status": "COMPLETE", **screen(bars)}
                verify(archive, SEAL)
            except Exception as exc:
                result = {"status": "REFUSED", "reason": str(exc) if isinstance(exc, Refused) else type(exc).__name__}
            result.update(experiment="HFX-001", seal=SEAL, protocol=args.protocol_sha256, script=args.script_sha256)
            stream.write(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print(json.dumps(result, indent=1, sort_keys=True))
        return 0 if result["status"] == "COMPLETE" else 3
    except Exception as exc:
        print("REFUSED before the run:", str(exc) if isinstance(exc, Refused) else type(exc).__name__)
        return 2


if __name__ == "__main__":
    sys.exit(main())
