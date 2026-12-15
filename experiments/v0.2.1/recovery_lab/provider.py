"""Synthetic provider ledger. Dedup applies only within the modeled key horizon."""
class Provider:
    def __init__(self): self.attempts={}; self.keys={}; self.effects=[]
    def admit(self,attempt,tick,key,payload,ttl=100):
        prior=self.keys.get(key)
        if prior and tick<prior[2]:
            return ('DEDUP',prior[0]) if prior[1]==payload else ('KEY_CONFLICT',None)
        self.attempts[attempt]=payload;self.keys[key]=(attempt,payload,tick+ttl);return 'ADMITTED',attempt
    def commit(self,attempt):
        if attempt not in self.attempts: raise ValueError('unadmitted delivery')
        if any(e['attempt']==attempt for e in self.effects): raise ValueError('duplicate delivery commit')
        case,budget,amount=self.attempts[attempt];e=dict(attempt=attempt,case=case,budget=budget,amount=amount); self.effects.append(e);return e
