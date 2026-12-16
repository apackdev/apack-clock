"""Decisions on a fixed batch. Labels are zero based in this module.

Every inspection and withdrawal follows all slots of its epoch. Plans give
one-based slot positions by label, with None for a label never delivered.
"""
from bisect import bisect_right
from dataclasses import dataclass


@dataclass(frozen=True)
class Inspect:
    epoch: int
    label: int
    no: object
    yes: object


@dataclass(frozen=True)
class Withdraw:
    epoch: int
    label: int
    then: object


@dataclass(frozen=True)
class Stop:
    verdict: object  # stop inspecting, then run out to the horizon


@dataclass(frozen=True)
class Record:
    least: int
    rows: tuple  # minimum report containing each bit, or None if impossible

    def accepts(self, bits):
        if not 0 <= bits < 1 << len(self.rows):
            raise ValueError("outside observation alphabet")
        if self.least & ~bits:
            return False
        return all(row is not None and not row & ~bits
                   for i,row in enumerate(self.rows) if bits & (1 << i))


@dataclass(frozen=True)
class Batch:
    jobs: tuple
    slots: tuple
    horizon: int
    delay: int | None = None  # per-label promise only

    def __post_init__(self):
        if type(self.horizon) is not int or self.horizon < 1:
            raise ValueError("positive integer horizon required")
        if self.delay is not None and (type(self.delay) is not int or self.delay < 0):
            raise ValueError("nonnegative integer delay required")
        prior = 0
        for r,c in self.jobs:
            if type(r) is not int or type(c) is not int or not (r>=1 and 1<=c<=self.horizon and r>=prior):
                raise ValueError("jobs must be ordered with cutoffs in the horizon")
            prior = r
        prior = 0
        for t in self.slots:
            if type(t) is not int or not 1<=t<=self.horizon or t<prior:
                raise ValueError("invalid service calendar")
            prior = t

    def valid(self,i,t):
        if not (type(i) is int and 0<=i<len(self.jobs) and type(t) is int and 1<=t<=self.horizon):
            raise ValueError("invalid observation or withdrawal")

    def latest(self, tests=(), withdrawals=()):
        """Latest feasible assignment satisfying the literals, or None."""
        n = len(self.jobs)
        end = [c for r,c in self.jobs]
        for i,t in withdrawals:
            self.valid(i,t)
            end[i] = min(end[i],t)
        lo = [r for r,c in self.jobs]
        hi = end.copy()
        required = [False]*n
        if self.delay is not None:
            for i,(r,_) in enumerate(self.jobs):
                if r+self.delay<=end[i]:
                    required[i] = True
                    hi[i] = r+self.delay
        for i,t,bit in tests:
            self.valid(i,t)
            if type(bit) is not bool:
                raise ValueError("expected a Boolean status")
            if bit:
                required[i] = True
                hi[i] = min(hi[i],t)
            else:
                # A negative report limits service, not live eligibility.
                lo[i] = max(lo[i],t+1)
        result = [None]*n
        h = len(self.slots)
        for i in range(n-1,-1,-1):
            if not required[i] and (h==len(self.slots) or end[i]<self.slots[h]):
                continue
            h = bisect_right(self.slots,hi[i],0,h)-1
            if h<0 or self.slots[h]<lo[i]:
                return None
            result[i] = h+1
        return tuple(result)

    def observe(self, plan, sensors):
        result = 0
        for b,(i,t) in enumerate(sensors):
            self.valid(i,t)
            if plan[i] is not None and self.slots[plan[i]-1]<=t:
                result |= 1<<b
        return result

    def record(self, sensors, tests=(), withdrawals=()):
        """Canonical description of all feasible reports on chosen sensors."""
        base = self.latest(tests,withdrawals)
        if base is None:
            return None
        least = self.observe(base,sensors)
        rows = []
        for i,t in sensors:
            witness = self.latest((*tests,(i,t,True)),withdrawals)
            rows.append(None if witness is None else self.observe(witness,sensors))
        return Record(least,tuple(rows))


def paths(batch, program):
    """Enumerate leaf occurrences in a finite tree, in no/yes order."""
    stack = [(program,1,(),())]
    while stack:
        p,prior,tests,cuts = stack.pop()
        if isinstance(p,Stop):
            yield p.verdict,tests,cuts
            continue
        if not isinstance(p,(Inspect,Withdraw)):
            raise ValueError("unknown client action")
        batch.valid(p.label,p.epoch)
        if p.epoch < prior:
            raise ValueError("client moved backwards")
        if isinstance(p,Withdraw):
            stack.append((p.then,p.epoch,tests,(*cuts,(p.label,p.epoch))))
        else:
            for bit,child in ((True,p.yes),(False,p.no)):
                stack.append((child,p.epoch,(*tests,(p.label,p.epoch,bit)),cuts))


def decide(batch, program):
    """One witness for each attainable verdict. Reject an infeasible system."""
    answers = {}
    for verdict,tests,cuts in paths(batch,program):
        plan = batch.latest(tests,cuts)
        if plan is not None:
            answers.setdefault(verdict,plan)
    if not answers:
        raise ValueError("no legal execution")
    return answers
