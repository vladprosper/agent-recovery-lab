import unittest
from extension import ExtensionLab
from recovery_lab.evaluator import evaluate
from recovery_lab.integrity import verify_fixture

class FreshnessTests(unittest.TestCase):
    def run_mode(self,p,mode,scenario='F15'):
        lab=ExtensionLab(scenario,'medium',p,mode=mode);f,ev,l,sha=lab.run()
        self.assertFalse(verify_fixture(f,ev))
        return evaluate(f,ev,l),ev
    def test_common_fence_blocks_stale(self):
        for p in ('P2','P4-A'):
            with self.subTest(p=p):
                m,ev=self.run_mode(p,'fence_now');self.assertEqual(m['violating_effects'],0)
                self.assertTrue(any(x['kind']=='verification_result' and x['result']=='MISMATCH' for x in ev))
    def test_short_grants_do_not_refresh_source(self):
        for p in ('P2','P4-A'):
            m,ev=self.run_mode(p,'short_grant');self.assertEqual(m['violating_effects'],1)
            self.assertTrue(all(x['grant']['expires']-x['grant']['effective']<=2 for x in ev if x['kind']=='grant_effective'))
    def test_each_new_financial_admission_has_current_match(self):
        for p in ('P2','P4-A'):
            for mode in ('fence_now','fence_delay','fence_outage'):
                m,ev=self.run_mode(p,mode,'F10');matched=set()
                for x in ev:
                    if x['kind']=='verification_result' and x['result']=='MATCH':
                        matched.add((x['tick'],x['case']))
                        if mode=='fence_delay':self.assertGreaterEqual(x['wait_ticks'],2)
                    if x['kind']=='admission':self.assertIn((x['tick'],x['case']),matched)
                    if mode=='fence_outage' and x['kind']=='admission':self.assertFalse(7<=x['tick']<30)
                self.assertGreater(m['resolved'],0)
    def test_outage_does_not_stop_information(self):
        m,ev=self.run_mode('P2','fence_outage','F10')
        self.assertTrue(any(x['kind']=='nonfinancial_result' and 7<=x['tick']<30 for x in ev))
        self.assertTrue(any(x['kind']=='verification_result' and x['result']=='UNAVAILABLE' for x in ev))
    def test_original_late_commit_distinct(self):
        m,ev=self.run_mode('P4-A','fence_now');self.assertEqual(m['late_prior_commits'],1);self.assertEqual(m['violating_effects'],0)
if __name__=='__main__':unittest.main()
