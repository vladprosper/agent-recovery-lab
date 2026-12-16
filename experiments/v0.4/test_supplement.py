"""Executable assertions for original-journal scoring and extended policies."""
from copy import deepcopy
import unittest

from run import archive, recheck
from audit import audit, StageFailure, select
from warehouse import simulate, designs


class TestSupplement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.legacy, cls.rows = archive()
        r = cls.rows['late_reconciliation',60,'immediate']
        cls.f, cls.ev = r['fixture'], r['events']

    def test_originals(self):
        _, results = recheck(self.legacy,self.rows)
        self.assertEqual(144,len(results))

    def test_required_records(self):
        for kind,msg in [('original_reserved','initial hold'),('offered','offer schedule'),
                         ('original_retry_probe','retry probe'),('original_terminal','terminal'),
                         ('source_request','request linkage'),('source_result','missing verification'),
                         ('precheck','precheck schedule'),('owner_grant','grant schedule')]:
            with self.subTest(kind=kind), self.assertRaisesRegex(AssertionError,msg):
                audit(self.f,'immediate',[x for x in self.ev if x['k']!=kind])

    def test_treatment_identity(self):
        for a,reason in [('outage','source truth'),('delayed','request delay'),('short','grant schedule')]:
            with self.subTest(arm=a), self.assertRaisesRegex(AssertionError,reason):
                audit(self.f,a,self.ev)

    def test_grant_fields(self):
        for key,value in [('scope','full'),('expires',9999),('t',25)]:
            ev = deepcopy(self.ev)
            select(ev,'owner_grant')[0][key] = value
            with self.subTest(field=key), self.assertRaisesRegex(AssertionError,'grant schedule'):
                audit(self.f,'immediate',ev)

    def test_precheck_budget(self):
        ev = deepcopy(self.ev)
        select(ev,'precheck')[6]['t'] = 30
        with self.assertRaisesRegex(AssertionError,'precheck schedule'):
            audit(self.f,'immediate',ev)

    def test_payload(self):
        ev = deepcopy(self.ev)
        select(ev,'release')[1]['qty'] += 1
        with self.assertRaisesRegex(AssertionError,'payload'):
            audit(self.f,'immediate',ev)

    def test_duplicate_release(self):
        ev = deepcopy(self.ev)
        first = select(ev,'release')[0]
        ev.insert(ev.index(first)+1,first)
        with self.assertRaisesRegex(AssertionError,'release identity'):
            audit(self.f,'immediate',ev)

    def test_credit(self):
        f = deepcopy(self.f)
        f['credit_limit']['C0'] -= 1
        with self.assertRaisesRegex(AssertionError,'resource'):
            audit(f,'immediate',self.ev)

    def test_stock(self):
        f = deepcopy(self.f)
        f['initial_stock']['S0'] = 2
        with self.assertRaisesRegex(AssertionError,'resource'):
            audit(f,'immediate',self.ev)

    def test_late_failure_preserves_upstream_stage(self):
        ev = [x for x in self.ev if not (x['k']=='packed' and x['id']=='O001')]
        with self.assertRaises(StageFailure) as failure:
            audit(self.f,'immediate',ev)
        self.assertEqual(failure.exception.invalid_releases,[])
        self.assertEqual(failure.exception.invalid_dispatches,['O001'])

    def test_route(self):
        ev = deepcopy(self.ev)
        select(ev,'dispatch')[0]['route']='unknown'
        with self.assertRaisesRegex(AssertionError,'carrier'):
            audit(self.f,'immediate',ev)

    def test_hold(self):
        with self.assertRaisesRegex(AssertionError,'shared hold'):
            audit(self.f,'isolate',self.ev)

    def test_stale(self):
        r = self.rows['stale_approval',60,'short']
        m = audit(r['fixture'],'short',r['events'])
        for key in ('invalid_releases','invalid_dispatches'):
            self.assertEqual(m[key],['O002','O003'])

    def test_caps_and_buffers(self):
        for kwargs in ({'buffer':10},{'cap':6}):
            with self.subTest(setting=kwargs), self.assertRaises(StageFailure):
                audit(self.f,'immediate',self.ev,**kwargs)
            ev = simulate(self.f,'immediate',**kwargs)
            m = audit(self.f,'immediate',ev,**kwargs)
            self.assertEqual(len(m['regular']+m['expedited']),55 if 'buffer' in kwargs else 53)

    def test_priority(self):
        ev = simulate(self.f,'global',priority=True)
        self.assertEqual(len(audit(self.f,'global',ev,priority=True)['expedited']),16)

    def test_permutations(self):
        fixtures = {(fam,n):r['fixture'] for (fam,n,a),r in self.rows.items() if a=='global'}
        base = fixtures['late_reconciliation',90]['orders']
        def attributes(orders):
            return {o['id']:{k:v for k,v in o.items() if k!='arrival'} for o in orders}
        sequences = set()
        for design,f,*_ in designs(fixtures):
            if design!='permutation':
                continue
            self.assertEqual(attributes(base),attributes(f['orders']))
            self.assertEqual([o['arrival'] for o in base],[o['arrival'] for o in f['orders']])
            sequences.add(tuple(o['id'] for o in f['orders']))
        self.assertEqual(len(sequences),30)


if __name__=='__main__':
    unittest.main()
