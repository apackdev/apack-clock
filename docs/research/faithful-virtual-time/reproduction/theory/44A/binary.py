"""Exact preview via count prefixes for <=2 reference verdicts. See README for scope."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

ROUNDS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROUNDS/'39'))
from language import catalog, encode, parse, require
from produce import compile_side
from timed import paths

START = (-1, 0)


class Leaf:
    """Count graph for one fixed leaf. Zero-based queue indices in compiled priority."""

    def __init__(self, batch, rule, delay, verdict, tests, cuts):
        self.verdict = verdict
        self.h = batch.horizon
        self.slots = Counter(batch.slots)
        self.release = [r for r,c in batch.jobs]
        self.end = [c for r,c in batch.jobs]
        self.forbid = [0] * len(batch.jobs)
        self.by = [-1]*(self.h+1)
        self.hit = [0]*(self.h+1)
        for i,t in cuts:
            self.end[i] = min(self.end[i],t)
        for i,t,yes in tests:
            if yes:
                t = min(t,self.end[i])
                self.by[t] = max(self.by[t],i)
            else:
                self.forbid[i] = max(self.forbid[i],t)
        for i,r in enumerate(self.release):
            deadline = r+delay
            if deadline <= self.end[i]:
                if rule == 'P':
                    self.by[deadline] = max(self.by[deadline],i)
                if rule == 'F':
                    self.hit[deadline] = max(self.hit[deadline],r)
        frontier = {START}
        self.raw = []
        for t in range(1,self.h+1):
            step = {s:dict(self.moves(t,*s)) for s in sorted(frontier)}
            self.raw.append(step)
            frontier = {z for row in step.values() for z in row.values()}
        # Retain viable edges only. Layer t is the state AFTER t epochs.
        self.viable = [frontier]
        self.layers = []
        for step in reversed(self.raw):
            edges = {}
            for s,row in step.items():
                keep = {k:z for k,z in row.items() if z in self.viable[-1]}
                if keep:
                    edges[s] = keep
            self.layers.append(edges)
            self.viable.append(set(edges))
        self.layers.reverse()
        self.viable.reverse()

    def moves(self,t,p,e):
        if p>=self.by[t] and e>=self.hit[t]:
            yield 0,(p,e)
        k = 0
        for i in range(p+1,len(self.release)):
            if k==self.slots[t] or self.release[i]>t:
                break
            if self.end[i]<t:
                continue
            if t<=self.forbid[i]:
                break
            k+=1
            if i>=self.by[t]:
                yield k,(i,t)

    def finish(self,t=0,state=START):
        counts = []
        for j in range(t,self.h):
            k,state = next(iter(self.layers[j][state].items()))
            counts.append(k)
        return counts

    def accepts(self,counts):
        state=START
        if len(counts)!=self.h:
            return False
        for row,k in zip(self.layers,counts):
            if k not in row.get(state,{}):
                return False
            state = row[state][k]
        return True


def graphs(case, side):
    _,batch,tree,rule,delay = compile_side(case,side)
    return [Leaf(batch,rule,delay,*path) for path in paths(batch,tree)]


def live(graphs):
    result = {}
    for g in graphs:
        if START in g.viable[0]:
            result.setdefault(g.verdict,[]).append(g)
    return result


def common_step(a,b,t,state):
    left,right = a.layers[t][state], b.layers[t][state]
    for k,z in left.items():
        if k in right:
            require(z == right[k], 'inconsistent prefix')
            yield k,z


def last_fork(a,b):
    """Two viable leaves of opposite verdicts on one side, with an attaining pair."""
    history = []
    frontier = {START:None}
    for t in range(a.h):
        child = {}
        for state in frontier:
            for k,z in common_step(a,b,t,state):
                child.setdefault(z,(state,k))
        if not child:
            state = next(iter(frontier))
            tail_a,tail_b = a.finish(t,state),b.finish(t,state)
            prefix = []
            for pred in reversed(history):
                state,k = pred[state]
                prefix.append(k)
            prefix.reverse()
            return t+1,[prefix+tail_a,prefix+tail_b]
        history.append(child)
        frontier = child
    raise ValueError('two verdicts on identical counts')


def split(outcomes,pair):
    a,b = pair
    return max((last_fork(p,q) for p,q in product(outcomes[a],outcomes[b])),
               key=lambda z:z[0])


def analyze(case):
    catalog(case)
    require(case['question']=='causal','expected a causal question')
    h,v = (live(graphs(case,side)) for side in ('reference','virtual'))
    result = dict(reference=sorted(h),virtual=sorted(v))
    if not h or not v:
        return dict(result,status='infeasible')
    if not h.keys()<=v.keys():
        return dict(result,status='uncovered',missing=sorted(h.keys()-v.keys()))
    if len(h)>2:
        return dict(result,status='outside binary criterion')
    if len(h)==1:
        return dict(result,status='covered',preview=0,constant=v[next(iter(h))][0].finish())
    dh,x = split(h,sorted(h))
    dv,y = split(v,sorted(h))
    return dict(result,status='covered',preview=max(0,dh-dv),split=[dh,dv],
                witnesses={'reference':x,'virtual':y})


def respond(case,seen):
    """Longest virtual count prefix owed at the minimum preview, given legal disclosures."""
    ans=analyze(case)
    require(ans['status']=='covered','no supported strategy')
    H = live(graphs(case,'reference'))
    horizon=len(case['reference']['tape'])
    require(0<=len(seen)<=horizon and all(type(k) is int and k>=0 for k in seen),'bad counts')
    possibilities=[]
    for token in sorted(H):
        for g in H[token]:
            s=START
            for t,k in enumerate(seen):
                if k not in g.layers[t].get(s,{}):
                    break
                s=g.layers[t][s][k]
            else:
                possibilities.append(token)
                break
    require(possibilities,'no legal extension')
    n=horizon if len(seen)==horizon else max(0,len(seen)-ans['preview'])
    if len(H)==1:
        return ans['constant'][:n]
    choices = ans['witnesses']['virtual']
    out = [choices[ans['reference'].index(a)][:n] for a in possibilities]
    require(all(x==out[0] for x in out),'insufficient preview')
    return out[0]


if __name__=='__main__':
    source=Path(sys.argv[1]).read_bytes() if len(sys.argv)==2 else sys.stdin.buffer.read()
    print(encode(analyze(parse(source))).decode())
