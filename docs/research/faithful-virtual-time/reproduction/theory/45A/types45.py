"""Exact small orders, direct games, fixed-client examples, and the histogram-matched seeds."""
from collections import Counter
from functools import cache
from itertools import product, combinations
from pathlib import Path
import sys

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R/'40'),str(R/'39')]
from truth.raw_oracle import enumerate_runs
from language import catalog


def classes(k,depth):
    # Number types by the bit mask of their downset in the preceding order.
    # Also count full binary truth tables represented by each type.
    cones = [1<<j for j in range(k)]
    weights = [1]*k
    totals = [k]
    for t in range(1,depth+1):
        counts = Counter()
        for i,j in product(range(len(cones)),repeat=2):
            counts[cones[i]|cones[j]] += weights[i]*weights[j]
        elements = sorted(counts)
        weights = [counts[x] for x in elements]
        cones = [sum(1<<i for i,y in enumerate(elements) if x&y==y) for x in elements]
        assert sum(weights)==k**(2**t)
        if k==2:
            assert sorted(weights)==sorted([1,1]+[2**(2**d)-2**(2**(d-1)) for d in range(1,t+1)])
        totals.append(len(elements))
    return totals


def binary_examples():
    # One fixed terminal OR and one fixed slot list and promise per T.
    for t in range(2,9):
        tape = [[i,i] for i in range(1,t+1)]
        cal = dict(tape=tape,slots=list(range(1,t+1)),delay=1,rule='P')
        p = ['stop','no']
        for i in reversed(range(t)):
            p = ['inspect',t,i,p,['stop','yes']]
        types = set()
        for which in [-1,0]+list(range(1,t+1)):
            jobs = [['after', i if i==which else (1 if which==-1 and i==2 else t+1),i]
                    for i in range(1,t+1)]
            q = dict(mode='calendar',question='causal',jobs=jobs,reference=cal,virtual=cal,
                     program=p,allow=['yes'])
            assert catalog(q)==t
            rows = list(enumerate_runs(q,'reference'))
            colors = frozenset(r['verdict'] for r in rows)
            if which<=0:
                assert colors=={'yes' if which==-1 else 'no'}
                types.add((colors,0))
            else:
                assert colors=={'yes','no'}
                diffs = {next(i for i,(a,b) in enumerate(zip(x['counts'],y['counts']),1) if a!=b)
                         for x in rows for y in rows if x['verdict']!=y['verdict']}
                assert diffs=={which}
                types.add((colors,max(diffs)))
        assert len(types)==t+2
    print('One fixed OR client per horizon T=2..8, every T+2 outcome attained by changing due times.')


def tree(s):
    if len(s)==1:
        return s[0]
    m = len(s)//2
    return tree(s[:m]),tree(s[m:])


@cache
def wins(a,b):
    if isinstance(a,str):
        return a==b
    return all(any(wins(i,j) for j in b) for i in a)


def count_games():
    # No canonicalization. Classify each full leaf labelling by direct mutual play.
    for k in (2,3):
        reps = []
        for word in product('ABC'[:k],repeat=8):
            t = tree(word)
            if not any(wins(t,u) and wins(u,t) for u in reps):
                reps.append(t)
        assert len(reps)==classes(k,3)[-1]
        print(k,'verdicts, depth 3,',k**8,'full tables,',len(reps),'mutual replay classes by direct games.')
        wins.cache_clear()


def paths(t):
    if isinstance(t,str):
        return [(t,)]
    sub = paths(t[0])+paths(t[1])
    available = ''.join(sorted({w[-1] for w in sub}))
    return [(available,)+w for w in sub]


def lift():
    code = {'X':'ABAC','Y':'ABBC','Z':'ACBC'}
    words = ['XXYZYYYZ','XYXYYZYZ','XYYYXYZZ','XZXZYYYY']
    family = [tree(''.join(code[i] for i in word)) for word in words]
    for t in range(5,9):
        assert len(family)==[4,6,15,105][t-5]
        target = Counter({('ABC',)*(t-1)+(pair,letter):factor*(1<<(t-4))
                          for pair,factor in [('AB',3),('AC',2),('BC',3)] for letter in pair})
        assert all(Counter(paths(x))==target for x in family)
        assert all(wins(x,y)==(x==y) for x,y in product(family,repeat=2))
        if t==5:
            # A separate calendar for each preparation. One default tree.
            common_client(family)
        print('Depth',t,'same histogram, direct game matrix is the identity of order',len(family))
        if t<8:
            family = list(combinations(family,2))


def common_client(trees):
    # Depth 6. Label 0, 1 or 2 can be the first delivery. Tree 3 is the default.
    def inspect(t,job=3):
        if isinstance(t,str):
            return ['stop',t]
        return ['inspect',6,job,inspect(t[0],job+1),inspect(t[1],job+1)]
    p = inspect(trees[-1])
    for i in reversed(range(3)):
        p = ['inspect',6,i,p,inspect(trees[i])]
    cal = dict(tape=[[i,i] for i in range(1,7)],slots=list(range(1,7)),rule='optional',delay=0)
    realized = []
    for index in range(3):
        jobs = [['after',1 if i==index else 7,1] for i in range(3)]+[['after',j,j] for j in range(2,7)]
        q = dict(mode='calendar',question='causal',jobs=jobs,reference=cal,virtual=cal,
                 program=p,allow=list('ABC'))
        assert catalog(q)==6
        outputs = {tuple(r['counts']):r['verdict'] for r in enumerate_runs(q,'reference')}
        a = tree(''.join(outputs[x] for x in product((0,1),repeat=6)))
        assert a==(trees[-1],trees[index])
        realized.append(a)
    assert all(wins(x,y)==(x==y) for x,y in product(realized,repeat=2))
    print('One common depth-6 client, three pairwise incomparable preparations of eight jobs.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print('Binary branching, depths from zero. Two verdicts',classes(2,8))
    print('Binary branching, depths from zero. Three verdicts',classes(3,4))
    binary_examples()
    count_games()
    lift()
