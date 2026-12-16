"""Bounded checks of the equal-histogram reduction. Never scores a trial submission."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import sys
from hard45 import translate, discarded

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'44B'),str(ROOT/'40')]
from bitgame import solve, graph
from truth.raw_oracle import enumerate_runs, judge


def truth(prefix, formula):
    def evaluate(bits):
        if len(bits)==len(prefix):
            return all(any(bits[abs(x)-1]==(x>0) for x in clause) for clause in formula)
        q = all if prefix[len(bits)]=='A' else any
        return q(evaluate(bits+[v]) for v in (False,True))
    return evaluate([])


def shape(q,prefix,formula,spacing):
    u,c = prefix.count('A'),len(formula)
    k = (u+c).bit_length()
    n = 2+len(prefix)+k+2*(2*u+c+1)+2
    times = [1]+[2+spacing*i for i in range(n-1)]
    assert q['jobs']==[['after',t,t] for t in times]
    assert q['reference']['slots']==[1]+times[2:] and q['virtual']['slots']==times[1:]
    def size(p,path):
        if p[0]=='stop':
            assert p[1] in ('A','B','C')
            return 1,len(path)
        assert p[0]=='inspect' and p[1]==times[-1] and p[2] not in path
        (a,b),(x,y) = [size(child,path|{p[2]}) for child in p[3:]]
        return 1+a+x,max(b,y)
    count,depth = size(q['program'],set())
    assert depth<=k+8<=(n-1).bit_length()+7
    assert count<=128*u+224*c-1


def histogram(q,side):
    # Rebuild from the serialized client. Repeated child indices count once per bit.
    root,layers,leaves = graph(q,side)
    reachable = {v:v for v in leaves}
    counts = {v:Counter({(v,):1}) for v in leaves}
    for layer in reversed(layers):
        new = {}
        hist = {}
        for i,kids in layer.items():
            new[i] = ''.join(sorted({v for j in kids for v in reachable[j]}))
            hist[i] = Counter()
            for j in kids:
                hist[i].update({(new[i],)+word:n for word,n in counts[j].items()})
        reachable,counts = new,hist
    return counts[root]


def plain(q,side):
    table = {}
    for r in enumerate_runs(q,side):
        x = tuple(r['counts'])
        assert x not in table
        table[x] = r['verdict']
    levels = []
    for t in range(len(q[side]['tape'])+1):
        groups = {}
        for x,v in table.items():
            groups.setdefault(x[:t],set()).add(v)
        levels.append({p:''.join(sorted(g)) for p,g in groups.items()})
    return Counter(tuple(layer[x[:t]] for t,layer in enumerate(levels)) for x in table)


def check(q,answer,delta,raw=False):
    assert solve(q,delta)==(set('ABC'),set('ABC'),answer)
    jobs = len(q['jobs'])
    t = q['jobs'][-2][1]
    last = q['jobs'][-1][1]
    expected = Counter({('ABC',)*t+(pair,)*(last-t)+(v,):factor*(1<<(jobs-5))
                        for pair,factor in [('AB',3),('AC',2),('BC',3)] for v in pair})
    for side in ('reference','virtual'):
        assert histogram(q,side)==expected
        if raw:
            assert plain(q,side)==expected
    if raw:
        assert delta==0 and (judge(q)=='certified')==answer
        r = discarded(q)
        assert (judge(r)=='certified')==answer
        for side in ('reference','virtual'):
            assert plain(r,side)==expected
            for a,b in zip(enumerate_runs(q,side),enumerate_runs(r,side),strict=True):
                assert a['mask']==b['mask'] and a['verdict']==b['verdict']
                assert b['counts']==[0,sum(a['counts'][:2])]+a['counts'][2:]
                assert a['answers']==b['answers']


def grid():
    for n in range(1,4):
        clauses = [tuple(i*s for i,s in enumerate(signs,1) if s)
                   for signs in product((-1,0,1),repeat=n) if any(signs)]
        for bits in product('AE',repeat=n):
            for size in (1,2):
                for formula in combinations(clauses,size):
                    yield ''.join(bits),formula


def main():
    log = sha256()
    def build(p,c,d):
        b = json.dumps(translate(p,c,d+1),sort_keys=True,separators=(',',':')).encode()
        log.update(b+b'\n')
        q = json.loads(b)
        shape(q,p,c,d+1)
        return q
    totals = Counter()
    for p,c in grid():
        a = truth(p,c)
        check(build(p,c,0),a,0)
        totals[a]+=1
    assert sum(totals.values())==2958
    print('Zero preview grid',sum(totals.values()),'true',totals[True],'false',totals[False])
    cases = [('E',[[1]]),('A',[[1]]),('E',[[1],[-1]]),
             ('AE',[[1,-2],[-1,2]]),('EA',[[1,-2],[-1,2]]),
             ('AAA',[[1,-1,3]]),('EAA',[[2,2,-1],[-2,-2,1]]),
             ('AEAE',[[1,2,-3],[3,4],[-3,-4],[-1,-2,4]])]
    for d in (0,1,2,4):
        a = 0
        for i,(p,c) in enumerate(cases):
            result = truth(p,c)
            check(build(p,c,d),result,d,raw=d==0 and i<3)
            a+=result
        print('Selected preview',d,'true',a,'false',len(cases)-a)
    print('Shape, direct quantified truth, game and both full histograms agreed.')
    print('Raw slot enumeration and direct game including the discarded zero also agreed on first three at zero preview.')
    print('Ordered translation SHA-256',log.hexdigest())
    bad = translate('A',[[1]],negative=True)
    assert not truth('A',[[1]])
    check(bad,True,0,raw=True)
    print('Two increasing orders turn the false universal unit clause into a win, histogram unchanged.')
    q = translate('E',[[1]])
    broken = dict(q,program=['stop','A'])
    assert histogram(broken,'reference')!=histogram(q,'virtual')
    print('Constant-letter substitution changes the histogram.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    main()
