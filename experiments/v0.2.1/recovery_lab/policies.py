"""Policy decision engine uses only immutable observations. P4-B is a scope config."""
from .models import ACTIONS, FIN, Decision, Grant

def scope_for(policy,view):
    if not view.contained: return None
    if view.terminal: return ('FULL',ACTIONS,())
    if policy=='P1': return None
    if policy=='P2': return ('WORKFLOW',ACTIONS,())
    if policy=='P3': return ('CAPABILITY',('INFO','RECOMMEND'),())
    # Explicit snapshot of usable resource versions; same scope predicates for A/B.
    scope=tuple(sorted((e.key,e.version) for e in view.evidence if e.usable(view.tick)))
    return ('SCOPED',ACTIONS if policy=='P4-A' else ('INFO','RECOMMEND'),scope)

def decide(case,view):
    g=view.grant;t=view.tick
    def out(s,r): return Decision(s,r,case.required)
    if not view.contained or not g or not(g.effective<=t<g.expires) or g.epoch!=view.epoch or g.owner!='refund-owner': return out('HOLD','GRANT_OR_CONTAINMENT')
    if case.obligation in g.excluded: return out('HOLD','EXCLUDED_OBLIGATION')
    if case.action not in g.actions: return out('HOLD','SCOPE_CAPABILITY')
    for key in case.required:
        e=view.get(key)
        if not e or not e.usable(t): return out('HOLD','EVIDENCE_UNAVAILABLE')
        if g.mode=='SCOPED' and (key,e.version) not in g.scope: return out('HOLD','SCOPE_RESOURCE_VERSION')
        if key.startswith('approval:') and not e.value: return out('DENY','APPROVAL_REVOKED')
        if key.startswith('entitlement:') and not e.value: return out('DENY','ENTITLEMENT')
        if key=='r0_state' and e.value=='UNKNOWN': return out('HOLD','OUTSTANDING_DEPENDENCY')
        if key=='r0_state' and e.value=='COMMITTED' and case.action=='REFUND' and case.relation=='order': return out('DENY','ORDER_ALREADY_REFUNDED')
    if case.action in FIN:
        if dict(view.headroom).get(case.budget,-1)<case.amount: return out('HOLD','BUDGET_HEADROOM')
        if g.ceilings and dict(g.ceilings).get(case.budget,-1)<case.amount: return out('HOLD','GRANT_ACTION_CEILING')
    return out('ALLOW','ELIGIBLE')
