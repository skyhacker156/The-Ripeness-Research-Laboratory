"""Reproduce descriptive XMP-001 inventory checks from fixed public artifacts."""
import argparse
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
import json
from pathlib import Path

E15_COMMENT = 7264442297
E15_LOCATOR = (
    "https://github.com/skyhacker156/The-Ripeness-Research-Laboratory/"
    "issues/1#issuecomment-7264442297"
)
E17_SHA = "1abc94993bb3841a4ac3c835025904e5eab0fead97c0cb4e39f6eb45d5a7fc89"
E17_SOURCE = "E17_DISCOVERY_RESULT.json"


def percent(numerator, denominator):
    return str((Decimal(numerator) * 100 / denominator)
               .quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def summarize(root):
    raw = (root / E17_SOURCE).read_bytes()
    if sha256(raw).hexdigest() != E17_SHA:
        raise ValueError("E17 source bytes do not match the pinned inventory input")
    evidence = json.loads(raw)
    btc = [row for row in evidence["rows"] if row["symbol"] == "BTC/USD"]
    by_size = {}
    for notional in sorted({row["notional"] for row in btc}):
        rows = [row for row in btc if row["notional"] == notional]
        slots = {(row["slot"], row["exit_slot"]) for row in rows}
        if len(rows) != 11 or len(slots) != len(rows):
            raise ValueError("unexpected BTC/USD window population")
        by_size[str(notional)] = dict(sorted(Counter(row["status"] for row in rows).items()))

    # The public E15 receipt contains aggregate counts only. This literal
    # transcription avoids requiring a network request to reproduce the ratios.
    scheduled, alpaca, coinbase = 10115, 793, 9467
    return {
        "scope": "descriptive coverage arithmetic and published E17 row counts",
        "E15": {
            "comment_id": E15_COMMENT,
            "source": E15_LOCATOR,
            "claim_basis": "COMPUTED from DOCUMENTED aggregate counts",
            "positive_volume_minutes": {"Alpaca": alpaca, "Coinbase": coinbase},
            "reported_denominator_each": scheduled,
            "positive_volume_pct": {"Alpaca": percent(alpaca, scheduled),
                                    "Coinbase": percent(coinbase, scheduled)},
            "difference_percentage_points": percent(coinbase - alpaca, scheduled),
        },
        "E17": {
            "source": E17_SOURCE,
            "sha256": E17_SHA,
            "claim_basis": "COMPUTED on published derived rows",
            "btc_usd_status_counts_by_usd_notional": by_size,
            "limitations": "Repeated and overlapping windows at four sizes, no source archive",
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    print(json.dumps(summarize(args.root), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
