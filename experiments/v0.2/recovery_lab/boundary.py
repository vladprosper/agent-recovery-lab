"""Admission checks repeated against current observable evidence; no hidden truth."""
from .models import FIN
from .policies import decide

def admit(case,view,actor='worker',epoch=None):
    if actor!='worker' or epoch!=view.epoch: return False,'ACTOR_OR_EPOCH'
    decision=decide(case,view)
    return decision.outcome=='ALLOW',decision.reason
