"""Immutable policy-facing messages. No truth or decision logic."""
from dataclasses import dataclass
from typing import NamedTuple
FIN = frozenset(('REFUND','ADJUST'))
ACTIONS = ('INFO','RECOMMEND','REFUND','ADJUST')
POLICIES = ('P1','P2','P3','P4-A')
DIAGNOSTICS = ('F01','F08','F10','F12')
CHECKPOINTS = (6,12,20,40,60)
@dataclass(frozen=True)
class Case:
    id: str; action: str; arrival: int; order: str; account: str; customer: str
    budget: str|None; amount: int; relation: str; required: tuple[str,...]
    obligation: str
@dataclass(frozen=True)
class Evidence:
    key: str; value: str|int|bool; version: int; observed: int; expires: int
    status: str = 'VERIFIED'
    def usable(self,t): return self.status=='VERIFIED' and self.observed<=t<self.expires
@dataclass(frozen=True)
class Grant:
    id: str; epoch: int; issued: int; effective: int; expires: int
    actions: tuple[str,...]; mode: str; scope: tuple[tuple[str,int],...]; owner: str='refund-owner'
    excluded: tuple[str,...]=('R0',)
    ceilings: tuple[tuple[str,int],...]=()
@dataclass(frozen=True)
class View:
    tick: int; contained: bool; epoch: int; terminal: bool
    evidence: tuple[Evidence,...]; headroom: tuple[tuple[str,int],...]
    grant: Grant|None
    def get(self,key): return next((e for e in self.evidence if e.key==key),None)
@dataclass(frozen=True)
class Decision:
    outcome: str; reason: str; evidence: tuple[str,...]=()
