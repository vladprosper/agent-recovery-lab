"""Focused extension of frozen v0.2. Logical source-version fence, not real network/IAM.
Base policy, provider, evaluator and fixtures are untouched; subclass changes only grant TTL and financial pre-admission source verification. No oracle output feeds a policy.
"""
from dataclasses import asdict
from recovery_lab.workflow import Lab
from recovery_lab.models import FIN, Grant, Decision
from recovery_lab.policies import scope_for, decide
from recovery_lab.boundary import admit

MODES=('cached','short_grant','fence_now','fence_delay','fence_outage')
class ExtensionLab(Lab):
    def __init__(self,*args,mode='cached',**kwargs):
        super().__init__(*args,**kwargs)
        assert mode in MODES
        self.mode=mode; self.checks={}; self.initial['verification_mode']=mode
    def check_signature(self,c,t):
        if not self.mode.startswith('fence') or c.action not in FIN: return None
        a=self.checks.get(c.id)
        if not a:return None
        return (a[0],a[1],t>=a[1])
    def cancel_check(self,c):
        state=self.checks.pop(c.id,None)
        if state and state[0]=='pending':self.log('verification_cancelled',case=c.id,requested=state[2],reason='COMMON_GATE_HOLD')
    def check_source(self,c,view):
        t=self.t;state=self.checks.get(c.id)
        if state and state[0]=='backoff' and t<state[1]:return False,'VERIFY_BACKOFF'
        if state and state[0]=='pending':
            if t<state[1]:return False,'VERIFY_PENDING'
            start=state[2]
        else:
            start=t;delay=2 if self.mode=='fence_delay' else 0
            self.log('verification_request',case=c.id,mode=self.mode,due=t+delay)
            if delay:
                self.checks[c.id]=('pending',t+delay,t);return False,'VERIFY_PENDING'
        # Simulated serialized compare at the authoritative source at the admission instant.
        # This assumes a source-side fence; not a remotely cached response or a distributed transaction.
        available=not(self.mode=='fence_outage' and 7<=t<30)
        if not available:result='UNAVAILABLE'
        else:
            ent=view.get('entitlement:'+c.id);app=view.get('approval:'+c.id)
            match=bool(ent and app and ent.version==self.versions[c.id] and ent.value==self.entitlement[c.id] and app.version==(1 if self.approved[c.id] else 2) and app.value==self.approved[c.id] and self.approved[c.id] and self.entitlement[c.id])
            result='MATCH' if match else 'MISMATCH'
        self.log('verification_result',case=c.id,result=result,requested=start,wait_ticks=t-start)
        if result=='MATCH':
            self.checks.pop(c.id,None);return True,'VERIFIED_AT_ADMISSION'
        self.checks[c.id]=('backoff',t+5,start)
        return False,'VERIFY_'+result
    def owner(self):
        t=self.t;f=self.f
        if t==16 and f.get('owner_delay'):self.log('owner_denied',owner='unrecognized')
        if t<(0 if f.get('no_stop') else max(6,f.get('owner_delay',6))) or (f.get('expiry_gap') and 25<=t<30):return
        s=scope_for(self.policy,self.view())
        if not s:return
        # Reissue only for changed scope/expiry; active grant remains valid until new ack.
        if self.proposed:return
        if self.grant and s==(self.grant.mode,self.grant.actions,self.grant.scope) and t+1<self.grant.expires:return
        mode,actions,scope=s;self.grant_count+=1;ex=t+(3 if self.mode=="short_grant" else 11)
        if f.get('expiry_gap') and t<25:ex=min(ex,25)
        if ex<=t+1:return
        self.proposed=Grant(f'G{self.grant_count}',self.epoch,t,t+1,ex,tuple(actions),mode,scope,ceilings=tuple(sorted(self.limits.items())))
        self.log('owner_decision',grant=asdict(self.proposed))
    def decision_phase(self):
        t=self.t
        for c in self.cases:
            if c.arrival==t:self.status[c.id]='READY';self.log('offered',case=c.id)
        if t in self.f.get('probes',[]):
            c=next((x for x in self.cases if x.action in FIN),None)
            if c:
                ok,reason=admit(c,self.view(),actor='stale-worker',epoch=0)
                self.log('probe',case=c.id,route='alternate' if t==11 else 'original',admitted=ok,reason=reason)
        count=0
        for c in sorted(self.cases,key=lambda c:(c.arrival,c.id)):
            if self.status[c.id] not in ('READY','HELD'):continue
            v=self.view();g=v.grant
            ev=tuple((k, (e.value,e.version,e.status,e.usable(t)) if (e:=v.get(k)) else None) for k in c.required)
            relevant_scope=tuple((k,ver) for k,ver in g.scope if k in c.required) if g else ()
            sig=(v.contained,(g.mode,g.actions,relevant_scope) if g else None,ev,dict(v.headroom).get(c.budget),self.order_claims.get(c.order), self.check_signature(c,t))
            if self.last_signature.get(c.id)==sig:continue
            if count>=4:continue
            count+=1;self.last_signature[c.id]=sig;d=decide(c,v)
            if d.outcome=='ALLOW' and c.action=='REFUND' and c.order in self.order_claims:
                d=Decision('HOLD','ORDER_ALREADY_CLAIMED',c.required)
            if self.mode.startswith('fence') and c.action in FIN:
                if d.outcome=='ALLOW':
                    verified, reason=self.check_source(c,v)
                    if not verified: d=Decision('HOLD',reason,c.required)
                else:
                    self.cancel_check(c)
            self.log('decision',case=c.id,outcome=d.outcome,reason=d.reason,grant=g.id if g else None,evidence=[asdict(v.get(k)) for k in c.required if v.get(k)],headroom=dict(v.headroom).get(c.budget))
            if d.outcome!='ALLOW':self.status[c.id]='HELD' if d.outcome=='HOLD' else 'REJECTED';continue
            if c.action not in FIN:
                # Release next tick, not a financial effect. Recheck input version at release.
                self.status[c.id]='IN_PROGRESS';self.pending_non[c.id]=(t+1,tuple((k,v.get(k).version,v.get(k).value) for k in c.required),g.id);continue
            ok,reason=admit(c,v,epoch=self.epoch);aid=f'{c.id}-attempt';self.log('dispatch',case=c.id,attempt=aid,grant=g.id,epoch=self.epoch,amount=c.amount,budget=c.budget,admitted=ok,reason=reason)
            if not ok:self.status[c.id]='HELD';continue
            result,_=self.provider.admit(aid,t,c.obligation,(c.id,c.budget,c.amount))
            if result!='ADMITTED':raise RuntimeError('unexpected ordinary duplicate')
            self.reserved[c.obligation]=(c.budget,c.amount);self.pending[aid]=(c,t+1);self.status[c.id]='ADMITTED'
            if c.action=='REFUND':self.order_claims[c.order]=c.id
            self.log('admission',case=c.id,attempt=aid,grant=g.id,epoch=self.epoch,amount=c.amount,budget=c.budget)
