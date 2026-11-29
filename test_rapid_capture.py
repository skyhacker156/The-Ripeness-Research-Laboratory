import unittest, math, json, tempfile
from pathlib import Path
import rapid_capture as m

def row(g, cost=60, sym='TEST/USD'):
    return {'symbol':sym,'gross_bps':g,'cost_bps':cost,'recorded_net_bps':{h:None if x is None else x-cost for h,x in g.items()}}

class Capture(unittest.TestCase):
    def test_full_capture(self): self.assertEqual(m.capture(100,60,1),40)
    def test_partial_capture(self): self.assertEqual(m.capture(100,60,.5),-10)
    def test_negative_not_attenuated(self): self.assertEqual(m.capture(-30,60,.25),-90)
    def test_invalid_inputs(self):
        for args in [(float('nan'),60,1),(100,-1,1),(100,60,1.01),(-10000,60,1),(True,60,1)]:
            with self.assertRaises(ValueError):m.capture(*args)
    def test_delay_ratio_not_subtraction(self):
        self.assertAlmostEqual(m.delay(100,200,60),10000*(1.02/1.01-1)-60)
        self.assertNotAlmostEqual(m.delay(100,200,60),40)
    def test_delay_after_fall(self): self.assertGreater(m.delay(-200,0,60),0)
    def test_delay_invalid(self):
        with self.assertRaises(ValueError):m.delay(-10000,100,60)
    def test_missing_matched_pairs(self):
        s=m.summarize([row({'5':None,'15':100,'30':0}),row({'5':0,'15':100,'30':0})])
        self.assertEqual(s['capture']['15']['stress']['1']['observed'],2)
        self.assertEqual(s['fixed_exit_delays']['5->15']['baseline']['observed'],1)
        self.assertEqual(s['fixed_exit_delays']['5->15']['missing'],1)
    def test_retention_and_rescue(self):
        s=m.summarize([row({'5':100,'15':110,'30':0}),row({'5':0,'15':100,'30':0}),row({'5':-200,'15':0,'30':0})])['fixed_exit_delays']['5->15']
        self.assertEqual((s['baseline']['positive'],s['delayed']['positive'],s['retained_positive'],s['lost_positive'],s['newly_positive']),(2,2,1,1,1))
    def test_zero_and_target(self):
        s=m.summarize([row({'5':60,'15':65,'30':None})]); self.assertEqual(s['capture']['5']['stress']['1']['positive'],0)
        self.assertEqual(s['target_counts_full_capture']['15']['3000'],{'1':1,'3':0});self.assertEqual(s['target_counts_full_capture']['15']['150'],{'1':0,'3':0})
    def test_empty(self):
        s=m.summarize([]);self.assertIsNone(s['fixed_exit_delays']['5->15']['positive_retention_fraction']);self.assertIsNone(s['capture']['5']['stress']['1']['median_net_bps'])
    def test_discovery_archive(self):
        root=Path(__file__).resolve().parent.parent; a,b=root/'runfiles.zip',root/'sentinel_forward_I7.zip'
        if not (a.is_file() and b.is_file()):self.skipTest('original archives not present in parent')
        r=m.evaluate(a,b); self.assertEqual(r['input_evidence']['verified_files'],{'scans':34,'outcomes':11});s=r['summaries']['all_valid'];self.assertEqual(s['records'],211)
        self.assertEqual([sum(s['capture'][h]['stress'][str(f)]['positive'] for h in m.HORIZONS) for f in m.FRACTIONS],[17,7,0,0]);self.assertEqual(s['fixed_exit_delays']['5->15']['retained_positive'],2)
        self.assertEqual(r['summaries']['evaluated']['fixed_exit_delays']['5->15']['retained_positive'],1)
        self.assertEqual(r,json.loads(Path(__file__).with_name('E07_DISCOVERY_SUMMARY.json').read_text(encoding='utf-8')))
if __name__=='__main__':unittest.main()
