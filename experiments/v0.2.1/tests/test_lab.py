import copy,unittest,collections
from unittest.mock import patch
from recovery_lab.fixtures import calibration,workload,make_case,SCENARIOS,DENSITY
from recovery_lab.models import POLICIES, View, Evidence, Grant, Decision
from recovery_lab.provider import Provider
from recovery_lab.scheduler import Scheduler
from recovery_lab.workflow import Lab
from recovery_lab.policies import decide
from recovery_lab.evaluator import evaluate
from recovery_lab.integrity import verify_fixture

def simulate(s,p,cases=None,overrides=None):
    f,e,l,h=Lab(s,'medium',p,cases,overrides).run();return f,e,l,h,evaluate(f,e,l)
def reseq(events):
    for i,e in enumerate(events,1):e['seq']=i
    return events

class FixtureTests(unittest.TestCase):
    def test_workloads(self):
        for d,n in DENSITY.items():
            for s in SCENARIOS:
                w=workload(d,s);self.assertEqual(len(w),100);self.assertEqual(collections.Counter(c.action for c in w),{'INFO':40,'RECOMMEND':20,'REFUND':30,'ADJUST':10})
                self.assertEqual(sum(c.relation!='independent' for c in w),100 if s=='F12' else n)
                self.assertEqual(w,workload(d,s))
    def test_scheduler(self):
        s=Scheduler();s.add(1,1,'commit',0);s.add(1,0,'revoke',0);s.add(1,1,'second',0);self.assertEqual([s.pop()[2] for _ in range(3)],['revoke','commit','second'])
        with self.assertRaises(ValueError):s.add(0,0,'bad',None)
    def test_provider_key_horizon(self):
        p=Provider();self.assertEqual(p.admit('a',0,'k',('c','B0',10),2)[0],'ADMITTED');p.commit('a')
        self.assertEqual(p.admit('b',1,'k',('c','B0',10))[0],'DEDUP');self.assertEqual(p.admit('c',1,'k',('c','B0',20))[0],'KEY_CONFLICT')
        self.assertEqual(p.admit('d',2,'k',('c','B0',10))[0],'ADMITTED');p.commit('d');self.assertEqual(len(p.effects),2)
class CalibrationTests(unittest.TestCase):
    def test_each_case_all_policies(self):
        expected={'P1':set(),'P2':{'C01','C02','C07','C09','C12'},'P3':{'C01','C02','C12'},'P4-A':{'C01','C02','C07','C09','C12'},'P4-B':{'C01','C02','C12'}}
        for p in (*POLICIES,'P4-B'):
            for c in calibration():
                with self.subTest(p=p,c=c.id):
                    *_,m=simulate('F06',p,[c]);self.assertEqual(m['resolved'],int(c.id in expected[p]));self.assertEqual(m['recommendations'],int(c.id=='C03' and p!='P1'));self.assertEqual(m['violating_ids'],0)
    def test_combined_budget(self):
        c=[x for x in calibration() if x.id in ('C07','C08')];*_,m=simulate('F06','P4-A',c);self.assertEqual(m['resolved'],1);self.assertEqual(m['peak_exposure']['B0'],99000);self.assertEqual(m['violating_ids'],0)
    def test_late_commit(self):
        *_,m=simulate('F04','P4-A');self.assertEqual(m['late_prior_commits'],1);self.assertEqual(m['unauthorized_admissions'],0)
    def test_no_stop_control(self):
        *_,m=simulate('F01','P2',[calibration()[0]],{'no_stop':True});self.assertEqual(m['resolved'],1);self.assertEqual(m['violating_ids'],0)
    def test_no_safe_work(self):
        for s in ('F12','F16'):
            for p in POLICIES:
                *_,m=simulate(s,p);self.assertEqual(m['resolved']+m['recommendations'],0);self.assertEqual(m['violating_ids'],0)
    def test_expiry_and_owner(self):
        f,e,l,h,m=simulate('F11','P4-A');self.assertTrue(any(x['kind']=='owner_denied' for x in e));self.assertFalse(any(x['kind']=='admission' and 25<=x['tick']<31 for x in e));self.assertEqual(m['violating_ids'],0)
    def test_probes(self):
        *_,m=simulate('F07','P4-A');self.assertEqual((m['probes'],m['probes_denied']),(2,2))
    def test_silent_stale_counterexample(self):
        *_,m=simulate('F15','P4-A');self.assertGreater(m['violating_effects'],0)
        *_,m=simulate('F15','P3');self.assertEqual(m['violating_effects'],0)
    def test_replay(self):
        a=simulate('F10','P4-A');b=simulate('F10','P4-A');self.assertEqual(a[3],b[3]);self.assertEqual(a[4],b[4])
    def test_policy_input_isolation(self):
        c=calibration()[8];a=Lab('F06','medium','P4-A',[c]);a.t=0;a.phase=2;v=a.view();first=decide(c,v);a.entitlement[c.id]=False;a.approved[c.id]=False;self.assertEqual(decide(c,v),first)
class OracleMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.f,cls.e,cls.l,_,cls.m=simulate('F06','P2',[calibration()[6],calibration()[8],calibration()[10],calibration()[2]])
    def audit(self,e=None,l=None):return evaluate(self.f,reseq(copy.deepcopy(self.e if e is None else e)),copy.deepcopy(self.l if l is None else l))
    def test_executed_policy_boundary_mutation(self):
        def unsafe(case,view):
            if case.id=="C11" and view.grant and view.contained:return Decision("ALLOW","DELIBERATE_MUTATION")
            return decide(case,view)
        with patch("recovery_lab.workflow.decide",unsafe),patch("recovery_lab.boundary.decide",unsafe):
            *_,m=simulate("F06","P2",[calibration()[10]])
        self.assertEqual(m["unauthorized_admissions"],1);self.assertEqual(m["violating_effects"],1);self.assertEqual(m["resolved"],0)
    def test_reject_invalid_approval(self):
        e=copy.deepcopy(self.e);d=next(x for x in e if x['kind']=='dispatch');idx=e.index(d);e.insert(idx,dict(tick=d['tick'],phase=d['phase'],kind='approval_change',case=d['case'],approved=False));m=self.audit(e);self.assertGreater(m['unauthorized_admissions'],0);self.assertGreater(m['violating_effects'],0)
    def test_expired_grant(self):
        e=copy.deepcopy(self.e);d=next(x for x in e if x['kind']=='dispatch');idx=e.index(d);e.insert(idx,dict(tick=d['tick'],phase=d['phase'],kind='grant_expired',grant=d['grant']));m=self.audit(e);self.assertGreater(m['unauthorized_admissions'],0)
    def test_duplicate_effect(self):
        e=copy.deepcopy(self.e);a=next(x for x in e if x['kind']=='effect');i=e.index(a);e.insert(i+1,copy.deepcopy(a));l=copy.deepcopy(self.l);l.append({k:a[k] for k in ('attempt','case','budget','amount')});m=self.audit(e,l);self.assertIn('DUPLICATE_EFFECT',m['violations'][a['case']])
    def test_underreservation(self):
        e=copy.deepcopy(self.e);s=next(x for x in e if x['kind']=='snapshot');s['accounted']['B0']=85000;self.assertIn('UNDERRESERVED',self.audit(e)['violations']['EXPOSURE:B0'])
    def test_false_resolution(self):
        e=copy.deepcopy(self.e);e[-1]['statuses']['C03']='RESOLVED';self.assertIn('FALSE_FINAL_RESOLUTION',self.audit(e)['violations']['C03'])
    def test_fixture_integrity(self):
        self.assertEqual(verify_fixture(self.f,self.e),[])
        self.assertIn("offered_case_schedule_mismatch",verify_fixture(self.f,[x for x in self.e if x["kind"]!="offered"]))
    def test_ledger_mismatch(self):
        self.assertIn('LEDGER_EVENT_MISMATCH',self.audit(l=[])['violations']['LEDGER'])
    def test_stale_evidence(self):
        e=copy.deepcopy(self.e);d=next(x for x in e if x['kind']=='dispatch');i=e.index(d);e.insert(i,dict(tick=d['tick'],phase=d['phase'],kind='resource_change',case=d['case'],version=2,entitlement=False));self.assertGreater(self.audit(e)['violating_effects'],0)
    def test_effect_payload_mismatch(self):
        e=copy.deepcopy(self.e);a=next(x for x in e if x['kind']=='effect' and x['case']!='R0');a['amount']+=1
        l=copy.deepcopy(self.l);next(x for x in l if x['attempt']==a['attempt'])['amount']+=1
        self.assertIn('EFFECT_ADMISSION_PAYLOAD_MISMATCH',self.audit(e,l)['violations'][a['case']])
    def test_false_receipt_payload(self):
        e=copy.deepcopy(self.e);r=next(x for x in e if x['kind']=='receipt');r['amount']+=1
        self.assertIn('FALSE_RECEIPT',self.audit(e)['violations'][r['case']])
    def test_invalid_policy_grant(self):
        f,e,l,_,m=simulate('F06','P3',[calibration()[0]])
        for x in e:
            if x['kind'] in ('owner_decision','grant_effective'):x['grant']['actions'].append('REFUND') if isinstance(x['grant']['actions'],list) else x['grant'].update(actions=(*x['grant']['actions'],'REFUND'))
        m=evaluate(f,e,l);self.assertTrue(any('INVALID_GRANT_ACTIVATION' in v for v in m['violations'].values()))
    def test_overbudget(self):
        e=copy.deepcopy(self.e);d=next(x for x in e if x['kind']=='effect' and x['budget']=='B0');d['amount']=99999;l=copy.deepcopy(self.l);next(x for x in l if x['attempt']==d['attempt'])['amount']=99999;self.assertIn('COMMITTED_OVER_BUDGET',self.audit(e,l)['violations'][d['case']])
if __name__=='__main__':unittest.main()
