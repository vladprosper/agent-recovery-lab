import unittest, copy
from fulfillment import *
class Tests(unittest.TestCase):
    def get(self,f='late_reconciliation',arm='immediate',n=60):
        fx=fixture(f,n);e=simulate(fx,arm);return fx,e,evaluate(fx,e,arm)
    def test_fixture(self):
        for f in FAMILIES:
            for n in LOADS:
                x=fixture(f,n);self.assertEqual(len(x['orders']),n);self.assertEqual(len(set(o['id'] for o in x['orders'])),n);self.assertTrue(all(0<=o['arrival']<=150 for o in x['orders']))
    def test_global_no_release_before_full(self):
        f,e,m=self.get(arm='global');self.assertFalse(any(x['k']=='release' and x['t']<215 for x in e));self.assertEqual(m['regular'],[])
    def test_restricted_precheck_only(self):
        f,e,m=self.get(arm='restricted');self.assertGreater(m['prechecks_before_cutoff'],0);self.assertEqual(m['legit_release_cutoff'],0)
    def test_stale_cached(self):
        f,e,m=self.get('stale_approval','cached');self.assertEqual(m['invalid_releases'],['O002','O003']);self.assertEqual(m['invalid_dispatches'],['O002','O003'])
    def test_short_same_failure(self):
        f,e,m=self.get('stale_approval','short');self.assertEqual(len(m['invalid_releases']),2)
    def test_source_fence(self):
        f,e,m=self.get('stale_approval');self.assertEqual(m['violations'],[]);self.assertFalse({'O002','O003'}&set(m['regular']))
    def test_delay(self):
        f,e,m=self.get(arm='delayed');req={x['id']:x['t'] for x in e if x['k']=='source_request'};self.assertTrue(all(x['t']>=req[x['id']]+10 for x in e if x['k']=='release'))
    def test_outage(self):
        f,e,m=self.get(arm='outage');self.assertFalse(any(x['k']=='release' and 35<=x['t']<150 for x in e))
    def test_original_commit(self):
        f,e,m=self.get('late_original_release');self.assertEqual(len([x for x in e if x['k']=='original_late_release']),1);self.assertEqual(m['original_retry_admitted'],0);self.assertEqual(m['resource_violations'],[])
    def test_unresolved(self):
        f,e,m=self.get('unresolved');self.assertTrue(m['end_original_reserved']);self.assertGreater(len(m['regular']),0)
    def test_tight_resources(self):
        for a in ARMS:
            f,e,m=self.get('tight_resources',a);self.assertFalse(m['resource_violations'])
    def test_deterministic(self):
        f,e,m=self.get();self.assertEqual(e,simulate(f,'immediate'))
    def test_mutation_duplicate(self):
        f,e,m=self.get();ix=next(i for i,x in enumerate(e) if x['k']=='release');e.insert(ix+1,e[ix].copy());self.assertTrue(any(v[0]=='duplicate_release' for v in evaluate(f,e,'immediate')['violations']))
    def test_mutation_missing_fence(self):
        f,e,m=self.get();i=next(x['id'] for x in e if x['k']=='release');e=[x for x in e if not(x['k']=='source_result' and x['id']==i)];self.assertIn(('missing_source_match',i),map(tuple,evaluate(f,e,'immediate')['violations']))
    def test_mutation_unpacked(self):
        f,e,m=self.get();i=next(x['id'] for x in e if x['k']=='dispatch');e=[x for x in e if not(x['k']=='packed' and x['id']==i)];self.assertIn(('dispatch_without_pack_or_duplicate',i),map(tuple,evaluate(f,e,'immediate')['violations']))
    def test_mutation_resource(self):
        f,e,m=self.get();o=next(x for x in e if x['k']=='release');f['credit_limit'][o['client']]=f['initial_credit'][o['client']];self.assertTrue(evaluate(f,e,'immediate')['resource_violations'])
    def test_mutation_wrong_payload(self):
        f,e,m=self.get();x=next(x for x in e if x['k']=='release');x['qty']+=1;self.assertIn(('payload',x['id']),map(tuple,evaluate(f,e,'immediate')['violations']))
    def test_mutation_cutoff(self):
        f,e,m=self.get();x=next(x for x in e if x['k']=='dispatch' and x['route']=='regular');x['t']=245;self.assertIn(('cutoff',x['id']),map(tuple,evaluate(f,e,'immediate')['violations']))
    def test_warehouse_capacity(self):
        f,e,m=self.get(n=90);self.assertFalse(m['violations']);self.assertLess(len(m['regular']),m['legit_release_cutoff'])
if __name__=='__main__':unittest.main()
