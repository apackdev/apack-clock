"""Full binary games, small sharpness audit and the preliminary 32 comparisons."""
from collections import Counter
from itertools import combinations_with_replacement, product
from types45 import wins,tree,paths
from public45 import solve,judge,experiment
from checkhard import plain


def small():
    # Discard only left/right swaps, which preserve multiplicities and mutual matching.
    pool = list('ABC')
    for t in range(1,4):
        pool = list(combinations_with_replacement(pool,2))
        representatives = {}
        for x in pool:
            h = tuple(sorted(paths(x)))
            y = representatives.setdefault(h,x)
            assert wins(x,y) and wins(y,x)
        if t==3:
            sizes = Counter(Counter(tuple(sorted(paths(z))) for z in pool).values())
            assert sizes=={1:225,2:3}
        print('Depth',t,'full binary trees up to sibling swaps',len(pool),
              'histograms',len(representatives),'no ambiguity of mutual type.')
    f,g = construct('XXYZ'),construct('XYXZ')
    assert Counter(paths(f))==Counter(paths(g))
    assert not wins(f,g) and not wins(g,f)
    assert not wins((g,f),(g,g)) and wins((g,g),(g,f))
    assert Counter(paths((g,f)))==Counter(paths((g,g)))
    print('Depth 4 incomparable F and G. Depth 5 ordered (G,F) and (G,G) with common skip child.')


def construct(word):
    code = {'X':'ABAC','Y':'ABBC','Z':'ACBC'}
    return tree(''.join(code[i] for i in word))


def checks():
    # This is the original exploratory family. The counting proof uses other seeds.
    family = list(map(construct,('XXXYYZYZ','XXXZYYYZ','XXYYXYZZ','XYYYXZXZ')))
    assert all(Counter(paths(t))==Counter(paths(family[0])) for t in family)
    for step in (1,3):
        ts = [1,2]+[2+step*i for i in range(1,6)]
        end = ts[-1]
        def client(t,i=2):
            if isinstance(t,str):
                return ['stop',t]
            return ['inspect',end,i,client(t[0],i+1),client(t[1],i+1)]
        def side(s):
            return dict(tape=[[t,t] for t in range(1,end+1)],slots=[s]+ts[2:],delay=0,rule='optional')
        for x,y in product(family,repeat=2):
            q = dict(mode='calendar',question='causal',jobs=[['after',t,t] for t in ts],
                     reference=side(1),virtual=side(2),allow=list('ABC'),
                     program=['inspect',end,0,client(y),client(x)])
            assert plain(q,'reference')==plain(q,'virtual')
            assert (judge(q)=='certified')==solve(q,0)[2]==solve(q,step-1)[2]==(x==y)
        print('Earlier four-tree comparison at spacing',step,'all 16 equal histograms, only diagonal wins below spacing.')
    for gap,flip in product((1,2,3,7,11),(False,True)):
        q = experiment(flip)
        times = [1,2]+[2+gap*i for i in range(1,5)]
        for job,t in zip(q['jobs'],times,strict=True):
            job[1:] = [t,t]
        for name in ('reference','virtual'):
            q[name]['slots'][1:] = times[2:]
            q[name]['tape'] = [[t,t] for t in range(1,times[-1]+1)]
        def rescale(node):
            if node[0]=='inspect':
                node[1]=times[-1]
                for kid in node[3:]:
                    rescale(kid)
        rescale(q['program'])
        assert plain(q,'reference')==plain(q,'virtual')
        assert not solve(q,gap-1)[2] and solve(q,gap)[2]
    print('Six-job minimum preview equals spacing for both clients at 1, 2, 3, 7, 11.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    small()
    checks()
