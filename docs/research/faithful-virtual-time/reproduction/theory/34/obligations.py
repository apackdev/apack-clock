"""Conditional counts and thresholds for both promises and a finite client tree."""
from bisect import bisect_right
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(1,str(Path(__file__).resolve().parents[1]/"32"))
from progress import Progress, summarize
from timed import paths


def restrict(batch, tests, cuts, policy, budget):
    """The slot range for delivery can change without changing eligibility."""
    if batch.delay is not None:
        raise ValueError("give the budget separately")
    ends = [c for _,c in batch.jobs]
    for i,t in cuts:
        batch.valid(i,t)
        ends[i] = min(ends[i],t)
    jobs = [(r,ends[i]) for i,(r,c) in enumerate(batch.jobs)]
    base = Progress.build(jobs,batch.slots,policy,budget)
    first,last,force = map(list,(base.first,base.last,base.mandatory))
    for i,t,b in tests:
        batch.valid(i,t)
        p = bisect_right(batch.slots,t)
        if b:
            force[i] = True
            last[i] = min(last[i],p-1)
        else:
            first[i] = max(first[i],p)
    return replace(base,first=tuple(first),last=tuple(last),mandatory=tuple(force))


def reports(batch,program,policy,budget):
    """Yield leaf occurrence, verdict, distinct word count and full slot assignment."""
    for index,(v,tests,cuts) in enumerate(paths(batch,program)):
        machine = restrict(batch,tests,cuts,policy,budget)
        result = summarize(machine)
        if result.count:
            slots = iter(machine.schedule(result.word))
            plan = tuple(next(slots)+1 if result.word & (1<<i) else None
                         for i in range(len(batch.jobs)))
            yield index,v,result.count,plan


def thresholds(batch,program,policy,bad):
    """Least feasible and least unsafe budgets, None when never unsafe."""
    def first(predicate):
        lo,hi = -1,batch.horizon+1
        while hi>lo+1:
            mid = (lo+hi)//2
            if any(predicate(v) for _,v,_,_ in reports(batch,program,policy,mid)):
                hi = mid
            else:
                lo = mid
        return None if hi>batch.horizon else hi
    return first(lambda v:True),first(bad)
