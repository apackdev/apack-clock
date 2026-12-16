"""Check an emitted calendar game by restricting the final decision tree.

This code sees neither formulas nor the reduction. It supports optional one-epoch
jobs with unique release epochs, unit readings and inspections only at the end.
"""
from functools import cache


def graph(case, side):
    cal = case[side]
    horizon = len(cal['tape'])
    slots = set(cal['slots'])
    assert cal['rule']=='optional' and cal['delay']==0
    assert cal['tape']==[[i,i] for i in range(1,horizon+1)]
    assert sorted(slots)==cal['slots']
    job_at = {}
    for label,(op,r,end) in enumerate(case['jobs']):
        assert op=='after' and 1 <= r == end <= horizon and r not in job_at
        job_at[r] = label
    assert slots <= job_at.keys()

    nodes = {}

    def make(label, a, b):
        if a == b:
            return a
        key = label,a,b
        if key not in nodes:
            nodes[key] = len(nodes)
        return nodes[key]

    def expression(p):
        if p[0]=='stop':
            assert len(p)==2 and isinstance(p[1],str)
            return p[1]
        assert p[0]=='inspect' and p[1]==horizon and len(p)==5
        assert 0 <= p[2] < len(case['jobs'])
        return make(p[2], expression(p[3]), expression(p[4]))

    root = expression(case['program'])
    records = list(nodes)
    # Integer handles for inner nodes, strings for verdicts. Equal subtrees
    # share an index. An assigned delivery bit substitutes in every occurrence.
    @cache
    def restrict(state, label, bit):
        if type(state) is str:
            return state
        test,left,right = records[state]
        if test==label:
            return restrict((left,right)[bit],label,bit)
        a,b = restrict(left,label,bit),restrict(right,label,bit)
        r = make(test,a,b)
        if r==len(records):
            records.append((test,a,b))
        return r

    states = {root}
    layers = []
    for t in range(1,horizon+1):
        if t in job_at:
            bits = (0,1) if t in slots else (0,)
            moves = {i:tuple(restrict(i,job_at[t],b) for b in bits) for i in states}
        else:
            moves = {i:(i,) for i in states}
        layers.append(moves)
        states = {kid for row in moves.values() for kid in row}
    assert all(type(s) is str for s in states)
    restrict.cache_clear()
    return root,layers,states


def solve(case, preview=0):
    """Compute both sets of attainable verdicts and the full-information game value."""
    assert type(preview) is int and preview >= 0
    a,H,hs = graph(case,'reference')
    b,V,vs = graph(case,'virtual')
    assert len(H)==len(V)
    outcomes = hs,vs
    # Process all disclosures at time t-preview before a move at t.
    order = sorted([(i-preview,0,i) for i in range(len(H))] +
                   [(i,1,i) for i in range(len(V))])
    won = {(x,x) for x in hs & vs}
    for _,player,i in reversed(order):
        if player==0:
            hs=H[i].keys()
            won={(x,y) for x in hs for y in vs if all((xx,y) in won for xx in H[i][x])}
        else:
            vs=V[i].keys()
            won={(x,y) for x in hs for y in vs if any((x,yy) in won for yy in V[i][y])}
    return (*outcomes, (a,b) in won)
