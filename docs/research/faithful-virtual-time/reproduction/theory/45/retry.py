"""Reconcile a proposed running example against the existing proof and execution paths."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json
import subprocess
import sys

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R/n) for n in ('39','40','44A','44D')]
from language import encode
from truth.raw_oracle import enumerate_runs, judge
from binary import analyze
from emit import emit
from inspect_cut import verify

def calendar(read,early):
    # For a bypassed look use an inert first epoch at zero. Only outcomes in
    # the two delivery epochs are compared, not the earlier active trajectory.
    return dict(tape=[[int(read),0],[2,3],[2,3]],slots=[2,2 if early else 3],
                rule='optional',delay=0)


def question(read,early):
    finish = ['inspect',3,1,['stop','quiet'],['stop','retry']]
    return dict(mode='calendar',question='causal',jobs=[['until',1,3],['after',1,3]],
                program=['inspect',2,0,finish,['withdraw',2,1,finish]],allow=['quiet'],
                reference=calendar(True,False),virtual=calendar(read,early))


def main():
    package = json.loads(subprocess.check_output(['node',str(R/'45/retry.mjs')],timeout=60))
    assert set(package)=={'deadline','exact'}
    print('Reference read, slots 1 and 2. Delivery epochs only, after preparation.')
    for read,early in product((False,True),repeat=2):
        q = question(read,early)
        rows = list(enumerate_runs(q,'virtual'))
        assert len(rows)==4
        text = []
        for row in rows:
            assert row['deliveries'][0]==[]
            trace = [['WR'[i] for i in epoch] for epoch in row['deliveries'][1:]]
            expired = 'W' in trace[0]
            retry = 'R' in trace[0]+trace[1]
            assert row['answers']==[[],[int(expired)],[int(retry)]]
            assert row['verdict']==('retry' if retry else 'quiet')
            used = row['mask'].bit_count()
            assert retry == (used>0 if read else early and used==2)
            for probe in (['read'] if read else ['cached','active','omit']):
                expected = dict(probe=probe,early=early,mask=row['mask'],trace=trace,
                                expired=expired,retry=retry)
                for actual in package.values():
                    assert actual.count(expected)==1
            text.append('/'.join(''.join(group) or '-' for group in trace))
        a = analyze(q)
        d = emit(encode(q))
        assert verify(encode(q),encode(d))
        covered = read or early
        assert (judge(dict(q,question='coverage'))=='certified')==covered
        assert (judge(q)=='certified')==(read and not early)
        assert (a['status']=='covered')==covered
        if covered:
            assert a['preview']==int(early) and a['split']==[3,3-int(early)]
            assert d['claim']['preview']==int(early)
        else:
            assert a['missing']==['retry'] and d['claim']==dict(status='refuted',outside=['retry'])
        print('read' if read else 'cached','11' if early else '12',
              'masks 0..3',*text,'preview',a.get('preview','impossible'))
    assert all(len(x)==32 for x in package.values())
    print('32 schedules and controls per profile. Four checked proofs.')
    print('SHA-256 of canonical controller records',sha256(encode(package)).hexdigest())


if __name__=='__main__':
    main()
