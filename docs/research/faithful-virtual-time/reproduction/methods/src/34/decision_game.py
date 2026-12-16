"""Causal comparison of terminal client decisions with known driver calendars.

Build each reachable graph once. A public move is the number of deliveries in
this epoch. The final word need not agree. The client can query and withdraw
after all service slots of each epoch.
"""
from collections import Counter
from dataclasses import dataclass
from typing import NamedTuple

from timed import Inspect, Withdraw, Stop


class State(NamedTuple):
    pc: int
    last: int
    epoch: int
    memory: int


class Contract:
    """priority and client are local to this system; pc is an occurrence."""
    def __init__(self,batch,tree,kind="optional",budget=0):
        if batch.delay is not None or kind not in ("optional","P","F"):
            raise ValueError("choose one explicit service policy")
        if type(budget) is not int or budget<0:
            raise ValueError("invalid budget")
        self.batch = batch
        self.kind = kind
        self.capacity = Counter(batch.slots)
        self.deadlines = {}
        if kind!="optional":
            for i,(r,c) in enumerate(batch.jobs):
                if r+budget<=c:
                    self.deadlines.setdefault(r+budget,[]).append(i)
        times = {*self.capacity,*self.deadlines,batch.horizon}
        self.nodes = []
        self.ends = []
        self.children = []
        stack = [(tree,1,tuple(c for r,c in batch.jobs),None)]
        while stack:
            p,t,end,parent = stack.pop()
            k = len(self.nodes)
            if parent is not None:
                self.children[parent].append(k)
            self.nodes.append(p)
            self.ends.append(end)
            self.children.append([])
            if isinstance(p,Stop):
                continue
            if not isinstance(p,(Inspect,Withdraw)):
                raise ValueError("unknown action")
            batch.valid(p.label,p.epoch)
            if p.epoch<t:
                raise ValueError("time reversed")
            times.add(p.epoch)
            if isinstance(p,Withdraw):
                updated = list(end)
                updated[p.label] = min(updated[p.label],p.epoch)
                stack.append((p.then,p.epoch,tuple(updated),k))
            else:
                for child in (p.yes,p.no):
                    stack.append((child,p.epoch,end,k))
        self.reads = [0]*len(self.nodes)
        for k in reversed(range(len(self.nodes))):
            p = self.nodes[k]
            if isinstance(p,Inspect):
                self.reads[k] |= 1<<p.label
            for child in self.children[k]:
                self.reads[k] |= self.reads[child]
        self.times = tuple(sorted(times))
        self.start = State(0,-1,0,0)
        self.width = 0
        self.layers = self.graph()

    def transitions(self,state,t):
        pc,last,e,delivered = state
        ends = self.ends[pc]
        # Reconstruct only the input bits that future questions can use.
        if last>=0:
            delivered |= 1<<last
            for i in range(last):
                if ends[i]>=e:
                    delivered |= 1<<i
        count = 0
        while True:
            ok = True
            for i in self.deadlines.get(t,()):
                if ends[i]<t:
                    continue
                if (self.kind=="P" and last<i) or (self.kind=="F" and e<self.batch.jobs[i][0]):
                    ok = False
                    break
            if ok:
                new = pc
                while True:
                    action = self.nodes[new]
                    if isinstance(action,Stop) or action.epoch>t:
                        break
                    bit = int(isinstance(action,Inspect) and bool(delivered & (1<<action.label)))
                    new = self.children[new][bit]
                keep = sum(1<<i for i in range(last) if self.ends[new][i]<e) & self.reads[new]
                self.width = max(self.width,keep.bit_count())
                yield count,State(new,last,e,keep & delivered)
            if count==self.capacity[t]:
                return
            for i in range(last+1,len(ends)):
                if self.batch.jobs[i][0]<=t<=ends[i]:
                    delivered |= 1<<i
                    last,e,count = i,t,count+1
                    break
            else:
                return

    def graph(self):
        layer = {self.start}
        graph = []
        for t in self.times:
            moves = {s:dict(self.transitions(s,t)) for s in layer}
            graph.append(moves)
            layer = {z for successors in moves.values() for z in successors.values()}
        self.terminal = {s:self.nodes[s.pc].verdict for s in layer}
        if not layer:
            raise ValueError("no legal execution")
        live = layer
        for j in reversed(range(len(graph))):
            moves = graph[j]
            graph[j] = {s:{a:z for a,z in options.items() if z in live}
                        for s,options in moves.items() if live.intersection(options.values())}
            live = set(graph[j])
        return graph


@dataclass
class Solution:
    wins: bool
    order: tuple
    moves: dict   # layer and state pair -> winning V count or refuting H count


def solve(h,v,preview=0):
    if type(preview) is not int or preview<0 or h.batch.horizon!=v.batch.horizon:
        raise ValueError("nonnegative integer preview and common horizon required")
    # H comes first at equal disclosure time. Negative times are public at entry.
    order = tuple(sorted([(t-preview,0,j) for j,t in enumerate(h.times)]+
                         [(t,1,j) for j,t in enumerate(v.times)]))
    winning = {(x,y) for x,a in h.terminal.items() for y,b in v.terminal.items() if a==b}
    moves = {}
    left,right = h.terminal,v.terminal
    for r in reversed(range(len(order))):
        _,side,j = order[r]
        before = set()
        if side==0:
            left = h.layers[j]
            for x,choices in left.items():
                for y in right:
                    for a,z in choices.items():
                        if (z,y) not in winning:
                            moves[r,x,y] = a
                            break
                    else:
                        before.add((x,y))
        else:
            right = v.layers[j]
            for y,choices in right.items():
                for x in left:
                    for a,z in choices.items():
                        if (x,z) in winning:
                            before.add((x,y))
                            moves[r,x,y] = a
                            break
        winning = before
    return Solution((h.start,v.start) in winning,order,moves)


def minimum(h,v):
    if h.batch.horizon!=v.batch.horizon:
        raise ValueError("common horizon required")
    if not set(h.terminal.values()) <= set(v.terminal.values()):
        return None
    lo,hi = -1,h.batch.horizon-1
    while hi-lo>1:
        mid = (hi+lo)//2
        if solve(h,v,mid).wins:
            hi = mid
        else:
            lo = mid
    return hi
