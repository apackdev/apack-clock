"""Deterministic acceptance, counting and comparison for finite progress bounds.

Model P requires each surviving job's own delivery. Model F requires a first
response to each release. Slot indices and label bits are zero based in code.
"""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "28"))
from calendar_model import Calendar


def interval(a, b):
    return None if a > b else (a, b)


@dataclass(frozen=True)
class Progress:
    jobs: tuple
    slots: tuple
    policy: str
    delay: int
    first: tuple
    last: tuple
    mandatory: tuple
    limit: tuple
    initial: tuple | None

    @classmethod
    def build(cls, jobs, slots, policy, delay):
        if policy not in ("P", "F") or type(delay) is not int or delay < 0:
            raise ValueError("need P or F and a nonnegative integer delay")
        jobs = tuple((r,c) for r,c in jobs)
        slots = tuple(slots)
        if (any(type(t) is not int or t < 1 for job in jobs for t in job)
                or any(type(t) is not int or t < 1 for t in slots)
                or any(a[0] > b[0] for a,b in zip(jobs,jobs[1:]))
                or any(a > b for a,b in zip(slots,slots[1:]))):
            raise ValueError("positive integer epochs and sorted releases and slots required")

        required = tuple(r+delay <= c for r,c in jobs)
        mandatory = tuple(policy == "P" and flag for flag in required)
        first = tuple(bisect_left(slots,r) for r,c in jobs)
        last = tuple(bisect_right(slots, min(r+delay,c) if policy=="P" else c)-1
                     for r,c in jobs)
        starts = tuple(r for (r,c),flag in zip(jobs,required) if policy=="F" and flag)
        s = len(slots)
        def through(t):
            j = bisect_right(starts,t)
            if j == len(starts):
                return s
            return bisect_right(slots,starts[j]+delay)-1

        limit = tuple(through(t) for t in slots)
        initial = (0,through(0))
        if any(bisect_left(slots,r) == bisect_right(slots,r+delay) for r in starts):
            initial = None
        return cls(jobs,slots,policy,delay,first,last,mandatory,limit,initial)

    def step(self, state, i, take):
        """Next admissible slot range after deciding bit i, or None for failure."""
        if state is None:
            return None
        a,b = state
        if not take:
            return None if self.mandatory[i] else interval(max(a,self.last[i]+1), b)
        lo = max(a,self.first[i])
        hi = min(b,self.last[i])
        if lo > hi:
            return None
        return lo+1,self.limit[hi]

    def accepts(self, state):
        return state is not None and state[1] == len(self.slots)

    def schedule(self, mask):
        """Recover a witness, or return None. The result lists used slot indices."""
        if type(mask) is not int or not 0 <= mask < 1 << len(self.jobs):
            raise ValueError("mask outside queue")
        state = self.initial
        choices = []
        for i in range(len(self.jobs)):
            if state is None:
                return None
            take = bool(mask & (1<<i))
            if take:
                choices.append(min(state[1],self.last[i]))
            state = self.step(state,i,take)
        if not self.accepts(state):
            return None
        indices = []
        z = len(self.slots)
        for hi in reversed(choices):
            z = min(hi,z-1)
            indices.append(z)
        return tuple(reversed(indices))

    def ideals(self):
        """Return (tight calendar, least word) for P, or None if infeasible."""
        if self.policy != "P":
            raise ValueError("P only")
        jobs = [(r,min(c,r+self.delay)) for r,c in self.jobs]
        tightened = Calendar.build(jobs,self.slots)
        bottom = 0
        for flag,need in zip(self.mandatory,tightened.need):
            if flag:
                if not need:
                    return None
                bottom |= need
        return tightened,bottom


@dataclass(frozen=True)
class Result:
    count: int
    word: int | None


def summarize(source, start=0, advance=lambda state,i,take:state, accept=lambda state:True):
    """Count distinct accepted words, return one. Optional deterministic bit monitor."""
    layer = {} if source.initial is None else {(source.initial,start): (1,0)}
    for i in range(len(source.jobs)):
        nxt = {}
        for (state,monitor),(ways,sample) in layer.items():
            for take in (False,True):
                state2 = source.step(state,i,take)
                if state2 is None:
                    continue
                key = state2,advance(monitor,i,take)
                n,w = nxt.get(key,(0,sample | (int(take)<<i)))
                nxt[key] = n+ways,w
        layer = nxt
    total,witness = 0,None
    for (state,monitor),(ways,sample) in layer.items():
        if source.accepts(state) and accept(monitor):
            total += ways
            witness = sample
    return Result(total,witness)


def gaps(source,target):
    """Count source words outside target. Both experiments must be feasible."""
    if source.jobs != target.jobs:
        raise ValueError("need common jobs")
    if not summarize(source).count or not summarize(target).count:
        raise ValueError("infeasible experiment")
    return summarize(source,target.initial,target.step,lambda state:not target.accepts(state))


@dataclass(frozen=True)
class Boundary:
    first_feasible: int
    first_bad: int | None
    bad_word: int | None


def boundary(jobs,slots,policy,start,advance,bad):
    """Thresholds for a fixed verdict. None for first_bad means never unsafe."""
    model = Progress.build(jobs,slots,policy,0)
    jobs,slots = model.jobs,model.slots
    candidates = {0}
    for r,c in jobs:
        if r <= c:
            candidates.add(c+1-r)
            candidates.update(t-r for t in slots if r <= t <= c)
    grid = sorted(candidates)

    def first(predicate):
        lo,hi = 0,len(grid)
        while lo < hi:
            mid = (lo+hi)//2
            if predicate(Progress.build(jobs,slots,policy,grid[mid])).count:
                hi = mid
            else:
                lo = mid+1
        return grid[lo] if lo < len(grid) else None

    possible = first(summarize)
    if possible is None:
        raise ArithmeticError("unbounded delay always permits the empty run")
    unacceptable = lambda m:summarize(m,start,advance,bad)
    failure = first(unacceptable)
    witness = None if failure is None else unacceptable(Progress.build(jobs,slots,policy,failure)).word
    return Boundary(possible,failure,witness)
