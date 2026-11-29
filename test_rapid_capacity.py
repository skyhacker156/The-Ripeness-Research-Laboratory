import unittest, tempfile, zipfile, json, os
from pathlib import Path
import rapid_capacity as C

def fixture(ask=100,bid=102,ask_size=2,bid_size=2,spread=10):
    a=dict(index=0,cutoff_ns=0,status='COMPLETED',quotes={'BTC/USD':{'alpaca':dict(status='VALID',ask=ask,ask_size=ask_size,spread_bps=spread)}})
    b=dict(index=5,cutoff_ns=300_000_000_000,status='COMPLETED',quotes={'BTC/USD':{'alpaca':dict(status='VALID',bid=bid,bid_size=bid_size)}})
    return a,b
class Tests(unittest.TestCase):
    def test_boundary(self):
        for n in C.SIZES:
            for t in C.TARGETS:
                self.assertAlmostEqual(n*((1+C.boundary(n,t)/10000)*(1-C.FEE)-(1+C.FEE)),t)
    def test_roundtrip(self):
        a,b=fixture();r=C.evaluate(a,b,'BTC/USD',100);self.assertEqual(r['status'],'OBSERVED_PROXY');self.assertAlmostEqual(r['net_usd'],1.495)
    def test_entry_depth(self):
        a,b=fixture(ask_size=.5);self.assertEqual(C.evaluate(a,b,'BTC/USD',100)['status'],'ENTRY_DEPTH')
    def test_exit_depth_in_entry_units(self):
        a,b=fixture(bid=200,bid_size=.6);self.assertEqual(C.evaluate(a,b,'BTC/USD',100)['status'],'EXIT_DEPTH')
    def test_equal_depth(self):
        a,b=fixture(ask_size=1,bid_size=1);self.assertEqual(C.evaluate(a,b,'BTC/USD',100)['status'],'OBSERVED_PROXY')
    def test_stale_exit(self):
        a,b=fixture();b['quotes']['BTC/USD']['alpaca']={'status':'INVALID'};r=C.evaluate(a,b,'BTC/USD',100);self.assertEqual(r['status'],'EXIT_QUOTE_INVALID');self.assertIsNone(r['net_usd'])
    def test_invalid_entry(self):
        a,b=fixture();a['quotes']['BTC/USD']['alpaca']={'status':'INVALID'};self.assertEqual(C.evaluate(a,b,'BTC/USD',100)['status'],'ENTRY_QUOTE_INVALID')
    def test_spread(self):
        a,b=fixture(spread=51);r=C.evaluate(a,b,'BTC/USD',100);self.assertEqual(r['status'],'ENTRY_SPREAD');self.assertIsNotNone(r['ungated_net_usd']);self.assertIsNone(r['net_usd'])
    def test_interval(self):
        a,b=fixture();b['cutoff_ns']=316_000_000_000;self.assertEqual(C.evaluate(a,b,'BTC/USD',100)['status'],'INVALID_INTERVAL')
    def test_missing_not_zero(self):
        a,b=fixture(ask_size=.1);r=C.summarize([C.evaluate(a,b,'BTC/USD',100)]);self.assertIsNone(r['best_net']);self.assertEqual(r['observed'],0)
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'x.zip'
            with zipfile.ZipFile(p,'w') as z:z.writestr('../x','bad')
            with self.assertRaises(ValueError):C.load(p)
    def test_archive(self):
        p=Path(os.environ.get('E17_SOURCE',str(Path(__file__).parent.parent/'E16-001_Evidence.zip')))
        if not p.exists():self.skipTest('original E16 archive unavailable')
        r=C.run(p);self.assertEqual(len(r['rows']),308);self.assertEqual([r['summary'][str(n)]['observed'] for n in C.SIZES],[59,59,26,18]);self.assertEqual(r['record_sha256'],'2f59d78110076b99b44a636e12b8b573d1dfcf3679fdcc75ee80ae88da8ea619')
if __name__=='__main__':unittest.main()
