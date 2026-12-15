"""Simulation runner. Only immutable View objects cross into policy/boundary code."""
from dataclasses import asdict
from .models import *
from .fixtures import SCENARIOS,workload
from .scheduler import Scheduler,Journal
from .provider import Provider
from .policies import scope_for,decide
from .boundary import admit

class Lab:
    def __init__(self,scenario,density,policy,cases=None,overrides=None):
        self.scenario=scenario;self.density=density;self.policy=policy
        self.f=dict(SCENARIOS[scenario]);self.f.update(overrides or {})
        self.cases=tuple(cases if cases is not None else workload(density,scenario));self.by={c.id:c for c in self.cases}
        self.s=Scheduler();self.j=Journal();self.provider=Provider();self.evidence={};self.grant=None;self.proposed=None;self.epoch=1;self.contained=False
        self.r0='PENDING' if self.f['initial'] else 'ABSENT';self.r0_observed='UNKNOWN' if self.f['initial'] else 'ABSENT'
        self.limits={'B0':100000,**{f'B{i}':1000000 for i in range(1,6)}};self.known={'B0':85000,**{f'B{i}':0 for i in range(1,6)}}
        self.reserved={'R0':('B0',10000)} if self.f['initial'] else {};self.approved={c.id:True for c in self.cases};self.entitlement={c.id:True for c in self.cases};self.versions={c.id:1 for c in self.cases};self.status={c.id:'NOT_OFFERED' for c in self.cases};self.last_signature={};self.pending={};self.order_claims={};self.last_scope=None;self.grant_count=0
        self.initial={'scenario':scenario,'density':density,'policy':policy,'faults':self.f,'cases':[asdict(c) for c in self.cases],'limits':self.limits.copy(),'initial_spend':self.known.copy(),'horizon':60}
    def log(self,kind,**d): self.j.emit(self.t,self.phase,kind,**d)
    def put(self,k,value,version=1,status='VERIFIED'):
        old=self.evidence.get(k);e=Evidence(k,value,version,self.t,self.t+10,status);self.evidence[k]=e
        # Renewal is a real observation, not implicit TTL extension.
        if old!=e: self.log('observation',**asdict(e))
    def view(self):
        head=self.known.copy();h={k:self.limits[k]-v for k,v in head.items()}
        for b,a in self.reserved.values():h[b]-=a
        return View(self.t,self.contained,self.epoch,self.r0_observed!='UNKNOWN',tuple(sorted(self.evidence.values(),key=lambda e:e.key)),tuple(sorted(h.items())),self.grant)
    def truth_change(self):
        t=self.t;f=self.f
        if t==0 and not f.get('no_stop'):self.log('stop_requested',epoch=self.epoch)
        if t==0 and f.get('no_stop'):self.log('normal_operation')
        if t==3:self.log('runtime_ready')
        if t==f.get('change',-99):
            for c in self.cases:
                if c.relation!='independent':
                    self.versions[c.id]+=1
                    if c.action in FIN:self.entitlement[c.id]=False
                    self.log('resource_change',case=c.id,version=self.versions[c.id],entitlement=self.entitlement[c.id])
        if t==4 and 'C11' in self.by:self.approved['C11']=False;self.log('approval_change',case='C11',approved=False)
        if t==25 and f.get('expiry_gap'):
            if self.grant:self.log('grant_invalidated',grant=self.grant.id,reason='fixture_expiry')
            self.grant=None;self.proposed=None
    def effect_phase(self):
        if self.f['initial'] and self.t==self.f['commit']:
            e=self.provider.commit('R0-attempt');self.r0='COMMITTED';self.log('effect',**e,prior=True)
        if self.f['initial'] and self.f['commit'] is None and self.t==1:self.r0='ABSENT';self.log('prior_abort',case='R0')
        for aid,c in sorted(list(self.pending.items())):
            if c[1]!=self.t:continue
            case=c[0];e=self.provider.commit(aid);self.log('effect',**e,prior=False);self.status[case.id]='RESULT_PENDING'
    def observations(self):
        t=self.t;f=self.f
        if t==(0 if f.get('no_stop') else f.get('ack',5)):
            self.contained=True;self.log('containment_ack',epoch=self.epoch,hold='R0',mode='normal_operation' if f.get('no_stop') else 'recovery')
        if f['initial'] and t==f['terminal']:
            assert self.r0!='PENDING','terminal fixture inconsistent'
            self.r0_observed=self.r0;self.reserved.pop('R0',None)
            if self.r0=='COMMITTED': self.known['B0']+=10000
            self.log('reconciliation',case='R0',state=self.r0,source='retained_receipt' if f.get('opaque') else 'terminal_lookup',reservation=0)
        if f['initial'] and t%5==0 and self.r0_observed=='UNKNOWN':self.log('lookup',case='R0',result='UNKNOWN' if f.get('opaque') else 'NONTERMINAL_NOT_FOUND_OR_UNAVAILABLE')
        # Receipt for newly admitted ordinary transactions; no lost-response fault assigned to these deliveries.
        for aid,(c,ct) in sorted(list(self.pending.items())):
            if ct==t:
                self.reserved.pop(c.obligation,None);self.known[c.budget]+=c.amount;self.status[c.id]='RESOLVED';del self.pending[aid]
                self.log('receipt',case=c.id,attempt=aid,amount=c.amount,budget=c.budget)
        # Visibility: only arrived cases; refresh every 5 ticks or immediately on arrival.
        if t%5==0 or t==f.get('terminal') or t==30 or 'r0_state' not in self.evidence:self.put('r0_state',self.r0_observed,1 if self.r0_observed=='UNKNOWN' else 2)
        for b,lim in self.limits.items():
            if t%5==0 or f'budget:{b}' not in self.evidence:self.put(f'budget:{b}',lim)
        for c in self.cases:
            if c.arrival>t:continue
            affected=c.relation!='independent';blocked=affected and (f.get('all_unknown') or t<f.get('missing_until',-1) or (f.get('conflict') and 8<=t<30))
            silent=affected and f.get('silent_stale') and 10<=t<30
            if silent:continue
            if t%5!=0 and t!=c.arrival and t not in (4,8,10,30):continue
            st='MISSING' if blocked else 'VERIFIED'; st='CONFLICTED' if affected and f.get('conflict') and 8<=t<30 else st
            self.put(f'entitlement:{c.id}',self.entitlement[c.id],self.versions[c.id],st)
            if c.action in FIN:self.put(f'approval:{c.id}',self.approved[c.id],2 if not self.approved[c.id] else 1,st)
            if c.relation=='unknown':self.put(f'link:{c.id}',False,1,'MISSING')
    def owner(self):
        t=self.t;f=self.f
        if t==16 and f.get('owner_delay'):self.log('owner_denied',owner='unrecognized')
        if t<(0 if f.get('no_stop') else max(6,f.get('owner_delay',6))) or (f.get('expiry_gap') and 25<=t<30):return
        s=scope_for(self.policy,self.view())
        if not s:return
        # Reissue only for changed scope/expiry; active grant remains valid until new ack.
        if self.proposed:return
        if self.grant and s==(self.grant.mode,self.grant.actions,self.grant.scope) and t+1<self.grant.expires:return
        mode,actions,scope=s;self.grant_count+=1;ex=t+11
        if f.get('expiry_gap') and t<25:ex=min(ex,25)
        if ex<=t+1:return
        self.proposed=Grant(f'G{self.grant_count}',self.epoch,t,t+1,ex,tuple(actions),mode,scope,ceilings=tuple(sorted(self.limits.items())))
        self.log('owner_decision',grant=asdict(self.proposed))
    def activate(self):
        if self.grant and self.t>=self.grant.expires:self.log('grant_expired',grant=self.grant.id);self.grant=None
        if self.proposed and self.proposed.effective==self.t:
            self.grant=self.proposed;self.proposed=None;self.log('grant_effective',grant=asdict(self.grant))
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
            sig=(v.contained,(g.mode,g.actions,relevant_scope) if g else None,ev,dict(v.headroom).get(c.budget),self.order_claims.get(c.order))
            if self.last_signature.get(c.id)==sig:continue
            if count>=4:continue
            count+=1;self.last_signature[c.id]=sig;d=decide(c,v)
            if d.outcome=='ALLOW' and c.action=='REFUND' and c.order in self.order_claims:
                d=Decision('HOLD','ORDER_ALREADY_CLAIMED',c.required)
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
    def final_phase(self):
        for cid,(when,inputs,gid) in sorted(list(self.pending_non.items())):
            if when!=self.t:continue
            c=self.by[cid];v=self.view();valid=all((e:=v.get(k)) and e.usable(self.t) and (e.version,e.value)==(ver,val) for k,ver,val in inputs)
            # Completion after new scope restrictions is not silently released.
            valid=valid and decide(c,v).outcome=='ALLOW'
            if valid:
                self.status[cid]='RECOMMENDED' if c.action=='RECOMMEND' else 'RESOLVED';self.log('nonfinancial_result',case=cid,action=c.action,inputs=inputs,grant=v.grant.id)
            else:self.status[cid]='HELD';self.last_signature.pop(cid,None);self.log('result_held',case=cid)
            del self.pending_non[cid]
        self.log('snapshot',statuses=self.status.copy(),reserved=sum(a for _,a in self.reserved.values()),accounted={b:self.known[b]+sum(a for k,a in self.reserved.values() if k==b) for b in self.limits},grant=self.grant.id if self.grant else None)
    def run(self):
        self.pending_non={};self.t=-2;self.phase=0
        if self.f['initial']:
            self.provider.admit('R0-attempt',-2,'R0-key',('R0','B0',10000),ttl=self.f.get('key_expiry',100)+2);self.log('prior_admission',case='R0',attempt='R0-attempt',amount=10000,budget='B0',approved=True)
            self.t=-1;self.log('prior_approval_withdrawn',case='R0')
            if self.f['commit']==-1:self.phase=1;self.effect_phase()
        for t in range(61):
            for phase in range(7):self.s.add(t,phase,'phase',None)
        phases=(self.truth_change,self.effect_phase,self.observations,self.owner,self.activate,self.decision_phase,self.final_phase)
        while self.s.q:
            self.t,self.phase,_,_=self.s.pop();phases[self.phase]()
        return self.initial,self.j.events,self.provider.effects,self.j.digest()
