"""Synthetic tests only. No real archive is read. Run: python3 -B -m unittest discover -s hfx001"""
import ast
import contextlib
import io
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from unittest import mock
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hfx001 as h


def text(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def flat(price=100):
    return {t: (D(price), D(price)) for t in range(h.START, h.END, h.SLOT)}


def with_moves(length, bps):
    """Every window of `length` moves by the next value of `bps`; everything else is flat at 100."""
    bars = flat()
    for i, s in enumerate(range(h.START, h.END, length)):
        e = s + length - h.SLOT
        bars[e] = (bars[e][0], 100 * (1 + D(bps[i % len(bps)]) / 10000))
    return bars


def build(folder, bars, edit_report=None, edit_log=None):
    folder.mkdir()
    log = [{"url": h.BARS_URL + urlencode({"start": "2015-01-01T00:00:00Z", "limit": 1}), "status": 200, "file": "x"},
           {"url": "https://data.alpaca.markets/v1beta3/crypto/us/quotes?limit=1000", "status": 200, "file": "x"},
           {"url": "https://docs.alpaca.markets/docs/crypto-fees", "status": 403, "error_class": "http_403"}]
    for low in range(h.START, h.END, h.CHUNK):
        high, name = min(low + h.CHUNK, h.END), f"response-{len(log):05}.bin"
        rows = [{"t": text(t), "o": float(o), "c": float(c), "h": float(max(o, c)), "l": float(min(o, c))}
                for t, (o, c) in sorted(bars.items()) if low <= t <= high]         # inclusive end, as the API returns
        (folder / name).write_text(json.dumps({"bars": {"BTC/USD": rows}, "next_page_token": None}))
        log.append({"url": h.BARS_URL + urlencode({"symbols": "BTC/USD", "start": text(low), "end": text(high),
                    "limit": 1000, "sort": "asc", "timeframe": "5Min"}), "status": 200, "error_class": None, "file": name})
    report = {"status": "collected", "report_version": 5, "symbol": "BTC/USD", "implementation_sha256": h.ENGINE,
              "window": {"start_utc": text(h.START), "end_utc": text(h.END)},
              "bars": {"present": len(bars), "raw_defective_rows": 0},
              "quotes": {"latencies_seconds": {"10": {"spread_bps": {"p50": "2.675214481"}}}}}
    for edit, target in ((edit_report, report), (edit_log, log)):
        if edit:
            edit(target)
    (folder / "requests.jsonl").write_text("\n".join(map(json.dumps, log)) + "\n")
    (folder / "report.json").write_text(json.dumps(report))
    body = json.dumps({f.name: sha256(f.read_bytes()).hexdigest() for f in folder.iterdir()}).encode()
    (folder / "seal.json").write_bytes(body)
    return sha256(body).hexdigest()


class Mathematics(unittest.TestCase):
    def test_constants(self):
        self.assertEqual((text(h.START), text(h.END)), ("2026-09-01T00:00:00Z", "2026-11-30T00:00:00Z"))
        self.assertEqual(h.COSTS, {"A_constant": D("75.73"), "B_btc": D("52.67521448"),
                                   "fee_20": D("22.67521448"), "fee_0": D("2.67521448")})
        self.assertEqual((h.LIMIT, h.COVERAGE), (D("0.10"), D("0.95")))

    def test_window_counts_endpoints_and_sign_discarded(self):
        for length, n in ((3600, 2160), (14400, 540), (86400, 90)):
            values, expected = h.moves(with_moves(length, [30, -30]), length)
            self.assertEqual((len(values), expected, set(values)), (n, n, {D(30)}))

    def test_interior_prices_and_first_close_are_ignored(self):
        bars = flat()
        for t in bars:
            if t % 3600 == 1800:
                bars[t] = (D(500), D(900))
            if t % 3600 == 0:
                bars[t] = (D(100), D(700))
        self.assertEqual(set(h.moves(bars, 3600)[0]), {D(0)})

    def test_missing_endpoint_drops_window_but_missing_interior_does_not(self):
        bars = flat()
        del bars[h.START], bars[h.START + 3600 * 2 - h.SLOT], bars[h.START + 3600 * 5 + 600]
        self.assertEqual(len(h.moves(bars, 3600)[0]), 2158)

    def test_top_count_is_ceiling_and_mean_is_of_largest(self):
        bars = with_moves(86400, [1000] * 9 + [10] * 81)
        del bars[h.START + 89 * 86400]                              # 89 valid, so ceil(8.9) = 9
        day = h.screen(bars)["horizons"]["24h"]
        self.assertEqual((day["valid"], day["top_count"], day["cells"]["top"]["mean_abs_bp"]), (89, 9, "1000.00"))

    def test_verdicts_and_exact_boundary(self):
        just = D("526.7521448")
        for bps, b, a in (([1], "STOP", "STOP"), ([just], "FEASIBLE", "STOP"), ([just - D("0.0001")], "STOP", "STOP"),
                          ([just] * 9 + [0] * 81, "NARROW", "STOP"), ([758], "FEASIBLE", "FEASIBLE"),
                          ([-758], "FEASIBLE", "FEASIBLE")):
            r = h.screen(with_moves(86400, bps))
            self.assertEqual((r["verdict"], r["by_arm"]["A_constant"], r["cost_model_changed_verdict"]), (b, a, a != b))

    def test_any_verdict_horizon_can_pass(self):
        self.assertEqual(h.screen(with_moves(3600, [600]))["verdict"], "FEASIBLE")

    def test_sensitivity_never_sets_the_verdict(self):
        r = h.screen(with_moves(86400, [300]))                      # passes at 0 and 20 bp fees only
        cell = r["horizons"]["24h"]["cells"]["all"]
        self.assertTrue(cell["fee_0"]["pass"] and cell["fee_20"]["pass"])
        self.assertEqual(r["verdict"], "STOP")

    def test_coverage_floor(self):
        for missing, ok in ((4, True), (5, False)):                 # 86/90 passes, 85/90 fails
            bars = with_moves(86400, [1])
            for i in range(missing):
                del bars[h.START + i * 86400]
            if ok:
                h.screen(bars)
            else:
                with self.assertRaisesRegex(h.Refused, "INSUFFICIENT: 24h"):
                    h.screen(bars)


class Run(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        protocol = self.dir / "protocol.md"
        protocol.write_text("synthetic")
        for p in (mock.patch.object(h, "PROTOCOL", protocol),):
            p.start()
            self.addCleanup(p.stop)

    def go(self, bars=None, *, seal=None, tamper=None, **edits):
        bars = with_moves(86400, [40, -90]) if bars is None else bars
        archive, self.out = self.dir / "a", self.dir / "out.json"
        real = build(archive, bars, **edits)
        if tamper:
            tamper(archive)
        with mock.patch.object(h, "BARS", len(bars)), mock.patch.object(h, "SEAL", seal or real):
            return self.call(archive)

    def call(self, archive, **over):
        pins = {"protocol": h.lf_hash(h.PROTOCOL), "script": h.lf_hash(Path(h.__file__)), **over}
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = h.main(["--archive", str(archive), "--output", str(self.out), "--protocol-sha256", pins["protocol"],
                           "--script-sha256", pins["script"]])
        return code, said.getvalue()

    def refused(self, reason, **kw):
        code, said = self.go(**kw)
        self.assertEqual(code, 2, said)
        self.assertIn(reason, said)
        self.assertFalse(self.out.exists())

    def test_complete_run_output_is_aggregate_only_and_one_use(self):
        code, said = self.go()
        result = json.loads(self.out.read_text())
        self.assertEqual((code, result), (0, json.loads(said)))
        self.assertEqual(set(result), {"status", "verdict", "by_arm", "cost_model_changed_verdict", "horizons",
                                       "experiment", "seal", "protocol", "script"})
        self.assertEqual(result["horizons"]["24h"]["cells"]["all"]["mean_abs_bp"], "65.00")
        self.assertNotIn("-", json.dumps(result["horizons"]))       # no signed number
        before = self.out.read_bytes()
        self.assertIn("already used", self.call(self.dir / "a")[1])
        self.assertEqual(self.out.read_bytes(), before)

    def test_sign_flip_gives_identical_output_numbers(self):
        a = h.screen(with_moves(86400, [40, -90]))
        self.assertEqual(a, h.screen(with_moves(86400, [-40, 90])))

    def test_seal_and_content_tampering(self):
        self.refused("seal does not match", seal="0" * 64)

    def test_changed_file(self):
        self.refused("hash mismatch", tamper=lambda a: (a / "response-00003.bin").write_text("{}"))

    def test_extra_file(self):
        self.refused("files differ", tamper=lambda a: (a / "extra").write_text(""))

    def test_failed_collection(self):
        self.refused("version 5", edit_report=lambda r: r.update(status="failed"))

    def test_wrong_engine(self):
        self.refused("engine", edit_report=lambda r: r.update(implementation_sha256={}))

    def test_wrong_window(self):
        self.refused("window", edit_report=lambda r: r["window"].update(end_utc="2026-12-01T00:00:00Z"))

    def test_wrong_count(self):
        self.refused("bar counts", edit_report=lambda r: r["bars"].update(present=1))

    def test_wrong_spread(self):
        self.refused("spread", edit_report=lambda r: r["quotes"]["latencies_seconds"]["10"]["spread_bps"].update(p50="2.7"))

    def test_failed_bar_request(self):
        self.refused("failed bar request", edit_log=lambda g: g[5].update(status=500))

    def test_missing_chunk(self):
        self.refused("sealed count", edit_log=lambda g: g.pop())

    def test_repeated_chunk(self):
        self.refused("duplicated", edit_log=lambda g: g.append(g[-1]))

    def test_unexpected_chunk(self):
        self.refused("bad bar chunk", edit_log=lambda g: g[3].update(url=g[3]["url"].replace("2026-09-01", "2026-08-31")))

    def test_invalid_prices(self):
        bars = flat()
        bars[h.START] = (D(0), D(1))
        self.refused("invalid bar prices", bars=bars)

    def test_wrong_pins(self):
        self.go()
        self.out.unlink()
        for key in ("protocol", "script"):
            code, said = self.call(self.dir / "a", **{key: "0" * 64})
            self.assertEqual((code, self.out.exists()), (2, False))
            self.assertIn(key + " is not", said)

    def test_output_inside_archive(self):
        archive = self.dir / "a"
        build(archive, flat())
        self.out = archive / "out.json"
        self.assertIn("outside the archive", self.call(archive)[1])

    def test_archive_change_during_run_voids_the_result(self):
        original = h.screen

        def meddle(bars):
            (self.dir / "a" / "extra").write_text("")
            return original(bars)
        with mock.patch.object(h, "screen", meddle):
            code, said = self.go()
        self.assertEqual(code, 3)
        self.assertNotIn("verdict", said)

    def test_low_coverage_gives_no_verdict(self):
        bars = with_moves(86400, [40])
        for i in range(5):
            del bars[h.START + i * 86400]
        code, said = self.go(bars=bars)
        self.assertEqual(code, 3)
        self.assertIn("INSUFFICIENT", said)
        self.assertNotIn("mean_abs", said)


class Scope(unittest.TestCase):
    def test_size_and_imports(self):
        source = Path(h.__file__).read_text()
        self.assertLessEqual(len(source.splitlines()), 150)
        names = {n.module if isinstance(n, ast.ImportFrom) else a.name for n in ast.walk(ast.parse(source))
                 if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        self.assertEqual(names, {"argparse", "json", "re", "sys", "datetime", "decimal", "hashlib", "pathlib", "urllib.parse"})


if __name__ == "__main__":
    unittest.main()
