"""Stable logical event order, with immutable JSON-compatible event records."""
import heapq,json,hashlib
class Scheduler:
    def __init__(self): self.q=[]; self.seq=0; self.current=(-999,-1)
    def add(self,t,phase,kind,payload):
        if (t,phase)<self.current: raise ValueError('event scheduled into past')
        self.seq+=1;heapq.heappush(self.q,(t,phase,self.seq,kind,payload))
    def pop(self):
        t,p,s,k,d=heapq.heappop(self.q); self.current=(t,p);return t,p,k,d
class Journal:
    def __init__(self): self.events=[]
    def emit(self,t,phase,kind,**data):
        self.events.append(dict(seq=len(self.events)+1,tick=t,phase=phase,kind=kind,**data))
    def digest(self): return hashlib.sha256(json.dumps(self.events,sort_keys=True,separators=(',',':')).encode()).hexdigest()
