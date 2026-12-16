"""Hold opportunities fixed and vary only the discarded wall look."""
from collections import Counter
from itertools import product
from hashlib import sha256
import json
import subprocess

from public45 import HERE, experiment, catalog, encode, enumerate_runs, judge


def case(flip):
    q = experiment(flip)
    # Reuse the terminal client. The R and W registrations here are second
    # and first respectively, with a shared cutoff at the first service cut.
    def relabel(node):
        if node[0]=='stop':
            return node
        op,t,i,no,yes = node
        return [op,t,{0:1,1:0}.get(i,i),relabel(no),relabel(yes)]

    q['program'] = relabel(q['program'])
    q['jobs'][:2] = [['until',1,2],['after',1,2]]
    for name,first in [('reference',1),('virtual',0)]:
        # The compulsory first look has no slot. Pad the bypass at zero.
        q[name]['tape'] = [[first,0]]+[[i,3] for i in range(2,7)]
        q[name]['slots'] = [2,3,4,5,6]
    assert catalog(q)==6
    return q


def receipts(q,side,client,logs):
    table = {}
    read = side=='reference'
    for row in enumerate_runs(q,side):
        mask = row['mask']
        assert not row['deliveries'][0]
        ids = [int(read),2,3,4,5]
        expected = [[i] if mask & (1<<j) else [] for j,i in enumerate(ids)]
        assert row['deliveries'][1:]==expected
        for records in logs.values():
            r = records[side][mask]
            assert r['answer']==0 and r['sampled']==read
            assert r['deliveries']==expected and r['waiting']==row['waiting'][1:]==[4,3,2,1,0]
            assert r[client]==row['verdict']
        # Ignore the forced initial zero of the padded calendar.
        word = tuple(row['counts'][1:])
        assert word not in table
        table[word] = row['verdict']
    return table


def history(table):
    colors = {}
    for x,c in table.items():
        for i in range(6):
            colors.setdefault(x[:i],set()).add(c)
    return Counter(tuple(''.join(sorted(colors[x[:i]])) for i in range(6)) for x in table)


def check(client,logs):
    flip = client=='flip'
    q = case(flip)
    h = receipts(q,'reference',client,logs)
    v = receipts(q,'virtual',client,logs)
    assert h.keys()==v.keys()==set(product((0,1),repeat=5))
    want = {('ABC',)*4+(pair,end):n
            for pair,n in [('AB',6),('AC',6),('BC',4)] for end in pair}
    assert history(h)==history(v)==want
    assert judge(q)=='refuted'
    assert judge(dict(q,reference=q['virtual'],virtual=q['reference']))=='certified'
    # Explicit response words. Check both colors and the disclosure constraint
    # on all pairs of prefixes, so a lookup using unavailable bits would fail.
    for source,target,preview in [(h,v,1),(v,h,0)]:
        actions = {}
        for x,color in source.items():
            first,i,j,k,l = x
            if preview:
                if first:
                    i,j = (j,1) if i else (0,0)
            elif flip:
                l ^= first
            y = (0,i,j,k,l)
            assert target[y]==color
            for t in range(1,6):
                key = t,x[:t+preview]
                assert actions.setdefault(key,y[:t])==y[:t]
    changed = {''.join(map(str,x)):(h[x],v[x]) for x in h if h[x]!=v[x]}
    if flip:
        assert set(changed)=={''.join(map(str,x)) for x in h if x[0]}
    else:
        assert changed=={'10110':('A','B'),'11010':('B','A')}
    print(client,'same counts, different verdicts',len(changed),'of 32')
    print('Remaining sets through cut 3 ABC, then',*(f'{p}/{v}={n}'
          for (*_,p,v),n in sorted(want.items())))
    print('Minimum preview read to cached 1, cached to read 0. Disclosure constraints checked.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    logs = json.loads(subprocess.check_output(['node',str(HERE/'zero.mjs')],timeout=60))
    assert set(logs)=={'deadline','exact'}
    for records in logs.values():
        assert set(records)=={'reference','virtual'}
        assert all(len(records[k])==32 for k in records)
        assert all(r['plain']==r['flip'] for r in records['reference'])
        assert sum(r['plain']!=r['flip'] for r in records['virtual'])==16
    print('Two controllers, real and cached zero, 32 masks per arm, 128 executions.')
    for client in ('plain','flip'):
        check(client,logs)
    print('SHA-256 of canonical public observations',sha256(encode(logs)).hexdigest())
