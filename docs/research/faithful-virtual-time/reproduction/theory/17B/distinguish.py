"""Decide whether two declared serial P preparations can be separated on an integer support."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'17A'))
from replay import Agenda

FIELDS = {'model','a','targets','left','right','observation','readings'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def vector(g, case):
    # D denotes the one duration. Wall labels are their positive integer targets.
    require(type(case) is dict and set(case)=={'q','order'}, 'setup fields')
    q, order = case['q'],case['order']
    require(type(q) is int and 1<=q<=g.a, 'unknown deadline outside 1..a')
    require(type(order) is list and len(order)==len(g.x)+1
            and all(type(v) is int or v=='D' for v in order)
            and set(order)=={'D',*g.x}, 'use each target and D exactly once')
    older = set(order[:order.index('D')])
    return tuple(q-int(x not in older) for x in g.x)


def normalize(parts):
    require(type(parts) is list and parts, 'nonempty list of closed integer intervals')
    for p in parts:
        require(type(p) is list and len(p)==2 and all(type(i) is int for i in p)
                and 0<=p[0]<=p[1], 'expected 0 <= lo <= hi')
    merged = []
    for l,r in sorted(parts):
        if not merged or l>merged[-1][1]+1:
            merged.append([l,r])
        else:
            merged[-1][1] = max(r,merged[-1][1])
    return merged


def cut(support, changed):
    """Intersect two normalized interval unions. Return both pieces of support."""
    yes, no = [], []
    i = 0
    for l,r in support:
        p = l
        while i < len(changed) and changed[i][1]<p:
            i += 1
        while i < len(changed) and changed[i][0]<=r:
            a,b = changed[i]
            if p<a:
                no.append([p,a-1])
            yes.append([max(a,p),min(b,r)])
            p = b+1
            if p>r:
                break
            i += 1
        if p<=r:
            no.append([p,r])
    return yes,no

def compare(record):
    require(type(record) is dict and set(record)==FIELDS,'use exactly the documented fields')
    require(record['model']=='serial-P','unsupported contract')
    obs = record['observation']
    require(obs in ('rank','first','counts'),'unsupported observer')
    require(type(record['targets']) is list,'targets must be a list')
    g = Agenda(record['a'], tuple(record['targets']))
    support = normalize(record['readings'])
    left, right = (vector(g, record[s]) for s in ('left','right'))
    columns = []
    for x,i,j in zip(g.x,left,right):
        if obs=='counts' or (obs=='first' and x!=g.x[0]):
            break
        if i!=j:
            columns.append([g.a+x-max(i,j),g.a+x-min(i,j)-1])
    changed = normalize(columns) if columns else []
    yes,no = cut(support,changed)
    info = dict(status='witness' if yes else 'excluded', scope=obs,
                support=support, offsets=changed, separating=yes, agreeing=no,
                opportunity='guaranteed' if not no else 'possible' if yes else 'impossible')
    if yes:
        y = yes[0][0]
        def predict(t):
            rank = g.rank(t,y)
            return rank if obs=='rank' else (g.x[0] if rank else 'D')
        info['probe'] = dict(active=g.a,wall=y,left=predict(left),right=predict(right))
    elif not changed:
        info['reason']='identical vectors' if left==right else 'observer hides every differing column'
    else:
        info['reason']='no allowed reading meets a separating interval'
    return info


def decide(record):
    try:
        return compare(record)
    except ValueError as e:
        return dict(status='unresolved',opportunity='unresolved',reason=str(e))


def unique(pairs):
    require(len(pairs)==len(dict(pairs)),'duplicate field')
    return dict(pairs)


if __name__=='__main__':
    try:
        answer = decide(json.load(sys.stdin,object_pairs_hook=unique))
    except (ValueError,RecursionError):
        answer = dict(status='unresolved',opportunity='unresolved',reason='invalid input')
    print(json.dumps(answer,indent=2,allow_nan=False))
