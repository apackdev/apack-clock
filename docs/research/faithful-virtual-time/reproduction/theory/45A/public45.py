"""Check the six-job obstruction by comparing complete public delivery records."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/r) for r in ('39','40','44B')]
from language import catalog, encode
from truth.raw_oracle import enumerate_runs, judge
from bitgame import solve


def experiment(flip):
    # Build the common end-only inspection tree. All label indices start at zero.
    def ask(label, no, yes):
        return ['inspect',6,label,no,yes]

    def build(reverse):
        def pair(a,b):
            options = [['stop',v] for v in (a,b)]
            if reverse:
                options.reverse()
            return ask(5,*options)

        ab,ac,bc = pair('A','B'),pair('A','C'),pair('B','C')
        x,y,z = ask(4,ab,ac),ask(4,ab,bc),ask(4,ac,bc)
        f = ask(2,ask(3,x,x),ask(3,y,z))
        g = ask(2,ask(3,x,y),ask(3,x,z))
        return ask(0,g,f)

    def side(first):
        return dict(tape=[[i,i] for i in range(1,7)],slots=[first,3,4,5,6],
                    delay=0,rule='optional')

    tree = ask(1,build(False),build(True)) if flip else build(False)
    q = dict(mode='calendar', question='causal', jobs=[['after',i,i] for i in range(1,7)],
             reference=side(1),virtual=side(2),program=tree,allow=list('ABC'))
    assert catalog(q)==6
    return q


def profile(table):
    # Count one path per complete count word, including the empty prefix.
    def possible(word,t):
        return ''.join(sorted({v for x,v in table.items() if x[:t]==word[:t]}))
    return Counter(tuple(possible(x,t) for t in range(7)) for x in table)


def check_logs(q,side,client,logs):
    rows = list(enumerate_runs(q,side))
    assert len(rows)==32 and all(len(p[side])==32 for p in logs.values())
    table = {}
    for row in rows:
        mask = row['mask']
        slots = q[side]['slots']
        used = {t for j,t in enumerate(slots) if mask & (1<<j)}
        assert row['deliveries']==[[t-1] if t in used else [] for t in range(1,7)]
        for profile_rows in logs.values():
            observed = profile_rows[side][mask]
            assert observed['deliveries']==row['deliveries']
            assert observed['waiting']==row['waiting']==[5,4,3,2,1,0]
            assert observed[client]==row['verdict']
        word = tuple(row['counts'])
        assert word not in table
        table[word] = row['verdict']
    return table


def check(client,logs):
    flip = client=='flip'
    q = experiment(flip)
    back = dict(q,reference=q['virtual'],virtual=q['reference'])
    h = check_logs(q,'reference',client,logs)
    v = check_logs(q,'virtual',client,logs)
    want = {('ABC',)*5+(pair,end):n
            for pair,n in [('AB',6),('AC',6),('BC',4)] for end in pair}
    assert profile(h)==profile(v)==want
    assert judge(q)=='refuted' and judge(back)=='certified'
    assert solve(q,0)==(set('ABC'),set('ABC'),False)
    assert solve(q,1)[2] and solve(back,0)[2]

    # Construct the two successful causal responses directly from the bits.
    for (m,_,i,j,k,l),color in h.items():
        # At epoch 3 preview discloses j. G can take the matching tag.
        if m:
            p,r = (j,1) if i else (0,0)
        else:
            p,r = i,j
        assert v[0,0,p,r,k,l]==color
    for (_,b,i,j,k,l),color in v.items():
        assert h[0,0,i,j,k,l^(flip and b)]==color
    print(client,'minimum preview H to V 1, V to H 0. All response words checked.')
    print('Through epoch 4 ABC, then',*(f'{pair}/{letter}={n}'
          for (*_,pair,letter),n in sorted(want.items())))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    logs = json.loads(subprocess.check_output(['node',str(HERE/'public45.mjs')],timeout=60))
    assert set(logs)=={'deadline','exact'}
    for records in logs.values():
        assert set(records)=={'reference','virtual'}
        assert all(r['plain']==r['flip'] for r in records['reference'])
        assert sum(r['plain']!=r['flip'] for r in records['virtual'])==16
    print('Two injected controllers, 32 masks per side per controller, 128 executions.')
    for client in ('plain','flip'):
        check(client,logs)
    print('SHA-256 of canonical public observations',sha256(encode(logs)).hexdigest())
