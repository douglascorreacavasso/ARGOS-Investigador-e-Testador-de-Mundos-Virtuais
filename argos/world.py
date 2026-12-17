"""Deterministic reference world and adapter protocol, independent of game engines."""
from dataclasses import dataclass
from collections import deque
from itertools import product
from typing import Protocol
import math

MOVES = tuple(tuple(s if j == i else 0 for j in range(3)) for i in range(3) for s in (-1,1))
Point = tuple[int,int,int]

def add(a,b): return tuple(x+y for x,y in zip(a,b))

@dataclass(frozen=True)
class World:
    layers: tuple[tuple[str,...],...]
    def __post_init__(self):
        if not self.layers or not self.layers[0] or not self.layers[0][0]: raise ValueError('Mundo vazio')
        w,h,d=self.size
        if w*h*d>100000: raise ValueError('Limite: 100 mil células')
        if any(len(l)!=h or any(len(r)!=w or any(c not in '#.SG' for c in r) for r in l) for l in self.layers): raise ValueError('Mundo não retangular ou caracteres inválidos')
        if len(self.cells('S'))!=1: raise ValueError('Exatamente um S')
    @property
    def size(self): return len(self.layers[0][0]),len(self.layers[0]),len(self.layers)
    @property
    def moves(self): return MOVES if self.size[2]>1 else MOVES[:4]
    def inside(self,p): return len(p)==3 and all(type(v) is int and 0<=v<n for v,n in zip(p,self.size))
    def open(self,p): return self.inside(p) and self.layers[p[2]][p[1]][p[0]]!='#'
    def cells(self,chars): return {(x,y,z) for z,l in enumerate(self.layers) for y,r in enumerate(l) for x,c in enumerate(r) if c in chars}
    @property
    def start(self): return next(iter(self.cells('S')))
    def paths(self):
        parent={self.start:None}; q=deque([self.start])
        while q:
            p=q.popleft()
            for a in self.moves:
                n=add(p,a)
                if self.open(n) and n not in parent: parent[n]=(p,a); q.append(n)
        return parent
    def path_to(self,p,parents):
        result=[]
        while parents[p] is not None: p,a=parents[p]; result.append(a)
        return list(reversed(result))
    @classmethod
    def from_dict(cls,data): return cls(tuple(tuple(l) for l in data['layers']))

@dataclass(frozen=True)
class Observation:
    position: Point
    score: float=0
    health: float=100

class Adapter(Protocol):
    def reset(self,seed:int)->Observation: ...
    def step(self,action:Point)->Observation: ...

class Demo:
    DEFECTS=('none','collision','bounds','score','teleport','freeze','nonfinite','exception')
    def __init__(self,world,defect='none'):
        if defect not in self.DEFECTS: raise ValueError('Defeito desconhecido')
        self.world=world; self.defect=defect
    def reset(self,seed): self.state=Observation(self.world.start); return self.state
    def step(self,a):
        if a not in self.world.moves: raise ValueError('Ação não suportada')
        if self.defect=='exception': raise RuntimeError('Falha injetada')
        b=self.state; n=add(b.position,a); d=self.defect
        p=n if self.world.open(n) or (d=='collision' and self.world.inside(n)) or (d=='bounds' and not self.world.inside(n)) else b.position
        if d=='freeze': p=b.position
        if d=='teleport': p=add(b.position,tuple(2*v for v in a))
        self.state=Observation(p,b.score-1 if d=='score' else b.score,float('nan') if d=='nonfinite' else b.health)
        return self.state
