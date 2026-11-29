import unittest, tempfile, json, pathlib, zipfile
import rapid_regime as R
from pathlib import Path
BASE=Path(__file__).resolve().parent

def row(s,g,c=50,grp='QUALIFIED'):
    return {'symbol':s,'gross_bps':g,'net_bps':None if g is None else g-c,'cost_bps':c,'group':grp}
class Controls(unittest.TestCase):
    def test_seal(self):
        self.assertEqual(R.checked(R.canonical(R.seal({'a':1})))['a'],1)
    def test_seal_tamper(self):
        x=R.seal({'a':1});x['a']=2
        with self.assertRaises(ValueError):R.checked(R.canonical(x))
    def test_archive_wrong_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.zip';p.write_bytes(b'bad')
            with self.assertRaises(ValueError):R.archive(p,R.E11)
    def test_manifest(self):
        self.assertEqual(R.manifests({'x/a':b'a','x/SHA256SUMS.txt':(R.sha(b'a')+'  a\n').encode()}),{'x/a':b'a'})
    def test_manifest_tamper(self):
        with self.assertRaises(ValueError):R.manifests({'a':b'b','SHA256SUMS.txt':(R.sha(b'a')+'  a\n').encode()})
    def test_duplicate_symbols(self):
        with self.assertRaises(ValueError):R.index([{'symbol':'A'},{'symbol':'A'}])
    def test_leave_self_out(self):
        a=[row('BTC/USD',10),row('A',20),row('B',-10)];R.compare(a)
        self.assertEqual(a[1]['peer_median_gross_bps'],0);self.assertEqual(a[1]['excess_peer_bps'],20);self.assertEqual(a[1]['excess_btc_bps'],10);self.assertIsNone(a[0]['excess_btc_bps'])
    def test_relative_win_not_profit(self):
        a=[row('BTC/USD',10),row('A',20)];R.compare(a);g=R.group(a[1:]);self.assertEqual(g['relative_btc_wins_but_nonpositive_net'],1);self.assertEqual(g['net_bps']['positive'],0)
    def test_missing_not_zero(self):
        a=[row('BTC/USD',None),row('A',20),row('B',None)];R.compare(a);self.assertIsNone(a[1]['excess_btc_bps']);self.assertIsNone(a[1]['excess_peer_bps']);self.assertEqual(R.group(a)['missing'],2)
    def test_empty_group(self):self.assertIsNone(R.group([])['net_bps']['median'])
    def test_bad_decomposition(self):
        a=[row('BTC/USD',10),row('A',20)];a[1]['net_bps']=100
        with self.assertRaises(ValueError):R.compare(a)
    def test_tie_not_win(self):
        a=[row('BTC/USD',10),row('A',10)];R.compare(a);self.assertEqual(R.group(a)['excess_peer_bps']['positive'],0)
    def test_archive_reproduction(self):
        paths=[BASE.parent,BASE,Path.home()/'Desktop']
        p=next((x for x in paths if (x/'E11-001_Evidence.zip').exists() and (x/'E06-002_Evidence.zip').exists()),None)
        if p is None:self.skipTest('original private archives not available')
        r=R.analyse(p/'E11-001_Evidence.zip',p/'E06-002_Evidence.zip');self.assertEqual(r['status'],'COMPLETE');self.assertEqual(len(r['rows']),306);self.assertEqual(r['summary']['15']['QUALIFIED']['net_bps']['median'],-99.66);self.assertEqual(r['summary']['15']['equal_slot_mean_net_median_gap'],4.6425);self.assertEqual(r,json.loads((BASE/'E12_DISCOVERY_SUMMARY.json').read_bytes()))
if __name__=='__main__':unittest.main()
